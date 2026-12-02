package com.ailearningos.app.voice

import java.io.IOException
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * 流式播放会话编排（TTS 渐进播放；与 Web 端 pcm-stream-player 同一套契约）：
 * - 抖动缓冲：攒够 2 s 才起播，流先结束则立即起播；攒下的块永远排在后来的块之前；
 * - 结束标记不是音频：只有流以标记收尾才算播完；
 * - 出声前的一切失败 → [StreamNotStartedException]（可回落整段，零副作用）；
 * - 出声后中断 → [AudioEngineException]（不重播、不谎报完成）；
 * - 写完 ≠ 播完：finish 指定完成点后继续挂起，直到驱动侧播放头到达终点；
 * - 停止/顶替：取消旧尝试、pause 旧轨道、关闭旧源；源在任何路径都被关闭。
 */
class StreamPlaybackSessionTest {

    private val rate = 24_000

    private val marker = TTS_STREAM_END_MARKER

    private fun pcm(seconds: Double): ByteArray = ByteArray((seconds * rate).toInt() * 2)

    /** 事件序（读 / 起播 / 写 / 完成点 / 关源）——断言「攒够 2 s 才起播」这类时序 */
    private val events = mutableListOf<String>()

    private inner class ScriptedSource(
        override val sampleRate: Int,
        private val chunks: List<ByteArray>,
    ) : PcmStreamSource {
        var index = 0

        var closed = false

        /** 在第 [blockAtIndex] 次读取上挂起（模拟下一块迟迟不到） */
        var blockAtIndex: Int? = null

        private val gate = CompletableDeferred<Unit>()

        override suspend fun read(): ByteArray? {
            val current = index++
            events.add("read:$current")
            if (blockAtIndex == current) gate.await()
            if (closed) throw IOException("stream closed") // 与真实源一致：关闭后阻塞中的读立即失败
            return chunks.getOrNull(current)
        }

        override fun close() {
            closed = true
            gate.complete(Unit)
            events.add("close")
        }
    }

    /** 读到第 [failAtIndex] 次抛 IOException（模拟连接中断） */
    private inner class FailingSource(
        override val sampleRate: Int,
        private val chunks: List<ByteArray>,
        private val failAtIndex: Int,
    ) : PcmStreamSource {
        var index = 0

        var closed = false

        override suspend fun read(): ByteArray? {
            val current = index++
            if (current == failAtIndex) throw IOException("connection reset")
            return chunks.getOrNull(current)
        }

        override fun close() {
            closed = true
        }
    }

    private inner class FakeStreamDriver : StreamPlaybackDriver {
        val startedSampleRates = mutableListOf<Int>()

        val writes = mutableListOf<ByteArray>()

        var finishedFrames: Int? = null

        var finishCallback: (() -> Unit)? = null

        var startError: Exception? = null

        val handles = mutableListOf<RecordingHandle>()

        override fun start(sampleRate: Int, onPlaybackFinished: () -> Unit): StreamPlaybackDriver.Handle {
            startError?.let { throw it }
            startedSampleRates.add(sampleRate)
            events.add("start")
            finishCallback = onPlaybackFinished
            return RecordingHandle().also { handles.add(it) }
        }

        inner class RecordingHandle : StreamPlaybackDriver.Handle {
            var pauseCalls = 0

            var releaseCalls = 0

            override fun write(pcm: ByteArray, offset: Int, length: Int) {
                val slice = pcm.copyOfRange(offset, offset + length)
                writes.add(slice)
                events.add("write:${slice.size}")
            }

            override fun finish(totalFrames: Int) {
                finishedFrames = totalFrames
                events.add("finish:$totalFrames")
            }

            override fun pause() {
                pauseCalls++
            }

            override fun release() {
                releaseCalls++
            }
        }

        /** 模拟驱动侧播放头到达完成点（AudioTrack marker） */
        fun finishPlayback() {
            finishCallback?.invoke()
        }
    }

    // ---------- 线格式 / 结束标记 ----------

