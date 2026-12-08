package com.ailearningos.app.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.local.VoiceResumeSlot
import com.ailearningos.app.data.model.VoiceIntentResult
import com.ailearningos.app.data.model.VoiceTranscription
import com.ailearningos.app.testutil.FakeAudioCaptureEngine
import com.ailearningos.app.testutil.FakeAudioPlaybackEngine
import com.ailearningos.app.testutil.FakeExamGateway
import com.ailearningos.app.testutil.FakeExamResumeStore
import com.ailearningos.app.testutil.FakeVoiceGateway
import com.ailearningos.app.testutil.FakeVoiceResumeStore
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.testutil.examSessionFixture
import com.ailearningos.app.testutil.voiceQuestionFixture
import com.ailearningos.app.testutil.voiceSessionFixture
import com.ailearningos.app.data.model.VoiceResume
import com.ailearningos.app.data.VoiceGateway
import com.ailearningos.app.narration.NarrationItem
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.narration.NarratorStatus
import com.ailearningos.app.testutil.FakeAudioFocus
import com.ailearningos.app.testutil.FakeNarratorServiceBridge
import com.ailearningos.app.testutil.GatedPlaybackEngine
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.CoroutineScope
import com.ailearningos.app.ui.voice.VoiceEntry
import com.ailearningos.app.ui.voice.VoiceLive
import com.ailearningos.app.ui.voice.VoiceUiState
import com.ailearningos.app.ui.voice.VoiceViewModel
import com.ailearningos.app.ui.voice.BLANK_TRANSCRIPT_NOTICE
import com.ailearningos.app.ui.voice.WRITTEN_ANSWER_ANNOUNCEMENT
import com.ailearningos.app.ui.voice.WRITTEN_ANSWER_DRAFT_NOTICE
import com.ailearningos.app.voice.AudioEngineException
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test

/**
 * 语音陪练状态机（M12-03）：开新/恢复、读题播报链、命令/意图作答、
 * 澄清、下题循环、全卷报告、409 对齐、TTS 失败降级、权限降级、trace 上报。
 *
 * 调度隔离（防挂死约定，与 ExamViewModelTest 同款）：
 * - runTest 与 MainDispatcherRule 共享同一 testScheduler；
 * - VM 的播报链为嵌套 launch，fake 网关不真正挂起，每个用例经
 *   [runVoiceTest] 在测试体内 finally 先 cancel 全部 viewModelScope 再收尾。
 */
class VoiceViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var gateway: FakeVoiceGateway
    private lateinit var examGateway: FakeExamGateway
    private lateinit var voiceResumeStore: FakeVoiceResumeStore
    private lateinit var capture: FakeAudioCaptureEngine
    private lateinit var playback: FakeAudioPlaybackEngine

    /** fake 时钟：每次读取自增，保证耗时 span 恒为正（trace 可断言） */
    private var nowMillis = 1_000_000L

    private val created = mutableListOf<VoiceViewModel>()

    @Before
    fun setUp() {
        gateway = FakeVoiceGateway()
        examGateway = FakeExamGateway()
        voiceResumeStore = FakeVoiceResumeStore()
        capture = FakeAudioCaptureEngine()
        playback = FakeAudioPlaybackEngine()
    }

    private fun runVoiceTest(block: suspend TestScope.() -> Unit) = runTest(
        mainDispatcherRule.testDispatcher.scheduler,
    ) {
        try {
            block()
        } finally {
            created.forEach { it.viewModelScope.cancel() }
        }
    }

    private fun newViewModel(entry: VoiceEntry, narrator: Narrator? = null): VoiceViewModel {
        val model = VoiceViewModel(
            voice = gateway,
            exam = examGateway,
            resumeStore = voiceResumeStore,
            capture = capture,
            playback = playback,
            entry = entry,
            narrator = narrator,
            clock = { ++nowMillis },
        )
        created.add(model)
        return model
    }

    private fun live(model: VoiceViewModel): VoiceLive {
        val state = model.state.value
        assertTrue("应处于 Live 态，实际 $state", state is VoiceUiState.Live)
        return (state as VoiceUiState.Live).value
    }

    /** 同步推进到 WAITING_ANSWER（start_reading → 播题干 → 读选项播完） */
    private fun advanceToWaiting(model: VoiceViewModel) {
        model.sendCommand("start_reading")
        assertEquals("WAITING_ANSWER", live(model).status)
    }

    // ---------- 开新（Start 入口） ----------

    @Test
    fun `start without slot opens exam creates session and saves resume slot`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        val value = live(model)
        assertEquals("SESSION_READY", value.status)
        assertEquals("exam-fixture-0001", value.examId)
        assertEquals("q1", value.question?.id)
        assertEquals(2, value.questionTotal)
        assertEquals(1, examGateway.startExamCalls.size)
        assertEquals(listOf("exam-fixture-0001"), gateway.createdSessions)
        assertEquals(
            VoiceResumeSlot(sessionId = value.sessionId, examId = "exam-fixture-0001", paperId = "functions-basics"),
            voiceResumeStore.load(),
        )
    }

    @Test
    fun `start with resumable slot continues instead of opening new exam`() = runVoiceTest {
        gateway.sessions["vs-old"] = voiceSessionFixture(
            sessionId = "vs-old",
            status = "WAITING_ANSWER",
        ) to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-old", "exam-fixture-0001", "functions-basics"))

        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        val value = live(model)
        assertEquals("vs-old", value.sessionId)
        assertTrue("恢复进入应显示恢复提示", value.restored)
        assertTrue("不应开新考", examGateway.startExamCalls.isEmpty())
        assertTrue("不应建新语音会话", gateway.createdSessions.isEmpty())
        assertEquals(VoiceResumeSlot("vs-old", "exam-fixture-0001", "functions-basics"), voiceResumeStore.load())
    }

    @Test
    fun `voice practice tapped on another paper does not resume the first paper session`() = runVoiceTest {
        // A 卷（另一份试卷）没听完的会话占着槽位；用户点的是 functions-basics 的「语音陪练」
        gateway.sessions["vs-other"] = voiceSessionFixture(
            sessionId = "vs-other",
            status = "WAITING_ANSWER",
        ) to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-other", "exam-other", "algorithms-basics"))

        val value = live(newViewModel(VoiceEntry.Start("functions-basics")))

        assertEquals("exam-fixture-0001", value.examId)
        assertTrue("点的是另一份卷：应按点击意图开新考", examGateway.startExamCalls == listOf("functions-basics"))
        assertEquals("functions-basics", voiceResumeStore.load()?.paperId)
    }

    @Test
    fun `a slot saved by an old version without paper id is not resumed`() = runVoiceTest {
        gateway.sessions["vs-legacy"] = voiceSessionFixture(sessionId = "vs-legacy", status = "WAITING_ANSWER") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-legacy", "exam-old"))

        val value = live(newViewModel(VoiceEntry.Start("functions-basics")))

        assertEquals("exam-fixture-0001", value.examId)
        assertEquals(1, examGateway.startExamCalls.size)
    }

    @Test
    fun `start with missing slot session clears and opens new`() = runVoiceTest {
        voiceResumeStore.seed(VoiceResumeSlot("vs-gone", "exam-fixture-0001", "functions-basics"))

        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        assertEquals("SESSION_READY", live(model).status)
        assertEquals(1, voiceResumeStore.clearCount)
        assertEquals(1, examGateway.startExamCalls.size)
    }

    @Test
    fun `start with terminal slot session clears and opens new`() = runVoiceTest {
        gateway.sessions["vs-done"] = voiceSessionFixture(sessionId = "vs-done", status = "REPORT_READY") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-done", "exam-fixture-0001", "functions-basics"))

        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        assertEquals("SESSION_READY", live(model).status)
        assertEquals(1, voiceResumeStore.clearCount)
        assertEquals(1, examGateway.startExamCalls.size)
    }

    @Test
    fun `start with resume network failure reports unavailable without new exam`() = runVoiceTest {
        voiceResumeStore.seed(VoiceResumeSlot("vs-x", "exam-fixture-0001", "functions-basics"))
        gateway.failNextResume = AppError(AppErrorKind.NETWORK)

        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        val state = model.state.value
        assertTrue("网络失败应如实报错，实际 $state", state is VoiceUiState.Unavailable)
        assertTrue("不得盲目开新考", examGateway.startExamCalls.isEmpty())
    }

    // ---------- 恢复（Resume 入口） ----------

    @Test
    fun `resume entry adopts server state with restored banner`() = runVoiceTest {
        gateway.sessions["vs-r"] = voiceSessionFixture(sessionId = "vs-r", status = "ANSWER_COMMITTED") to
            linkedMapOf("q1" to "B")

        val model = newViewModel(VoiceEntry.Resume("vs-r"))

        val value = live(model)
        assertEquals("ANSWER_COMMITTED", value.status)
        assertEquals("B", value.committedAnswer)
        assertTrue(value.restored)
        assertEquals("q1", value.question?.id)
    }

    @Test
    fun `resume entry terminal session reports unavailable and clears slot`() = runVoiceTest {
        gateway.sessions["vs-done"] = voiceSessionFixture(sessionId = "vs-done", status = "REPORT_READY") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-done", "exam-fixture-0001", "functions-basics"))

        val model = newViewModel(VoiceEntry.Resume("vs-done"))

        val state = model.state.value
        assertTrue(state is VoiceUiState.Unavailable)
        assertEquals(1, voiceResumeStore.clearCount)
    }

    // ---------- 读题播报链 ----------

    @Test
    fun `start reading announces stem then options then waits for answer`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertEquals(2, playback.played.size) // 题干 + 选项各一次
        assertTrue(gateway.synthesizeTexts.first().contains("单调递增区间"))
        assertTrue(gateway.synthesizeTexts[1].contains("选项A"))
        assertEquals(listOf("start_reading", "question_read", "options_read"), gateway.commands.map { it.second })
        assertTrue(gateway.traces.any { it.first == "tts" })
    }

    @Test
    fun `announce prefers the speech stream and sends no client tts trace`() = runVoiceTest {
        playback.streamError = null // 流式可用
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertEquals("题干 + 选项各一次流式播放", 2, playback.streamed.size)
        assertEquals(listOf("start_reading", "question_read", "options_read"), gateway.commands.map { it.second })
        assertTrue("流式路径零整段合成", gateway.synthesizeTexts.isEmpty())
        assertTrue("流式路径零客户端 tts 埋点（服务端端点自动埋点为权威）", gateway.traces.none { it.first == "tts" })
    }

    @Test
    fun `stream not started falls back to whole clip and keeps tts trace on that path`() = runVoiceTest {
        // FakeAudioPlaybackEngine.streamError 缺省即 StreamNotStartedException（扬声器未出声）
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        assertEquals("WAITING_ANSWER", live(model).status)
        assertEquals("每段先试流式", 2, gateway.streamTexts.size)
        assertEquals("未能开始 → 回落整段 WAV", 2, gateway.synthesizeTexts.size)
        assertEquals(2, playback.played.size)
        assertTrue("回落通道保留客户端 tts trace", gateway.traces.any { it.first == "tts" })
    }

    @Test
    fun `stream interrupted after audio started fails honestly without fallback`() = runVoiceTest {
        playback.streamError = com.ailearningos.app.voice.AudioEngineException("语音流中断，可点击重试，或直接点选项作答")
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("READING_QUESTION", value.status)
        assertNotNull("出声后的中断必须可见", value.ttsError)
        assertEquals("中断原因要具体（音频引擎自带的面向用户文案）", "语音流中断，可点击重试，或直接点选项作答", value.ttsError)
        assertTrue("出声后不回落整段（已经读了一半，不重播）", gateway.synthesizeTexts.isEmpty())
        assertTrue(gateway.commands.none { it.second == "question_read" })
    }

    @Test
    fun `restored during announcement replays current question`() = runVoiceTest {
        gateway.sessions["vs-mid"] = voiceSessionFixture(sessionId = "vs-mid", status = "READING_OPTIONS") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-mid", "exam-fixture-0001"))

        val model = newViewModel(VoiceEntry.Resume("vs-mid"))

        // 播报期断线重连：凭服务端返回的当前题重播（读选项段）→ 播完进倾听
        assertEquals("WAITING_ANSWER", live(model).status)
        assertTrue(gateway.synthesizeTexts.isNotEmpty())
        assertTrue(gateway.synthesizeTexts.first().contains("选项A"))
    }

    @Test
    fun `choose option during announcement prompts notice without submitting`() = runVoiceTest {
        gateway.synthesizeResult = Result.failure(AppError(AppErrorKind.SERVER)) // 链停在 READING_QUESTION
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        model.sendCommand("start_reading")
        assertEquals("READING_QUESTION", live(model).status)

        model.chooseOption("B")

        assertEquals("READING_QUESTION", live(model).status)
        assertNotNull(live(model).notice)
        assertTrue(gateway.commands.none { it.second == "answer_proposed" })
    }

    @Test
    fun `tts failure stops chain with retryable error and does not advance`() = runVoiceTest {
        gateway.synthesizeResult = Result.failure(AppError(AppErrorKind.SERVER))
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("READING_QUESTION", value.status)
        assertNotNull("播报失败必须可见", value.ttsError)
        assertEquals("回落整段时 API 的失败要具体", "服务暂时不可用，请稍后重试；可点击重试，或直接点选项作答", value.ttsError)
        assertTrue(gateway.commands.none { it.second == "question_read" })

        // 重试播报恢复链路（synthesize 恢复成功）
        gateway.synthesizeResult = Result.success(com.ailearningos.app.voice.WavCodec.wrapPcm16(ByteArray(16)))
        model.retryAnnounce()
        assertEquals("WAITING_ANSWER", live(model).status)
        assertNull(live(model).ttsError)
    }

    @Test
    fun `network failure during wav fallback says so instead of generic playback failure`() = runVoiceTest {
        gateway.synthesizeResult = Result.failure(AppError(AppErrorKind.NETWORK))
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("READING_QUESTION", value.status)
        assertEquals("无法连接 API，请检查网络后重试；可点击重试，或直接点选项作答", value.ttsError)
        assertTrue(gateway.commands.none { it.second == "question_read" })
    }

    @Test
    fun `playback failure shows retryable error and skip path advances manually`() = runVoiceTest {
        playback.playError = IllegalStateException("track died")
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        assertEquals("READING_QUESTION", live(model).status)
        assertEquals(
            "未知异常用通用文案，不把异常文本透给用户",
            "语音播报失败，可点击重试，或直接点选项作答",
            live(model).ttsError,
        )

        model.sendCommand("question_read") // 用户手动推进（跳过播报）
        assertEquals("READING_OPTIONS", live(model).status)
    }

    @Test
    fun `announce failure message keeps engine wording and adds the retry hint to api wording`() {
        val hint = "可点击重试，或直接点选项作答"
        // 音频引擎文案已带后半句：原样
        assertEquals(
            "语音流中断，可点击重试，或直接点选项作答",
            com.ailearningos.app.ui.voice.announceFailureMessage(AudioEngineException("语音流中断，可点击重试，或直接点选项作答")),
        )
        // API 文案没带后半句：补上，用分号隔开
        assertEquals(
            "登录状态已失效，请重新登录；$hint",
            com.ailearningos.app.ui.voice.announceFailureMessage(AppError(AppErrorKind.UNAUTHORIZED)),
        )
        assertEquals(
            "API 地址未配置或无效，请在设置中修改；$hint",
            com.ailearningos.app.ui.voice.announceFailureMessage(AppError(AppErrorKind.BAD_CONFIG)),
        )
        // 未知异常：通用文案，绝不透出 cause.message
        assertEquals(
            "语音播报失败，$hint",
            com.ailearningos.app.ui.voice.announceFailureMessage(IllegalStateException("track died / 10.0.0.5:8000")),
        )
        assertEquals("语音播报失败，$hint", com.ailearningos.app.ui.voice.announceFailureMessage(RuntimeException()))
    }

    // ---------- 作答 ----------

    @Test
    fun `choose option in waiting submits answer`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.chooseOption("B")

        val value = live(model)
        assertEquals("ANSWER_COMMITTED", value.status)
        val answers = gateway.sessions[value.sessionId]?.second
        assertEquals("B", answers?.get("q1"))
    }

    @Test
    fun `submit transcript applies intent from server`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.setInputText("选 B")
        model.submitTranscript()

        val value = live(model)
        assertEquals("ANSWER_COMMITTED", value.status)
        assertEquals("", value.inputText)
        assertEquals(listOf("选 B"), gateway.intents)
    }

    @Test
    fun `unknown transcript shows notice without state change`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.setInputText("今天天气不错")
        model.submitTranscript()

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertNotNull(value.notice)
    }

    @Test
    fun `clarified intent enters clarifying with question`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        gateway.intentHandler = { transcript ->
            VoiceIntentResult(
                transcript = transcript,
                intent = "choose",
                letter = null,
                ordinal = 2,
                ambiguous = true,
                fsmCommand = "answer_clarify",
                fsmApplied = true,
                appliedEvent = "answer_clarify",
                session = gateway.command(model.let { live(it).sessionId }, "answer_clarify", "q1", transcript).session,
                clarifiedQuestion = "没有听清，请再说一遍具体选项。",
            )
        }

        model.setInputText("第二个")
        model.submitTranscript()

        val value = live(model)
        assertEquals("CLARIFYING", value.status)
        assertEquals("没有听清，请再说一遍具体选项。", value.clarifiedQuestion)
        assertTrue(gateway.synthesizeTexts.any { it.contains("没有听清") }) // 澄清语自动播报
    }

    // ---------- 下题循环与报告 ----------

    @Test
    fun `commit confirmed then start reading advances index with fresh answer view`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.chooseOption("B")
        assertEquals("ANSWER_COMMITTED", live(model).status)

        model.sendCommand("commit_confirmed")
        assertEquals("NEXT_QUESTION", live(model).status)

        model.sendCommand("start_reading")

        // 新题自动播报链（题干→选项）完成后停在倾听
        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertEquals(1, value.questionIndex)
        assertEquals("q2", value.question?.id)
        assertNull("换题后旧答案不展示", value.committedAnswer)
    }

    @Test
    fun `report ready then request report submits exam and shows projection`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.chooseOption("B")
        model.sendCommand("commit_confirmed")
        model.sendCommand("report_ready")

        assertEquals("REPORT_READY", live(model).status)
        model.requestReport()

        val state = model.state.value
        assertTrue("应进入报告态，实际 $state", state is VoiceUiState.Report)
        val report = (state as VoiceUiState.Report).value
        assertTrue(report.spokenText.contains("考试完成"))
        assertEquals(1, examGateway.submitCalls.size) // 判分来源：先提交考试
        assertNull("报告获取后恢复槽必须清空", voiceResumeStore.load())
    }

    @Test
    fun `end command reaches terminal and clears resume slot`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.sendCommand("end")

        assertEquals("REPORT_READY", live(model).status)
        assertEquals(1, voiceResumeStore.clearCount)
    }

    @Test
    fun `request report failure keeps live with retryable error`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.sendCommand("end")
        examGateway.submitResult = Result.failure(AppError(AppErrorKind.NETWORK))

        model.requestReport()

        val value = live(model)
        assertEquals("REPORT_READY", value.status)
        assertNotNull(value.error)
    }

    // ---------- 考试已结束（超时 / 交卷）：语音会话状态不随考试状态变，得看考试本身 ----------

    private val expiredMessage =
        "考试时间已到，不能再作答。已提交的答案会照常判分，可结束陪练查看本次结果。"

    @Test
    fun `resuming a session whose exam expired says so and refuses answers instead of a dead end`() = runVoiceTest {
        gateway.sessions["vs-old"] = voiceSessionFixture(sessionId = "vs-old", status = "WAITING_ANSWER") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-old", "exam-fixture-0001", "functions-basics"))
        examGateway.session = examSessionFixture(status = "expired")

        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        val value = live(model)
        assertEquals("vs-old", value.sessionId) // 仍续接：已提交的答案还在，不另开一场
        assertTrue(examGateway.startExamCalls.isEmpty())
        assertEquals(expiredMessage, value.examClosed)
        assertFalse("考试已结束就不能再作答", value.acceptsAnswer)

        model.chooseOption("B")
        assertTrue("不把答案发给服务端", gateway.commands.none { it.second == "answer_proposed" })

        model.sendCommand("end") // 唯一有意义的动作：结束陪练去看结果
        assertEquals("REPORT_READY", live(model).status)
    }

    @Test
    fun `resuming into an expired exam does not read the question aloud`() = runVoiceTest {
        gateway.sessions["vs-old"] = voiceSessionFixture(sessionId = "vs-old", status = "READING_QUESTION") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-old", "exam-fixture-0001", "functions-basics"))
        examGateway.session = examSessionFixture(status = "expired")

        newViewModel(VoiceEntry.Start("functions-basics"))

        assertTrue(playback.played.isEmpty() && playback.streamed.isEmpty())
        assertTrue(gateway.synthesizeTexts.isEmpty())
        assertTrue(gateway.commands.none { it.second == "question_read" })
    }

    @Test
    fun `submitted exam gets its own wording`() = runVoiceTest {
        gateway.sessions["vs-old"] = voiceSessionFixture(sessionId = "vs-old", status = "WAITING_ANSWER") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-old", "exam-fixture-0001", "functions-basics"))
        examGateway.session = examSessionFixture(status = "submitted")

        val value = live(newViewModel(VoiceEntry.Start("functions-basics")))

        assertEquals("这场考试已交卷，不能再作答。可结束陪练查看本次结果。", value.examClosed)
    }

    @Test
    fun `unknown exam status does not invent a closure and does not block the session`() = runVoiceTest {
        gateway.sessions["vs-old"] = voiceSessionFixture(sessionId = "vs-old", status = "WAITING_ANSWER") to linkedMapOf()
        voiceResumeStore.seed(VoiceResumeSlot("vs-old", "exam-fixture-0001", "functions-basics"))
        examGateway.failNextExam = AppError(AppErrorKind.NETWORK)

        val value = live(newViewModel(VoiceEntry.Start("functions-basics")))

        assertNull("查不到考试状态就不下结论", value.examClosed)
        assertTrue(value.acceptsAnswer)
    }

    @Test
    fun `command conflict on an expired exam explains the real cause next to the server error`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        examGateway.session = examGateway.session.copy(status = "expired")

        model.sendCommand("commit_confirmed") // 服务端 409 → 对齐 + 提示

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertNotNull(value.error)
        assertEquals(expiredMessage, value.examClosed)
        assertFalse(value.acceptsAnswer)
    }

    @Test
    fun `exam expiring before the next question is caught when that question loads`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.chooseOption("B")
        model.sendCommand("commit_confirmed")
        examGateway.session = examGateway.session.copy(status = "expired")

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("q2", value.question?.id)
        assertEquals(expiredMessage, value.examClosed)
        // 命令止于「读下一题」：没有再发 question_read，也没有为这道题合成语音
        assertEquals("start_reading", gateway.commands.last().second)
        assertTrue(gateway.synthesizeTexts.none { it.contains("f(x)=x^2") })
    }

    // ---------- 没有选项的题（简答、论述）：不发空的合成请求；答案是一段文字，走 /answers ----------

    @Test
    fun `question without options announces how to answer instead of an empty speech and reaches waiting`() = runVoiceTest {
        gateway = FakeVoiceGateway(
            questions = listOf(
                voiceQuestionFixture(),
                voiceQuestionFixture(id = "q2").copy(type = "short_answer", options = emptyList()),
            ),
        )
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.chooseOption("B")
        model.sendCommand("commit_confirmed")

        model.sendCommand("start_reading")

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertTrue(value.needsWrittenAnswer)
        assertTrue("录音或输入文字都可以作答", value.acceptsAnswer)
        assertFalse("没有可以口述或点选的选项", value.acceptsSpokenOption)
        assertNull("不再是播报失败", value.ttsError)
        assertTrue("没有任何一段是空文本", gateway.synthesizeTexts.none { it.isBlank() })
        assertEquals(WRITTEN_ANSWER_ANNOUNCEMENT, gateway.synthesizeTexts.last())
        assertEquals(
            listOf("start_reading", "question_read", "options_read"),
            gateway.commands.map { it.second }.takeLast(3),
        )
    }

    @Test
    fun `typed answer on a written question is submitted as the answer text`() = runVoiceTest {
        gateway = FakeVoiceGateway(
            questions = listOf(voiceQuestionFixture(id = "q1").copy(type = "essay", options = emptyList())),
        )
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.setInputText("  系统集成是把多个子系统连成一个整体。 ")
        model.submitTranscript()

        val value = live(model)
        assertEquals("ANSWER_COMMITTED", value.status)
        assertEquals("系统集成是把多个子系统连成一个整体。", gateway.sessions[value.sessionId]?.second?.get("q1"))
        assertEquals(listOf("系统集成是把多个子系统连成一个整体。"), gateway.submittedTranscripts)
        assertTrue("自由文本不当命令解析", gateway.intents.isEmpty())
        assertEquals("提交后清空输入框", "", value.inputText)
        assertEquals("系统集成是把多个子系统连成一个整体。", value.committedAnswer)
    }

    @Test
    fun `recorded speech on a written question fills a draft and waits for confirmation`() = runVoiceTest {
        gateway = FakeVoiceGateway(
            questions = listOf(voiceQuestionFixture(id = "q1").copy(type = "essay", options = emptyList())),
        )
        gateway.transcribeResult = Result.success(VoiceTranscription(text = " 对数 ", confidence = 0.9, provider = "fake"))
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.setMicGranted(true)

        model.toggleRecording()
        model.toggleRecording() // 结束录音 → 转写

        // 识别可能有错：先把听到的话放进输入框，不直接记成答案
        assertEquals("对数", live(model).inputText)
        assertEquals(WRITTEN_ANSWER_DRAFT_NOTICE, live(model).notice)
        assertEquals("WAITING_ANSWER", live(model).status)
        assertTrue("确认之前不提交", gateway.submittedAnswers.isEmpty())

        model.submitTranscript()

        assertEquals("ANSWER_COMMITTED", live(model).status)
        assertEquals("对数", gateway.sessions[live(model).sessionId]?.second?.get("q1"))
    }

    @Test
    fun `mic permission read before the session finished loading is not lost`() = runVoiceTest {
        // 真机时序：页面 LaunchedEffect 读到「系统已授权」时，会话请求还在路上
        val gate = CompletableDeferred<Unit>()
        val gated = object : VoiceGateway by gateway {
            override suspend fun resume(sessionId: String): VoiceResume {
                gate.await()
                return gateway.resume(sessionId)
            }
        }
        val model = VoiceViewModel(
            voice = gated,
            exam = examGateway,
            resumeStore = voiceResumeStore,
            capture = capture,
            playback = playback,
            entry = VoiceEntry.Start("functions-basics"),
            clock = { ++nowMillis },
        )
        created.add(model)
        assertEquals(VoiceUiState.Loading, model.state.value)

        model.setMicGranted(true)
        gate.complete(Unit)

        assertTrue("会话加载完不能把已授权状态丢掉", live(model).micGranted)
    }

    @Test
    fun `blank transcript on a written question says nothing was heard and keeps the field`() = runVoiceTest {
        gateway = FakeVoiceGateway(
            questions = listOf(voiceQuestionFixture(id = "q1").copy(type = "essay", options = emptyList())),
        )
        gateway.transcribeResult = Result.success(VoiceTranscription(text = "  ", confidence = 0.0, provider = "fake"))
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.setMicGranted(true)
        model.setInputText("之前打的草稿")

        model.toggleRecording()
        model.toggleRecording() // 结束录音 → 转写为空

        val value = live(model)
        assertEquals(BLANK_TRANSCRIPT_NOTICE, value.notice)
        assertEquals("没识别出字就不动输入框", "之前打的草稿", value.inputText)
        assertEquals("WAITING_ANSWER", value.status)
        assertTrue(gateway.submittedAnswers.isEmpty())
    }

    @Test
    fun `rejected written answer shows the server reason and keeps the draft`() = runVoiceTest {
        gateway = FakeVoiceGateway(
            questions = listOf(voiceQuestionFixture(id = "q1").copy(type = "essay", options = emptyList())),
        )
        gateway.writtenAnswerRejection = "没有听清作答内容。"
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.setInputText("说得太轻")
        model.submitTranscript()

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertTrue(
            "服务端说的原因要显示出来",
            value.clarifiedQuestion.orEmpty().contains("没有听清作答内容"),
        )
        assertEquals("草稿留着，方便修改后重提", "说得太轻", value.inputText)
        assertTrue(gateway.sessions[value.sessionId]?.second?.isEmpty() == true)
    }

    @Test
    fun `unconfirmed draft is not carried into the next question`() = runVoiceTest {
        gateway = FakeVoiceGateway(
            questions = listOf(
                voiceQuestionFixture(id = "q1").copy(type = "short_answer", options = emptyList()),
                voiceQuestionFixture(id = "q2"),
            ),
        )
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.setInputText("上一题没提交的草稿")

        model.sendCommand("skip") // 跳过本题 → 下一题环节（题号在 start_reading 时才推进）
        model.sendCommand("start_reading")

        assertEquals("q2", live(model).question?.id)
        assertEquals("", live(model).inputText)
    }

    @Test
    fun `skipping a failed announcement clears the stale failure once the state moves on`() = runVoiceTest {
        gateway.synthesizeResult = Result.failure(AppError(AppErrorKind.SERVER))
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        model.sendCommand("start_reading")
        model.sendCommand("question_read") // 跳过题干播报
        assertEquals("READING_OPTIONS", live(model).status)
        assertNotNull(live(model).ttsError)

        model.sendCommand("options_read") // 跳过选项播报

        assertEquals("WAITING_ANSWER", live(model).status)
        assertNull("状态推进后不再挂着上一段的「播报失败」", live(model).ttsError)
    }

    // ---------- 错误对齐与播报控制 ----------

    @Test
    fun `command conflict realigns from server and shows error`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        // WAITING_ANSWER 不接受 commit_confirmed：服务端 409 → 客户端对齐 + 提示
        advanceToWaiting(model)
        model.sendCommand("commit_confirmed")

        val value = live(model)
        assertEquals("WAITING_ANSWER", value.status)
        assertNotNull(value.error)
    }

    @Test
    fun `pause stops playback and resume continues`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        model.sendCommand("start_reading")
        assertEquals("WAITING_ANSWER", live(model).status)

        model.pauseAnnounce()

        val paused = live(model)
        assertTrue(paused.paused)
        assertEquals(1, playback.stopCalls)
        assertTrue(gateway.commands.any { it.second == "pause" })

        model.resumeAnnounce()

        val resumed = live(model)
        assertTrue(!resumed.paused)
        assertTrue(gateway.commands.any { it.second == "resume" })
        assertEquals("WAITING_ANSWER", resumed.status) // 播报控制自环不改状态
    }

    @Test
    fun `barge in during announcement moves to waiting`() = runVoiceTest {
        gateway.synthesizeResult = Result.failure(AppError(AppErrorKind.SERVER)) // 停在 READING_QUESTION
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        model.sendCommand("start_reading")
        assertEquals("READING_QUESTION", live(model).status)

        model.bargeIn()

        assertEquals("WAITING_ANSWER", live(model).status)
        assertEquals(1, playback.stopCalls)
    }

    @Test
    fun `leaving the screen stops playback immediately`() = runVoiceTest {
        val store = ViewModelStore()
        val model = ViewModelProvider(
            store,
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T =
                    newViewModel(VoiceEntry.Start("functions-basics")) as T
            },
        )[VoiceViewModel::class.java]
        model.sendCommand("start_reading")
        assertEquals("WAITING_ANSWER", live(model).status)
        assertEquals(0, playback.stopCalls)

        store.clear() // 返回键离开语音页：作用域取消之后调 onCleared

        assertEquals("离开页面 = 立即停播（不等在途流让出、不把已写入的音频播完）", 1, playback.stopCalls)
    }

    // ---------- 录音（真实 ASR 代理链） ----------

    @Test
    fun `toggle recording without mic grant degrades to text with no capture start`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)

        model.toggleRecording()

        val value = live(model)
        assertNotNull("应显示降级提示", value.micNotice)
        assertEquals(0, capture.startCalls)
        assertTrue(!value.recording)
    }

    @Test
    fun `recording round trip transcribes and submits answer`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.setMicGranted(true)

        model.toggleRecording()
        assertTrue(live(model).recording)
        assertEquals(1, capture.startCalls)

        model.toggleRecording()

        val value = live(model)
        assertTrue(!value.recording)
        assertEquals("ANSWER_COMMITTED", value.status) // 转写「选 B」→ intents 提交
        assertEquals(1, capture.stopCalls)
        val answers = gateway.sessions[value.sessionId]?.second
        assertEquals("B", answers?.get("q1"))
        assertTrue(gateway.traces.any { it.first == "asr" })
    }

    @Test
    fun `capture start failure reports honestly without faking recording`() = runVoiceTest {
        capture.startError = AudioEngineException("录音设备不可用，请改用文字作答")
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.setMicGranted(true)

        model.toggleRecording()

        val value = live(model)
        assertTrue(!value.recording)
        assertNotNull(value.error)
    }

    // ---------- trace 尽力而为 ----------

    @Test
    fun `trace failure never breaks the flow`() = runVoiceTest {
        gateway.traceError = AppError(AppErrorKind.SERVER)
        val model = newViewModel(VoiceEntry.Start("functions-basics"))

        model.sendCommand("start_reading")

        assertEquals("WAITING_ANSWER", live(model).status) // 播报链照常完成
    }

    // ---------- 与 AI 讲师共用一个播放引擎 / 离开页面收掉录音 ----------

    @Test
    fun `entering the voice page pauses the AI lecturer`() = runVoiceTest {
        val lecturerScope = CoroutineScope(mainDispatcherRule.testDispatcher)
        try {
            val lecturer = Narrator(
                voice = gateway,
                playback = GatedPlaybackEngine(),
                focus = FakeAudioFocus(),
                service = FakeNarratorServiceBridge(),
                scope = lecturerScope,
            )
            lecturer.play("课程", listOf(NarrationItem(id = "a", heading = "第一章", paragraphs = listOf("一。"))))
            assertEquals(NarratorStatus.Playing, lecturer.state.value.status)

            val model = newViewModel(VoiceEntry.Start("functions-basics"), narrator = lecturer)

            assertEquals(NarratorStatus.Paused, lecturer.state.value.status)
            assertTrue("讲课内容留着，练完可以继续听", lecturer.state.value.hasContent)
            assertEquals("SESSION_READY", live(model).status)
        } finally {
            lecturerScope.cancel()
        }
    }

    @Test
    fun `leaving the page mid-recording gives the microphone back`() = runVoiceTest {
        val store = ViewModelStore()
        val model = ViewModelProvider(
            store,
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T =
                    newViewModel(VoiceEntry.Start("functions-basics")) as T
            },
        )[VoiceViewModel::class.java]
        advanceToWaiting(model)
        model.setMicGranted(true)
        model.toggleRecording()
        assertTrue(live(model).recording)
        assertTrue(capture.isActive)

        store.clear() // 返回键离开：作用域取消之后调 onCleared

        assertEquals("麦克风必须还回去，不能在别的页面后面继续录", 1, capture.cancelCalls)
        assertFalse(capture.isActive)
    }

    @Test
    fun `leaving the screen mid-recording stops the recording and the playback`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        model.setMicGranted(true)
        model.toggleRecording()
        assertTrue(live(model).recording)
        val stopCallsBefore = playback.stopCalls

        model.leaveScreen() // 切到别的标签 / 退到后台：这一页还活着，只是看不见了

        val value = live(model)
        assertFalse(value.recording)
        assertFalse(capture.isActive)
        assertEquals(1, capture.cancelCalls)
        assertEquals("在途播放也要停", stopCallsBefore + 1, playback.stopCalls)
        assertEquals("作废的录音不识别", 0, capture.stopCalls)
    }

    @Test
    fun `leaving the screen with nothing in flight leaves the microphone alone`() = runVoiceTest {
        val model = newViewModel(VoiceEntry.Start("functions-basics"))
        advanceToWaiting(model)
        val stopCallsBefore = playback.stopCalls

        model.leaveScreen()

        assertEquals(0, capture.cancelCalls)
        assertEquals(stopCallsBefore + 1, playback.stopCalls)
    }
}
