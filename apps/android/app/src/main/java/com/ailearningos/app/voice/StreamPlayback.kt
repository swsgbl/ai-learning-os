package com.ailearningos.app.voice

import java.io.Closeable
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CompletableDeferred

/**
 * 流式朗读（TTS 渐进播放，ADR-002「渐进播放」的 App 端）。
 *
 * 与 Web 端 `apps/web/src/lib/pcm-stream-player.ts` 同一套契约、同一条纪律：
 * - 输入是 POST /api/v1/voice/synthesize/stream 的响应体：PCM16LE / 单声道逐块到达，
 *   **最后一个块是结束标记（不是音频）**——服务端在流开始后失败时不写它；
 * - 抖动缓冲：收到的音频 ≥ [DEFAULT_START_LEAD_SECONDS] 才起播（流先结束则立即起播）；
 * - 完整性：尾部始终暂存「可能是结束标记」的最后一小段，只有流以标记收尾才算播完；
 * - 真实完成才返回：全部写入后以「播放头到达最后一帧」为完成点（写完 ≠ 播完）。
 *
 * 失败语义：
 * - 扬声器出声之前的一切失败（provider 不支持 / 首块前失败 / 格式头不认识 / 空流 /
 *   无结束标记 / 读流出错 / 轨道起不来）→ [StreamNotStartedException]：调用方回落整段
 *   WAV，没有副作用；
 * - 出声之后中断 → [AudioEngineException]：已经读了一半，不重播、不谎报完成；
 * - stop：中断读取、停掉轨道、关闭源；挂起的播放以取消收尾，绝不当作播完。
 */

/** 流式朗读未能开始（扬声器尚未出声）——调用方回落整段通道的信号。 */
class StreamNotStartedException(userMessage: String) : Exception(userMessage)

/** 流式线格式（services/api/app/api/routes/voice.py 的 synthesize_stream 响应头） */
const val TTS_STREAM_FORMAT = "pcm_s16le"
const val TTS_STREAM_CHANNELS = "1"

/** 流式响应体正常结束时的最后一段字节（services/api/app/voice/providers.py 的 TTS_STREAM_END_MARKER） */
val TTS_STREAM_END_MARKER: ByteArray = "AIOS_TTS_END".toByteArray(Charsets.US_ASCII)

/** 起播阈值（秒）：桥接首块 2.36 s 即满足——首声 ≈ 首块到达 */
const val DEFAULT_START_LEAD_SECONDS = 2.0

const val STREAM_INTERRUPTED_MESSAGE = "语音流中断，可点击重试，或直接点选项作答"

private const val STREAM_NOT_STARTED_MESSAGE = "流式语音未能开始"

/** AudioTrack 接受的采样率范围；头缺席/越界 = 不认识的形态 */
private val SAMPLE_RATE_RANGE = 8000..96000

/**
 * 流式响应头 → 本播放器能播的形态（采样率）；不是则 null。
 * 头可能因跨域/代理缺席——按「不认识」处理，调用方回落整段。
 */
fun ttsStreamSampleRate(format: String?, channels: String?, sampleRate: String?): Int? {
    if (format != TTS_STREAM_FORMAT || channels != TTS_STREAM_CHANNELS) return null
    val rate = sampleRate?.toIntOrNull() ?: return null
    return rate.takeIf { it in SAMPLE_RATE_RANGE }
}

/**
 * PCM16LE / 单声道流的源。[read] 返回下一块**原始**字节（可能夹着流尾结束标记，
 * 由 [PcmStreamFramer] 剥离并校验），流结束返回 null；读失败抛异常。
 * [close] 释放底层连接并让阻塞中的 [read] 立即失败（停止路径依赖这一点），幂等。
 *
 * 线程契约：[close] 会被**主线程**调用（打断/暂停/重听/离开页面的停止路径）——实现只能在
 * 调用线程上做内存写与关闭 socket，不得阻塞、不得读网络（Android 主线程读网络即闪退）。
 */
interface PcmStreamSource : Closeable {
    val sampleRate: Int

    suspend fun read(): ByteArray?
}

// ---------- 流式播放编排（JVM 可测核心：写完 ≠ 播完；出声前可回落） ----------