    @Test
    fun `stream sample rate accepts pcm_s16le mono within AudioTrack range only`() {
        assertEquals(24_000, ttsStreamSampleRate("pcm_s16le", "1", "24000"))
        assertEquals(8_000, ttsStreamSampleRate("pcm_s16le", "1", "8000"))
        assertEquals(96_000, ttsStreamSampleRate("pcm_s16le", "1", "96000"))
        assertNull("格式不符", ttsStreamSampleRate("wav", "1", "24000"))
        assertNull("不是单声道", ttsStreamSampleRate("pcm_s16le", "2", "24000"))
        assertNull("越界", ttsStreamSampleRate("pcm_s16le", "1", "7999"))
        assertNull("越界", ttsStreamSampleRate("pcm_s16le", "1", "96001"))
        assertNull("非整数", ttsStreamSampleRate("pcm_s16le", "1", "24k"))
        assertNull("头缺席（跨域/代理未暴露）", ttsStreamSampleRate(null, null, null))
    }

    /** 把全部块喂给分帧器，返回放出的音频总字节 */
    private fun feed(framer: PcmStreamFramer, vararg chunks: ByteArray): ByteArray {
        val out = chunks.map { framer.accept(it) }.filter { it.isNotEmpty() }
        var offset = 0
        return ByteArray(out.sumOf { it.size }).also { merged ->
            out.forEach { piece ->
                System.arraycopy(piece, 0, merged, offset, piece.size)
                offset += piece.size
            }
        }
    }

    @Test
    fun `framer releases held tail only when later data proves it is audio`() {
        val framer = PcmStreamFramer(marker)
        val first = ByteArray(100) { 1 }
        assertEquals("首块末 12 字节先暂存（可能是标记）", 88, framer.accept(first).size)
        assertFalse("流还没结束", framer.endsWithMarker())
        // 第二块到达：暂存的 12 字节确认是音频，连同新块的可播部分一起放出
        val second = ByteArray(60) { 2 }
        assertArrayEquals(first.copyOfRange(88, 100) + second.copyOfRange(0, 48), framer.accept(second))
    }

    @Test
    fun `framer delivers every audio byte exactly once and nothing of the marker`() {
        val audio = pcm(0.3)
        listOf(
            arrayOf(audio, marker),
            arrayOf(audio + marker),
            arrayOf(audio.copyOf(7), audio.copyOfRange(7, audio.size), marker),
            arrayOf(audio, marker.copyOf(5), marker.copyOfRange(5, marker.size)),
        ).forEach { chunks ->
            val framer = PcmStreamFramer(marker)
            val label = chunks.joinToString("/") { "${it.size}" }
            assertArrayEquals(label, audio, feed(framer, *chunks))
            assertTrue(label, framer.endsWithMarker())
        }
    }

    @Test
    fun `framer carries odd byte across chunks without losing or duplicating samples`() {
        val framer = PcmStreamFramer(marker)
        val first = ByteArray(13) { 1 } // 奇数：末 1 字节拼到下一块
        assertEquals(0, framer.accept(first).size)
        val second = ByteArray(12) { 2 }
        assertArrayEquals(first.copyOf(12), framer.accept(second))
        // 暂存的 12 字节（first 的第 13 字节 + second 的前 11 字节）随结束标记一起放出
        assertArrayEquals(first.copyOfRange(12, 13) + second.copyOfRange(0, 11), framer.accept(marker))
        assertFalse("总字节数为奇数 = 残缺样本 → 不算完整", framer.endsWithMarker())
    }

    @Test
    fun `framer rejects stream that does not end with marker`() {
        val framer = PcmStreamFramer(marker)
        framer.accept(pcm(0.01))
        framer.accept(ByteArray(30) { 3 })
        assertFalse("最后 12 字节被当作可能的标记暂存，没有后续数据确认 → 截断", framer.endsWithMarker())
    }

    // ---------- 会话编排 ----------

    @Test
    fun `buffers two seconds before starting and keeps chunks in arrival order`() = runTest {
        val driver = FakeStreamDriver()
        val session = StreamPlaybackSession(driver)
        val source = ScriptedSource(rate, listOf(pcm(1.0), pcm(1.5), pcm(0.5) + marker))
        val job = launch { session.play(source) }
        advanceUntilIdle()

        assertEquals(listOf(rate), driver.startedSampleRates)
        assertEquals(
            listOf(
                "read:0", "read:1", "start", "write:${pcm(1.0).size - 12}", "write:${pcm(1.5).size}",
                "read:2", "write:${pcm(0.5).size + 12}", "read:3", "finish:${(3.0 * rate).toInt()}", // read:3 = EOF
            ),
            events,
        )
        assertEquals("写入总量 = 音频（不含结束标记）", pcm(3.0).size, driver.writes.sumOf { it.size })
        assertTrue("写完 ≠ 播完：finish 之后仍挂起", job.isActive)
        assertEquals(0, driver.handles.single().releaseCalls)

        driver.finishPlayback() // 播放头到达完成点
        advanceUntilIdle()
        assertTrue(job.isCompleted && !job.isCancelled)
        assertEquals(1, driver.handles.single().releaseCalls)
        assertTrue(source.closed)
    }

