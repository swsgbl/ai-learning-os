package com.ailearningos.app.ui.voice

import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.model.VoiceTranscription
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.narration.NarrationItem
import com.ailearningos.app.narration.NarratorStatus
import com.ailearningos.app.testutil.FakeAudioCaptureEngine
import com.ailearningos.app.testutil.FakeAudioFocus
import com.ailearningos.app.testutil.FakeNarratorServiceBridge
import com.ailearningos.app.testutil.FakeVoiceGateway
import com.ailearningos.app.testutil.GatedPlaybackEngine
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.voice.AudioEngineException
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.cancel
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test

/** 「说一句话填进输入框」：搜索框、学习目标的语音输入 */
class SpeechInputViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var gateway: FakeVoiceGateway
    private lateinit var capture: FakeAudioCaptureEngine
    private val heard = mutableListOf<String>()
    private val scopes = mutableListOf<CoroutineScope>()

    @Before
    fun setUp() {
        gateway = FakeVoiceGateway()
        capture = FakeAudioCaptureEngine()
    }

    @After
    fun tearDown() {
        scopes.forEach { it.cancel() }
    }

    private fun runSpeechTest(block: suspend TestScope.() -> Unit) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        block()
    }

    private fun newScope(): CoroutineScope = CoroutineScope(mainDispatcherRule.testDispatcher).also { scopes.add(it) }

    private fun newViewModel(narrator: Narrator? = null): SpeechInputViewModel {
        val model = SpeechInputViewModel(gateway, capture, narrator)
        newScope().launch { model.results.collect { heard.add(it) } }
        return model
    }

    private fun hears(text: String) {
        gateway.transcribeResult = Result.success(VoiceTranscription(text = text, confidence = 0.9, provider = "fake"))
    }

    // ---------- 正常一轮 ----------

    @Test
    fun `tap starts recording and the second tap fills in what was heard`() = runSpeechTest {
        hears("  导数  ")
        val model = newViewModel()
        model.setMicGranted(true)

        model.toggle()

        assertEquals(SpeechInputStatus.Recording, model.state.value.status)
        assertTrue(capture.isActive)
        assertEquals(1, capture.startCalls)

        model.toggle()
        advanceUntilIdle()

        assertEquals(SpeechInputStatus.Idle, model.state.value.status)
        assertFalse(capture.isActive)
        assertEquals(listOf("导数"), heard) // 首尾空白去掉后交给页面
        assertNull(model.state.value.notice)
    }

    @Test
    fun `nothing heard says so and fills nothing`() = runSpeechTest {
        hears("   ")
        val model = newViewModel()
        model.setMicGranted(true)

        model.toggle()
        model.toggle()
        advanceUntilIdle()

        assertEquals(SPEECH_NOTHING_HEARD, model.state.value.notice)
        assertTrue(heard.isEmpty())
        assertEquals(SpeechInputStatus.Idle, model.state.value.status)
    }

    @Test
    fun `without mic permission it explains instead of recording`() {
        val model = newViewModel()

        model.toggle()

        assertEquals(SpeechInputStatus.Idle, model.state.value.status)
        assertEquals(0, capture.startCalls)
        assertTrue(model.state.value.notice.orEmpty().contains("麦克风权限"))
        model.clearNotice()
        assertNull(model.state.value.notice)
    }

    // ---------- 失败如实说 ----------

    @Test
    fun `capture start failure is reported and nothing is recorded`() = runSpeechTest {
        capture.startError = AudioEngineException("录音设备不可用")
        val model = newViewModel()
        model.setMicGranted(true)

        model.toggle()
        advanceUntilIdle()

        assertEquals(SpeechInputStatus.Idle, model.state.value.status)
        assertEquals("录音设备不可用", model.state.value.notice)
        assertTrue(heard.isEmpty())
    }

    @Test
    fun `transcription failure is reported and never turns into a made-up result`() = runSpeechTest {
        gateway.transcribeResult = Result.failure(AppError(AppErrorKind.UNEXPECTED))
        val model = newViewModel()
        model.setMicGranted(true)

        model.toggle()
        model.toggle()
        advanceUntilIdle()

        assertEquals(SpeechInputStatus.Idle, model.state.value.status)
        assertEquals(AppError(AppErrorKind.UNEXPECTED).userMessage, model.state.value.notice)
        assertTrue(heard.isEmpty())
    }

    // ---------- 离开页面：麦克风要还回去 ----------

    @Test
    fun `leaving mid-recording gives the microphone back and transcribes nothing`() = runSpeechTest {
        val model = newViewModel()
        model.setMicGranted(true)
        model.toggle()
        assertTrue(capture.isActive)

        model.cancel()
        advanceUntilIdle()

        assertEquals(SpeechInputStatus.Idle, model.state.value.status)
        assertEquals("页面离开必须收掉录音，否则麦克风一直开着", 1, capture.cancelCalls)
        assertFalse(capture.isActive)
        assertEquals("作废的录音不识别", 0, capture.stopCalls)
        assertTrue(heard.isEmpty())
    }

    @Test
    fun `clearing the page mid-recording also gives the microphone back`() = runSpeechTest {
        // ViewModel.clear() 先取消作用域再调 onCleared：收录音不能指望已取消的作用域
        val store = ViewModelStore()
        val model = ViewModelProvider(
            store,
            object : ViewModelProvider.Factory {
                @Suppress("UNCHECKED_CAST")
                override fun <T : ViewModel> create(modelClass: Class<T>): T = newViewModel() as T
            },
        )[SpeechInputViewModel::class.java]
        model.setMicGranted(true)
        model.toggle()
        assertTrue(capture.isActive)

        store.clear()

        assertEquals(1, capture.cancelCalls)
        assertFalse(capture.isActive)
        advanceUntilIdle()
        assertTrue(heard.isEmpty())
    }

    @Test
    fun `cancel while idle does not touch the microphone`() {
        val model = newViewModel()

        model.cancel()

        assertEquals(0, capture.cancelCalls)
    }

    // ---------- 与 AI 讲师互相让路 ----------

    @Test
    fun `starting to record pauses the AI lecturer so it does not hear itself`() = runNarratorScope { narrator, engine ->
        narrator.play("课程", listOf(NarrationItem(id = "a", heading = "第一章", paragraphs = listOf("一。"))))
        assertEquals(NarratorStatus.Playing, narrator.state.value.status)
        val model = newViewModel(narrator)
        model.setMicGranted(true)

        model.toggle()

        assertEquals(NarratorStatus.Paused, narrator.state.value.status)
        assertTrue(narrator.state.value.hasContent) // 讲课内容留着，说完话可以继续听
        assertEquals(SpeechInputStatus.Recording, model.state.value.status)
        engine.finishCurrent()
        assertEquals(NarratorStatus.Paused, narrator.state.value.status)
    }

    private fun runNarratorScope(
        block: suspend TestScope.(Narrator, GatedPlaybackEngine) -> Unit,
    ) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        val engine = GatedPlaybackEngine()
        val narrator = Narrator(gateway, engine, FakeAudioFocus(), FakeNarratorServiceBridge(), newScope())
        block(narrator, engine)
    }
}
