package com.ailearningos.app.narration

import com.ailearningos.app.testutil.FakeAudioFocus
import com.ailearningos.app.testutil.FakeNarratorServiceBridge
import com.ailearningos.app.testutil.FakeVoiceGateway
import com.ailearningos.app.testutil.GatedPlaybackEngine
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.voice.AudioEngineException
import com.ailearningos.app.voice.StreamNotStartedException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test

/**
 * AI 讲师的播放内核：一个独立于页面的队列。闸门播放引擎让「播完一段」由测试说了算，
 * 这里验证的是顺序、暂停/继续的位置、跳转、失败时如实报错——不验证声音本身。
 */
class NarratorTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private val gateway = FakeVoiceGateway()
    private val focus = FakeAudioFocus()
    private val service = FakeNarratorServiceBridge()
    private lateinit var engine: GatedPlaybackEngine
    private lateinit var scope: CoroutineScope
    private lateinit var narrator: Narrator

    private val course = listOf(
        NarrationItem(id = "ch1", heading = "第一章", paragraphs = listOf("一。", "二。")),
        NarrationItem(id = "ch2", heading = "第二章", paragraphs = listOf("三。")),
    )

    @Before
    fun setUp() {
        engine = GatedPlaybackEngine()
        scope = CoroutineScope(mainDispatcherRule.testDispatcher)
        narrator = Narrator(gateway, engine, focus, service, scope)
    }

    @After
    fun tearDown() {
        scope.cancel()
    }

    private fun runNarratorTest(block: suspend TestScope.() -> Unit) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        block()
    }

    // ---------- 顺序与结束 ----------

    @Test
    fun `plays every paragraph of every chapter in order and ends`() = runNarratorTest {
        narrator.play("课程", course)

        var state = narrator.state.value
        assertEquals(NarratorStatus.Playing, state.status)
        assertEquals(2, state.items.size)
        assertEquals("课程", state.title)
        assertNull("普通朗读没有来源说明", state.note)
        assertEquals(1, service.runningCalls) // 出声前先把前台媒体服务拉起来（退到后台靠它接着讲）
        assertEquals(1, focus.requests)
        assertTrue(focus.held)

        engine.finishCurrent() // 一。
        state = narrator.state.value
        assertEquals(0, state.itemIndex)
        assertEquals(1, state.paragraphIndex)
        assertEquals("二。", gateway.streamTexts.last())

        engine.finishCurrent() // 二。 → 进入第二章
        state = narrator.state.value
        assertEquals(1, state.itemIndex)
        assertEquals(0, state.paragraphIndex)
        assertEquals("三。", gateway.streamTexts.last())

        engine.finishCurrent() // 三。 → 讲完

        assertEquals(listOf("一。", "二。", "三。"), gateway.streamTexts)
        state = narrator.state.value
        assertEquals(NarratorStatus.Ended, state.status)
        assertFalse(state.hasNext)
        assertTrue(state.hasPrevious)
        assertEquals(1, focus.abandons)
        assertFalse(focus.held)
    }

    // ---------- 暂停 / 继续 ----------

    @Test
    fun `pause keeps the place and resume replays the current paragraph`() = runNarratorTest {
        narrator.play("课程", course)
        val stopsAfterStart = engine.stopCalls // 开始出声前先停掉引擎里在途的播放
        engine.finishCurrent()
        narrator.pause()

        assertEquals(NarratorStatus.Paused, narrator.state.value.status)
        assertEquals(stopsAfterStart + 1, engine.stopCalls) // 在途的那一段被截断，不是播完
        assertEquals(1, focus.abandons)
        assertEquals(0, service.stopCalls) // 暂停不清空：通知栏留着让人继续

        narrator.resume()

        val state = narrator.state.value
        assertEquals(NarratorStatus.Playing, state.status)
        assertEquals(0, state.itemIndex)
        assertEquals(1, state.paragraphIndex) // 从这一段的开头重来，不跳过没播完的话
        assertEquals(listOf("一。", "二。", "二。"), gateway.streamTexts)
        assertEquals(2, focus.requests)
        assertEquals(2, service.runningCalls)
    }

    @Test
    fun `pause and resume while idle do nothing`() = runNarratorTest {
        narrator.pause()
        narrator.resume()
        narrator.stop()

        assertEquals(NarratorState(), narrator.state.value)
        assertEquals(0, service.runningCalls)
        assertEquals(0, service.stopCalls)
        assertEquals(0, engine.stopCalls)
    }

    @Test
    fun `resume after the end starts over from the first chapter`() = runNarratorTest {
        narrator.play("课程", course)
        repeat(3) { engine.finishCurrent() }
        assertEquals(NarratorStatus.Ended, narrator.state.value.status)

        narrator.resume()

        val state = narrator.state.value
        assertEquals(NarratorStatus.Playing, state.status)
        assertEquals(0, state.itemIndex)
        assertEquals(0, state.paragraphIndex)
    }

    // ---------- 跳转 ----------

    @Test
    fun `next and previous move between chapters and keep playing`() = runNarratorTest {
        narrator.play("课程", course)

        narrator.next()

        var state = narrator.state.value
        assertEquals(1, state.itemIndex)
        assertEquals(0, state.paragraphIndex)
        assertEquals(NarratorStatus.Playing, state.status)
        assertEquals("三。", gateway.streamTexts.last())

        narrator.previous()

        state = narrator.state.value
        assertEquals(0, state.itemIndex)
        assertEquals(0, state.paragraphIndex)
        assertEquals(NarratorStatus.Playing, state.status)
    }

    @Test
    fun `previous inside a chapter restarts that chapter`() = runNarratorTest {
        narrator.play("课程", course)
        engine.finishCurrent()
        assertEquals(1, narrator.state.value.paragraphIndex)

        narrator.previous()

        assertEquals(0, narrator.state.value.itemIndex)
        assertEquals(0, narrator.state.value.paragraphIndex)
        assertEquals(NarratorStatus.Playing, narrator.state.value.status)
    }

    @Test
    fun `next on the last chapter and previous on the very first paragraph stay put`() = runNarratorTest {
        narrator.play("课程", course)
        narrator.previous()
        assertEquals(Place(0, 0), position())

        narrator.playFrom(course.lastIndex)
        narrator.next()
        assertEquals(Place(1, 0), position())
        assertEquals(NarratorStatus.Playing, narrator.state.value.status)
    }

    @Test
    fun `playFrom while paused selects the chapter but waits for the listener`() = runNarratorTest {
        narrator.play("课程", course)
        narrator.pause()

        narrator.playFrom(1)

        assertEquals(1, narrator.state.value.itemIndex)
        assertEquals(NarratorStatus.Paused, narrator.state.value.status)
        assertEquals(listOf("一。"), gateway.streamTexts)
    }

    @Test
    fun `a source note travels with the content and is replaced with it`() = runNarratorTest {
        narrator.play("课程", course, note = "这份讲稿由章节要点组织而成")

        assertEquals("这份讲稿由章节要点组织而成", narrator.state.value.note)
        narrator.pause()
        narrator.resume()
        assertEquals("暂停/继续不丢来源说明", "这份讲稿由章节要点组织而成", narrator.state.value.note)

        narrator.play("另一门", course)

        assertNull(narrator.state.value.note)
    }

    @Test
    fun `an out-of-range chapter index is clamped`() = runNarratorTest {
        narrator.play("课程", course)

        narrator.playFrom(99)

        assertEquals(1, narrator.state.value.itemIndex)
    }

    // ---------- 停止 / 替换 ----------

    @Test
    fun `stop clears the queue and dismisses the player`() = runNarratorTest {
        narrator.play("课程", course)

        narrator.stop()

        assertEquals(NarratorState(), narrator.state.value)
        assertEquals(1, service.stopCalls)
        assertEquals(1, focus.abandons)
        // 旧循环已经被取消：事后「放行」那一段也不会再推进任何状态
        engine.finishCurrent()
        assertEquals(NarratorStatus.Idle, narrator.state.value.status)
        assertFalse(engine.speaking)
    }

    @Test
    fun `starting a new lecture replaces what was playing`() = runNarratorTest {
        narrator.play("旧课", course)
        val stopsAfterStart = engine.stopCalls

        narrator.play("新课", listOf(NarrationItem(id = "n", heading = "新", paragraphs = listOf("新的一段。"))))

        val state = narrator.state.value
        assertEquals("新课", state.title)
        assertEquals(listOf("n"), state.items.map { it.id })
        assertEquals("旧课在播的那一段被截断", stopsAfterStart + 1, engine.stopCalls)
        assertEquals(NarratorStatus.Playing, state.status)
        assertEquals("新的一段。", gateway.streamTexts.last())
    }

    @Test
    fun `a cancelled playback loop cannot advance the new queue`() = runNarratorTest {
        narrator.play("课程", course)
        val stale = engine.currentGate // 旧循环正等着这一段「播完」

        narrator.play("课程", course) // 同样的内容从头开始：旧循环作废

        stale.complete(Unit)

        assertEquals(Place(0, 0), position())
        assertEquals(NarratorStatus.Playing, narrator.state.value.status)
    }

    // ---------- 内容清洗 ----------

    @Test
    fun `blank paragraphs and empty chapters never reach the speaker`() = runNarratorTest {
        narrator.play(
            "课程",
            listOf(
                NarrationItem(id = "a", heading = "空章", paragraphs = listOf(" ", "")),
                NarrationItem(id = "b", heading = "有话", paragraphs = listOf("", "  ", "要说的话。")),
            ),
        )

        assertEquals(listOf("b"), narrator.state.value.items.map { it.id })
        assertEquals(listOf("要说的话。"), gateway.streamTexts)

        narrator.stop()
        narrator.play("全是空白", listOf(NarrationItem(id = "a", heading = "空", paragraphs = listOf(" "))))

        assertEquals(NarratorState(), narrator.state.value)
    }

    // ---------- 音频焦点 ----------

    @Test
    fun `losing audio focus pauses and does not resume on its own`() = runNarratorTest {
        narrator.play("课程", course)
        val stopsAfterStart = engine.stopCalls

        focus.lose(transient = true)

        assertEquals(NarratorStatus.Paused, narrator.state.value.status)
        assertEquals(stopsAfterStart + 1, engine.stopCalls)
        assertFalse(focus.held)
    }

    @Test
    fun `no audio focus means no playback and an honest reason`() = runNarratorTest {
        focus.granted = false

        narrator.play("课程", course)

        val state = narrator.state.value
        assertEquals(NarratorStatus.Paused, state.status)
        assertEquals(NARRATION_NO_FOCUS_MESSAGE, state.message)
        assertTrue(state.hasContent) // 内容留着，拿到焦点后可以继续
        assertEquals(0, service.runningCalls)
        assertTrue(gateway.streamTexts.isEmpty())
    }

    // ---------- 失败与回落 ----------

    @Test
    fun `a stream that cannot open falls back to whole-file synthesis`() = runNarratorTest {
        gateway.streamError = IllegalStateException("fake: 流式开不了")
        val single = listOf(NarrationItem(id = "ch1", heading = "第一章", paragraphs = listOf("一。", "二。")))

        narrator.play("课程", single)

        assertEquals(listOf("一。", "二。"), gateway.synthesizeTexts)
        assertEquals(NarratorStatus.Ended, narrator.state.value.status)
    }

    @Test
    fun `a stream that never made a sound falls back to whole-file synthesis`() = runNarratorTest {
        engine.streamFailures.add(StreamNotStartedException("fake: 扬声器还没出声"))
        val single = listOf(NarrationItem(id = "ch1", heading = "第一章", paragraphs = listOf("一。")))

        narrator.play("课程", single)

        assertEquals(listOf("一。"), gateway.synthesizeTexts)
        assertEquals(NarratorStatus.Ended, narrator.state.value.status)
    }

    @Test
    fun `a stream that dies after sound started is not counted as spoken`() = runNarratorTest {
        engine.streamFailures.add(AudioEngineException("fake: 出声之后断了"))
        val single = listOf(NarrationItem(id = "ch1", heading = "第一章", paragraphs = listOf("一。", "二。")))

        narrator.play("课程", single)

        // 这一段没播出来：既不回落（已经出过声，再播一遍会重复）、也不冒充播过
        assertEquals(0, narrator.state.value.paragraphIndex)
        assertTrue(gateway.synthesizeTexts.isEmpty())
        assertEquals(NarratorStatus.Playing, narrator.state.value.status)

        engine.finishCurrent() // 同一段重试成功
        assertEquals(1, narrator.state.value.paragraphIndex)
        assertEquals(listOf("一。", "一。", "二。"), gateway.streamTexts)

        engine.finishCurrent()
        assertEquals(NarratorStatus.Ended, narrator.state.value.status)
    }

    @Test
    fun `two failed paragraphs in a row stop with an honest message`() = runNarratorTest {
        engine.streamFailures.add(AudioEngineException("fake: 第一次失败"))
        engine.streamFailures.add(AudioEngineException("fake: 第二次失败"))

        narrator.play("课程", course)

        val state = narrator.state.value
        assertEquals(NarratorStatus.Failed, state.status)
        assertEquals(NARRATION_FAILED_MESSAGE, state.message)
        assertEquals(0, state.paragraphIndex)
        assertTrue(state.hasContent)
        assertEquals(1, focus.abandons)
        assertFalse(focus.held)
        assertEquals(0, service.stopCalls) // 不悄悄撤掉：告诉用户为什么停了

        narrator.resume() // 网络恢复后点播放：从没播出来的那一段接着来

        assertEquals(NarratorStatus.Playing, narrator.state.value.status)
        assertNull(narrator.state.value.message)
        assertEquals(Place(0, 0), position())
    }

    @Test
    fun `a failure followed by a success resets the failure count`() = runNarratorTest {
        engine.streamFailures.add(AudioEngineException("fake: 偶发失败"))
        val three = listOf(NarrationItem(id = "ch1", heading = "第一章", paragraphs = listOf("一。", "二。", "三。")))

        narrator.play("课程", three)
        engine.finishCurrent() // 一。重试成功
        engine.finishCurrent() // 二。
        engine.finishCurrent() // 三。

        assertEquals(NarratorStatus.Ended, narrator.state.value.status)
        assertNull(narrator.state.value.message)
    }

    @Test
    fun `when whole-file synthesis also fails the paragraph counts as failed`() = runNarratorTest {
        gateway.streamError = StreamNotStartedException("fake: 流式开不了")
        gateway.synthesizeResult = Result.failure(IllegalStateException("fake: 整段也合成不了"))
        val single = listOf(NarrationItem(id = "ch1", heading = "第一章", paragraphs = listOf("一。", "二。")))

        narrator.play("课程", single)

        assertEquals(NarratorStatus.Failed, narrator.state.value.status)
        assertEquals(listOf("一。", "一。"), gateway.synthesizeTexts) // 同一段试了两次就停，不往下走
        assertTrue(engine.played.isEmpty())
    }

    private data class Place(val item: Int, val paragraph: Int)

    private fun position(): Place {
        val state = narrator.state.value
        return Place(state.itemIndex, state.paragraphIndex)
    }
}