    @Test
    fun `first chunk that reaches two seconds starts playback without waiting`() = runTest {
        val driver = FakeStreamDriver()
        val source = ScriptedSource(rate, listOf(pcm(2.36), pcm(2.0) + marker))
        val job = launch { StreamPlaybackSession(driver).play(source) }
        advanceUntilIdle()

        assertEquals(
            listOf(
                "read:0", "start", "write:${pcm(2.36).size - 12}", "read:1", "write:${pcm(2.0).size + 12}",
                "read:2", "finish:${(pcm(2.36).size + pcm(2.0).size) / 2}",
            ),
            events,
        )
        driver.finishPlayback()
        advanceUntilIdle()
        assertTrue(job.isCompleted && !job.isCancelled)
    }

    @Test
    fun `short stream starts immediately when it ends`() = runTest {
        val driver = FakeStreamDriver()
        val source = ScriptedSource(rate, listOf(pcm(0.5) + marker))
        val job = launch { StreamPlaybackSession(driver).play(source) }
        advanceUntilIdle()

        assertEquals(
            "流先结束且未达阈值 → 立即起播（短句不等缓冲）",
            listOf("read:0", "read:1", "start", "write:${pcm(0.5).size}", "finish:${(0.5 * rate).toInt()}"),
            events,
        )
        driver.finishPlayback()
        advanceUntilIdle()
        assertTrue(job.isCompleted && !job.isCancelled)
    }

    @Test
    fun `stream truncated before start is not started and source is closed`() = runTest {
        val driver = FakeStreamDriver()
        val source = ScriptedSource(rate, listOf(pcm(1.0))) // 没有结束标记就结束

        val error = runCatching { StreamPlaybackSession(driver).play(source) }.exceptionOrNull()

        assertTrue("出声前截断 → 可回落", error is StreamNotStartedException)
        assertTrue(driver.startedSampleRates.isEmpty())
        assertNull(driver.finishedFrames)
        assertTrue("失败路径也关闭源", source.closed)
    }

    @Test
    fun `stream truncated after start fails as interrupted without completing`() = runTest {
        val driver = FakeStreamDriver()
        val source = ScriptedSource(rate, listOf(pcm(2.4), pcm(0.4))) // 出声后截断

        val error = runCatching { StreamPlaybackSession(driver).play(source) }.exceptionOrNull()

        assertEquals(STREAM_INTERRUPTED_MESSAGE, (error as AudioEngineException).userMessage)
        assertEquals(1, driver.startedSampleRates.size)
        assertNull("截断的流没有完成点", driver.finishedFrames)
        assertEquals(1, driver.handles.single().releaseCalls)
        assertTrue(source.closed)
    }

    @Test
    fun `stream of only the end marker is not started`() = runTest {
        val driver = FakeStreamDriver()
        val source = ScriptedSource(rate, listOf(marker))

        val error = runCatching { StreamPlaybackSession(driver).play(source) }.exceptionOrNull()

        assertTrue(error is StreamNotStartedException)
        assertTrue(driver.startedSampleRates.isEmpty())
        assertTrue(source.closed)
    }

    @Test
    fun `read error before start is not started and after start is interrupted`() = runTest {
        val earlyDriver = FakeStreamDriver()
        val early = FailingSource(rate, chunks = listOf(pcm(1.0)), failAtIndex = 1)
        val earlyError = runCatching { StreamPlaybackSession(earlyDriver).play(early) }.exceptionOrNull()
        assertTrue(earlyError is StreamNotStartedException)
        assertTrue(earlyDriver.startedSampleRates.isEmpty())
        assertTrue(early.closed)

        val lateDriver = FakeStreamDriver()
        val late = FailingSource(rate, chunks = listOf(pcm(2.4)), failAtIndex = 1)
        val lateError = runCatching { StreamPlaybackSession(lateDriver).play(late) }.exceptionOrNull()
        assertEquals(STREAM_INTERRUPTED_MESSAGE, (lateError as AudioEngineException).userMessage)
        assertEquals(1, lateDriver.startedSampleRates.size)
        assertEquals(1, lateDriver.handles.single().releaseCalls)
        assertTrue(late.closed)
    }

