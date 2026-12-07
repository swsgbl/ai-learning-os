package com.ailearningos.app.narration

import com.ailearningos.app.data.VoiceGateway
import com.ailearningos.app.voice.AudioPlaybackEngine
import com.ailearningos.app.voice.StreamNotStartedException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** 朗读的一个条目（一章、一段讲解、一道题的解析），由若干段话组成；每段是一次语音合成 */
data class NarrationItem(
    val id: String,
    val heading: String,
    val paragraphs: List<String>,
)

enum class NarratorStatus { Idle, Playing, Paused, Ended, Failed }

data class NarratorState(
    val title: String = "",
    val items: List<NarrationItem> = emptyList(),
    val itemIndex: Int = 0,
    /** 当前条目里已经播完的段数（暂停/继续以段为界） */
    val paragraphIndex: Int = 0,
    val status: NarratorStatus = NarratorStatus.Idle,
    /** 播不了的时候说明原因（已脱敏） */
    val message: String? = null,
    /** 内容来源的一句说明（如「这份讲稿由章节要点组织而成，未接入 AI 讲解」），播放器页如实显示 */
    val note: String? = null,
) {
    val hasContent: Boolean get() = items.isNotEmpty()
    val currentItem: NarrationItem? get() = items.getOrNull(itemIndex)
    val hasPrevious: Boolean get() = itemIndex > 0 || paragraphIndex > 0
    val hasNext: Boolean get() = itemIndex < items.lastIndex
    val isBusy: Boolean get() = status == NarratorStatus.Playing
}

/** 音频焦点：别的应用要出声时让路。transient=true 表示临时的（来电），之后可以自己继续 */
interface AudioFocus {
    /** 返回 false = 没拿到焦点（别的应用正在独占声音） */
    fun request(onLoss: (transient: Boolean) -> Unit): Boolean
    fun abandon()
}

/** 前台媒体服务的开关；Android 实现负责通知栏与系统媒体会话 */
interface NarratorServiceBridge {
    fun ensureRunning()
    fun stop()
}

/** 连续失败几段就停下来如实报错（网络断了不该一直无声地空转） */
internal const val MAX_CONSECUTIVE_FAILURES = 2
internal const val NARRATION_FAILED_MESSAGE = "语音播报失败，请检查网络后重试。"
internal const val NARRATION_NO_FOCUS_MESSAGE = "别的应用正在播放音频，暂时无法朗读。"

/**
 * 全局朗读器（AI 讲师的播放内核）：一个独立于页面的播放队列。
 *
 * - 任何页面都能把内容交给它朗读；退到后台、锁屏都继续（由前台媒体服务承接）；
 * - 以「段」为最小单位：逐段流式合成、渐进播放，暂停后从当前段的开头继续；
 * - 与语音陪练共用一个播放引擎：这里开始出声前先停掉在途播放，两边不同时出声；
 * - 所有方法必须在主线程调用（媒体会话回调、音频焦点回调本身也在主线程）。
 */