/**
 * 流式播放驱动：生产侧桥接 AudioTrack——流式播放总长事先未知，完成点
 * （marker）在全部音频写入后由 [Handle.finish] 指定；测试侧用 fake 驱动
 * 编程完成时机（[StreamPlaybackSessionTest]）。
 */
internal interface StreamPlaybackDriver {
    /** 按采样率启动轨道并注册完成回调（驱动侧在播放头到达 [Handle.finish] 指定的帧时触发一次） */
    fun start(sampleRate: Int, onPlaybackFinished: () -> Unit): Handle

    interface Handle {
        /** 阻塞写入一段 PCM16（轨道缓冲满时阻塞——自然的背压） */
        fun write(pcm: ByteArray, offset: Int, length: Int)

        /** 全部音频已写入：以「播放头到达第 [totalFrames] 帧」为完成点 */
        fun finish(totalFrames: Int)

        /** 立即暂停（外部停止路径） */
        fun pause()

        /** 释放底层资源（播放完成/失败/取消统一收尾；只释放自己的轨道） */
        fun release()
    }
}

/** 不支持流式的驱动（测试注入的 WAV-only 驱动等）：起播即「未能开始」，调用方回落整段 */
internal object UnavailableStreamDriver : StreamPlaybackDriver {
    override fun start(sampleRate: Int, onPlaybackFinished: () -> Unit): StreamPlaybackDriver.Handle =
        throw StreamNotStartedException(STREAM_NOT_STARTED_MESSAGE)

    override fun toString(): String = "UnavailableStreamDriver"
}

/**
 * 流尾结束标记的剥离与校验（纯逻辑，无 IO）：
 * - 尾部始终暂存「长度等于标记」的最后一小段——它可能是标记（或其前缀），只有后续
 *   数据到达才能确认它是音频；
 * - 跨块的奇数字节（半个 PCM16 样本）拼到下一块，不丢不重；
 * - [accept] 返回本次可播放的 PCM（可能为空）；流结束后 [endsWithMarker] 给出
 *   「以结束标记收尾且没有残缺样本」的结论。
 */
internal class PcmStreamFramer(private val endMarker: ByteArray) {

    private var held: ByteArray = EMPTY

    private var carry: ByteArray? = null

    fun accept(chunk: ByteArray): ByteArray {
        val data = if (held.isEmpty()) chunk else held + chunk
        val playableLength = (data.size - endMarker.size).coerceAtLeast(0)
        held = if (playableLength < data.size) data.copyOfRange(playableLength, data.size) else EMPTY
        if (playableLength == 0) return EMPTY
        val pending = carry?.let { it + data.copyOfRange(0, playableLength) } ?: data.copyOfRange(0, playableLength)
        carry = null
        val usableTotal = pending.size - pending.size % 2
        if (usableTotal < pending.size) carry = pending.copyOfRange(usableTotal, pending.size)
        return if (usableTotal == 0) EMPTY else pending.copyOfRange(0, usableTotal)
    }

    fun endsWithMarker(): Boolean = carry == null && held.contentEquals(endMarker)

    private companion object {
        val EMPTY = ByteArray(0)
    }
}

/**
 * 流式播放会话编排（取消/顶替语义与 [WavPlaybackSession] 同款：取消状态属于单次
 * 播放尝试 [Attempt]，新播放顶掉旧播放时取消旧尝试自己的标志与信号并 pause 旧
 * 尝试自己的轨道快照）。
 *
 * 线程契约：[play] 的驱动调用（start/write/finish/release）是阻塞操作，调用方负责在
 * 后台 dispatcher 执行（生产侧 [AndroidWavPlaybackEngine] 统一包裹）；[requestStop]
 * 只做内存写、Deferred 取消与源关闭，可在任意线程立即调用。
 */