    @Test
    fun `driver start failure is reported as not started`() = runTest {
        val driver = FakeStreamDriver().apply { startError = AudioEngineException("播放失败，可点击重试") }
        val source = ScriptedSource(rate, listOf(pcm(2.4) + marker))

        val error = runCatching { StreamPlaybackSession(driver).play(source) }.exceptionOrNull()

        assertTrue("轨道没起来 = 扬声器没出声 → 可回落", error is StreamNotStartedException)
        assertTrue(source.closed)
    }

    @Test
    fun `stop while playing cancels without faking completion`() = runTest {
        val driver = FakeStreamDriver()
        val session = StreamPlaybackSession(driver)
        val source = ScriptedSource(rate, listOf(pcm(2.4), pcm(2.0) + marker))
        val job = launch { session.play(source) }
        advanceUntilIdle()
        assertTrue(job.isActive)

        session.stop()

        job.join()
        assertTrue("停止必须结束播放（取消语义）", job.isCancelled)
        assertEquals("停止必须立即暂停驱动", 1, driver.handles.single().pauseCalls)
        assertEquals(1, driver.handles.single().releaseCalls)
        assertTrue("停止即关闭源（让阻塞中的读立即失败）", source.closed)
        driver.finishPlayback() // 迟到的回调不得改变取消结论
        assertTrue("停止绝不当作播完", job.isCancelled)
    }

    @Test
    fun `stop during buffering before start cancels and never starts driver`() = runTest {
        val driver = FakeStreamDriver()
        val session = StreamPlaybackSession(driver)
        val source = ScriptedSource(rate, listOf(pcm(1.0), pcm(1.0) + marker)).apply { blockAtIndex = 1 }
        val job = launch { session.play(source) }
        advanceUntilIdle()
        assertTrue("未攒够 2 s：尚未起播，卡在等下一块", driver.startedSampleRates.isEmpty())

        session.stop()

        job.join()
        assertTrue(job.isCancelled)
        assertTrue(driver.startedSampleRates.isEmpty())
        assertTrue(source.closed)
    }

    @Test
    fun `new playback supersedes in-flight stream and closes old source`() = runTest {
        val driver = FakeStreamDriver()
        val session = StreamPlaybackSession(driver)
        val old = ScriptedSource(rate, listOf(pcm(2.4))).apply { blockAtIndex = 1 }
        val oldJob = launch { session.play(old) }
        advanceUntilIdle()
        assertEquals(1, driver.startedSampleRates.size)

        val fresh = ScriptedSource(rate, listOf(pcm(0.5) + marker))
        val newJob = launch { session.play(fresh) }
        advanceUntilIdle()

        oldJob.join()
        assertTrue("旧尝试以取消收尾", oldJob.isCancelled)
        assertEquals("旧轨道被 pause", 1, driver.handles[0].pauseCalls)
        assertEquals(1, driver.handles[0].releaseCalls)
        assertTrue(old.closed)
        assertTrue(newJob.isActive)
        driver.finishPlayback()
        advanceUntilIdle()
        assertTrue(newJob.isCompleted && !newJob.isCancelled)
    }

    @Test
    fun `engine with wav-only driver reports stream as not started and closes source`() = runTest {
        val wavOnlyDriver = object : WavPlaybackDriver {
            override fun start(spec: WavCodec.PcmSpec, onPlaybackFinished: () -> Unit): WavPlaybackDriver.Handle = error("not used")
        }
        val engine = AndroidWavPlaybackEngine(Dispatchers.Unconfined, wavOnlyDriver)
        val source = ScriptedSource(rate, listOf(pcm(0.5) + marker))

        val error = runCatching { engine.playStream(source) }.exceptionOrNull()

        assertTrue(error is StreamNotStartedException)
        assertTrue(source.closed)
    }
}