class Narrator(
    private val voice: VoiceGateway,
    private val playback: AudioPlaybackEngine,
    private val focus: AudioFocus,
    private val service: NarratorServiceBridge,
    private val scope: CoroutineScope,
) {
    private val _state = MutableStateFlow(NarratorState())
    val state: StateFlow<NarratorState> = _state.asStateFlow()

    private var playJob: Job? = null

    /** 每次「开始/暂停/停止/跳转」加一；旧的播放循环发现代数变了就安静退出 */
    private var generation = 0

    fun play(title: String, items: List<NarrationItem>, note: String? = null) {
        val cleaned = items.filter { item -> item.paragraphs.any { it.isNotBlank() } }
        if (cleaned.isEmpty()) return
        haltPlayback()
        _state.value = NarratorState(title = title, items = cleaned, note = note)
        resume()
    }

    fun resume() {
        val current = _state.value
        if (!current.hasContent || current.status == NarratorStatus.Playing) return
        if (current.status == NarratorStatus.Ended) {
            playFrom(0)
            return
        }
        if (!focus.request(::onFocusLost)) {
            _state.update { it.copy(status = NarratorStatus.Paused, message = NARRATION_NO_FOCUS_MESSAGE) }
            return
        }
        service.ensureRunning()
        val myGeneration = ++generation
        _state.update { it.copy(status = NarratorStatus.Playing, message = null) }
        playJob = scope.launch { runQueue(myGeneration) }
    }

    fun pause() {
        if (_state.value.status != NarratorStatus.Playing) return
        haltPlayback()
        focus.abandon()
        _state.update { it.copy(status = NarratorStatus.Paused) }
    }

    /** 关掉朗读器：清空内容，通知栏一并撤掉。没有内容时什么都不碰——播放引擎与语音陪练共用 */
    fun stop() {
        if (!_state.value.hasContent) return
        haltPlayback()
        focus.abandon()
        _state.value = NarratorState()
        service.stop()
    }

    fun next() {
        val current = _state.value
        if (current.hasNext) jumpTo(current.itemIndex + 1)
    }

    fun previous() {
        val current = _state.value
        when {
            current.paragraphIndex > 0 -> jumpTo(current.itemIndex)
            current.hasPrevious -> jumpTo(current.itemIndex - 1)
        }
    }

    /** 从指定条目的开头播（播放器里点某一章）；上次停下来的原因一并清掉 */
    fun playFrom(itemIndex: Int) {
        val current = _state.value
        if (!current.hasContent) return
        val wasPlaying = current.status == NarratorStatus.Playing || current.status == NarratorStatus.Ended
        haltPlayback()
        _state.update {
            it.copy(
                itemIndex = itemIndex.coerceIn(0, it.items.lastIndex),
                paragraphIndex = 0,
                status = NarratorStatus.Paused,
                message = null,
            )
        }
        if (wasPlaying) resume()
    }

    private fun jumpTo(itemIndex: Int) {
        val current = _state.value
        if (!current.hasContent) return
        val wasPlaying = current.status == NarratorStatus.Playing
        haltPlayback()
        _state.update {
            it.copy(
                itemIndex = itemIndex.coerceIn(0, it.items.lastIndex),
                paragraphIndex = 0,
                status = NarratorStatus.Paused,
                message = null,
            )
        }
        if (wasPlaying) resume()
    }

    private fun onFocusLost(transient: Boolean) {
        // 来电、导航播报、别的音乐应用：一律先停下来，等用户自己继续（不替用户做「自动恢复出声」的决定）
        pause()
    }

    /** 停掉在途播放并作废正在跑的循环；不动状态里的内容 */
    private fun haltPlayback() {
        generation++
        playJob?.cancel()
        playJob = null
        // stop 只做内存写与断开连接，可在主线程调；不清掉已入队音频的话会继续播完
        playback.stop()
    }

    private suspend fun runQueue(myGeneration: Int) {
        var failures = 0
        while (generation == myGeneration) {
            val snapshot = _state.value
            val item = snapshot.currentItem ?: break
            val paragraph = item.paragraphs.getOrNull(snapshot.paragraphIndex)
            if (paragraph == null) {
                // 这一条读完了 → 下一条；最后一条读完 → 结束
                if (!snapshot.hasNext) {
                    finish()
                    break
                }
                _state.update { it.copy(itemIndex = it.itemIndex + 1, paragraphIndex = 0) }
                continue
            }
            if (paragraph.isBlank()) {
                // 条目里夹杂的空白段不送去合成：空文本要么白等一次，要么被语音服务拒掉
                _state.update { it.copy(paragraphIndex = it.paragraphIndex + 1) }
                continue
            }
            val started = speak(paragraph)
            if (generation != myGeneration) return
            if (started) {
                failures = 0
                _state.update { it.copy(paragraphIndex = it.paragraphIndex + 1) }
            } else {
                failures++
                if (failures >= MAX_CONSECUTIVE_FAILURES) {
                    focus.abandon()
                    _state.update { it.copy(status = NarratorStatus.Failed, message = NARRATION_FAILED_MESSAGE) }
                    break
                }
            }
        }
    }

    /**
     * 合成并播放一段。返回 false = 这一段没播出来。
     * 流式开不了（扬声器还没出声）就回落整段合成；出声之后的失败不冒充成功。
     */
    private suspend fun speak(text: String): Boolean {
        val source = try {
            voice.openSpeechStream(text.trim())
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (_: Exception) {
            return playWhole(text)
        }
        // null = 流在出声之前就断了，可以回落整段合成
        val streamed: Boolean? = try {
            playback.playStream(source)
            true
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (_: StreamNotStartedException) {
            null
        } catch (_: Exception) {
            false
        } finally {
            source.close()
        }
        return when (streamed) {
            null -> playWhole(text)
            else -> streamed
        }
    }

    private suspend fun playWhole(text: String): Boolean = try {
        val wav = voice.synthesize(text.trim())
        playback.play(wav)
        true
    } catch (cancellation: CancellationException) {
        throw cancellation
    } catch (_: Exception) {
        false
    }

    private fun finish() {
        focus.abandon()
        _state.update { it.copy(status = NarratorStatus.Ended) }
    }
}