internal class StreamPlaybackSession(
    private val driver: StreamPlaybackDriver,
    private val endMarker: ByteArray = TTS_STREAM_END_MARKER,
    private val startLeadSeconds: Double = DEFAULT_START_LEAD_SECONDS,
) {

    private class Attempt {
        val signal = CompletableDeferred<Unit>()

        @Volatile
        var stopRequested = false
            private set

        /** 本尝试的轨道快照（start 成功后写入；requestStop 读取同一快照） */
        @Volatile
        var handle: StreamPlaybackDriver.Handle? = null

        /** 本尝试的流源（stop 时关闭：让阻塞中的 read 立即失败，不等下一块到达） */
        @Volatile
        var source: PcmStreamSource? = null

        fun requestStop() {
            stopRequested = true
            signal.cancel()
        }

        /** 驱动侧播放头到达终点：未被取消才完成（迟到的停止不复活播放） */
        fun complete() {
            if (!stopRequested) signal.complete(Unit)
        }
    }

    @Volatile
    private var current: Attempt? = null

    suspend fun play(source: PcmStreamSource) {
        current?.let { superseded ->
            superseded.requestStop() // 顶掉在途尝试（若有）：取消属于旧尝试，不波及新尝试
            superseded.handle?.pause() // 旧轨道立即静音：不等旧协程退出才停
            superseded.source?.close()
        }
        val attempt = Attempt()
        attempt.source = source
        current = attempt
        var handle: StreamPlaybackDriver.Handle? = null
        var started = false
        try {
            val framer = PcmStreamFramer(endMarker)
            val startLeadBytes = (source.sampleRate * 2L * startLeadSeconds).toLong()
            val pending = ArrayDeque<ByteArray>() // 待写队列：起播前攒下的块（抖动缓冲）
            var receivedBytes = 0L // 收到的全部字节（含暂存尾部）：起播阈值按它算
            var writtenFrames = 0

            fun startNow() {
                if (started) return
                val track = driver.start(source.sampleRate) { attempt.complete() }
                handle = track
                attempt.handle = track
                started = true // 轨道确实起来了才算出声（start 抛错 = 未能开始，可回落）
            }

            /** 先进先出：攒下的块一定排在后来到的块之前（音频不乱序） */
            fun drainPending() {
                while (pending.isNotEmpty()) {
                    val pcm = pending.removeFirst()
                    handle!!.write(pcm, 0, pcm.size)
                    writtenFrames += pcm.size / 2
                }
            }

            while (true) {
                val chunk = source.read() ?: break
                if (attempt.stopRequested) break
                receivedBytes += chunk.size
                val pcm = framer.accept(chunk)
                if (pcm.isEmpty()) continue
                pending.add(pcm)
                if (!started && receivedBytes >= startLeadBytes) startNow()
                if (started) drainPending()
            }
            if (attempt.stopRequested) attempt.signal.await() // 已被顶掉/停止：以取消收尾
            // 流结束：暂存的尾部必须恰是结束标记，否则是中途截断（服务端流开始后失败）
            if (!framer.endsWithMarker()) {
                throw if (started) AudioEngineException(STREAM_INTERRUPTED_MESSAGE) else StreamNotStartedException("服务端语音流被截断")
            }
            if (pending.isEmpty() && writtenFrames == 0) throw StreamNotStartedException("服务端语音流为空")
            startNow() // 未达起播阈值但流已结束：立即起播（短句不等缓冲）
            drainPending()
            // 写完 ≠ 播完：完成点 = 播放头到达最后一帧，挂起至驱动侧回调（或被取消唤醒）
            handle!!.finish(writtenFrames)
            attempt.signal.await()
        } catch (cause: Throwable) {
            when {
                cause is CancellationException -> throw cause
                attempt.stopRequested -> throw CancellationException("stream playback stopped").apply { initCause(cause) }
                cause is StreamNotStartedException -> throw cause
                cause is AudioEngineException -> throw if (started) cause else StreamNotStartedException(cause.userMessage)
                // 读流/驱动的其他失败：出声前可回落；出声后 = 已经读了一半的播报中断，如实失败
                else -> throw if (started) AudioEngineException(STREAM_INTERRUPTED_MESSAGE) else StreamNotStartedException(STREAM_NOT_STARTED_MESSAGE)
            }
        } finally {
            if (current === attempt) current = null
            runCatching { handle?.release() }
            runCatching { source.close() }
        }
    }

    /**
     * 立即停止当前播放尝试（内存写、Deferred 取消、关闭源，任意线程可调）；返回的轨道
     * 快照与被取消的尝试属于同一个 [Attempt]；可能返回 null（无在途播放 / 尚未起播）。
     */
    fun requestStop(): StreamPlaybackDriver.Handle? {
        val attempt = current ?: return null
        attempt.requestStop()
        attempt.source?.close()
        return attempt.handle
    }

    fun stop() {
        requestStop()?.pause()
    }
}
