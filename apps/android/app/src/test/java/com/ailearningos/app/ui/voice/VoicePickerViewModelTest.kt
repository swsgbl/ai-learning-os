package com.ailearningos.app.ui.voice

import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.local.VoiceResumeSlot
import com.ailearningos.app.testutil.FakeExamGateway
import com.ailearningos.app.testutil.FakeVoiceGateway
import com.ailearningos.app.testutil.FakeVoiceResumeStore
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.testutil.paperFixture
import com.ailearningos.app.ui.common.ContentState
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

/** 语音陪练选卷页（工作台子菜单）：语音链路、上次进度、全部试卷 */
class VoicePickerViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var voice: FakeVoiceGateway
    private lateinit var exams: FakeExamGateway
    private lateinit var resumeStore: FakeVoiceResumeStore
    private val created = mutableListOf<VoicePickerViewModel>()

    private fun newViewModel(): VoicePickerViewModel =
        VoicePickerViewModel(voice, exams, resumeStore).also(created::add)

    private fun runPickerTest(block: suspend TestScope.() -> Unit) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        voice = FakeVoiceGateway()
        exams = FakeExamGateway()
        resumeStore = FakeVoiceResumeStore()
        try {
            block()
        } finally {
            created.forEach { it.viewModelScope.cancel() }
        }
    }

    @Test
    fun `shows the voice route, the unfinished session and every paper`() = runPickerTest {
        val slot = VoiceResumeSlot(sessionId = "vs-1", examId = "exam-1")
        resumeStore.seed(slot)
        exams.papersResult = Result.success(listOf(paperFixture("mine").copy(mine = true), paperFixture("pub")))

        val state = newViewModel().state.value

        assertEquals("local", state.providers?.voiceMode)
        assertEquals(false, state.providersLoading)
        assertNull(state.providersError)
        assertEquals(slot, state.resumeSlot)
        val papers = state.papers
        assertTrue(papers is ContentState.Success)
        assertEquals(listOf("mine", "pub"), (papers as ContentState.Success).value.map { it.id })
    }

    @Test
    fun `the voice route failing is reported honestly and does not block picking a paper`() = runPickerTest {
        voice.providersResult = Result.failure(AppError(AppErrorKind.NETWORK))
        exams.papersResult = Result.success(listOf(paperFixture("p1")))

        val state = newViewModel().state.value

        assertNull(state.providers)
        assertEquals(false, state.providersLoading)
        assertEquals(AppError(AppErrorKind.NETWORK).userMessage, state.providersError)
        assertTrue(state.papers is ContentState.Success)
    }

    @Test
    fun `an unreadable resume slot is treated as no unfinished session`() = runPickerTest {
        val broken = object : com.ailearningos.app.data.local.VoiceResumeStore {
            override suspend fun load(): VoiceResumeSlot? = throw IllegalStateException("storage broken")
            override suspend fun save(slot: VoiceResumeSlot): Unit = Unit
            override suspend fun clear(): Unit = Unit
        }
        val vm = VoicePickerViewModel(voice, exams, broken).also(created::add)

        assertNull(vm.state.value.resumeSlot)
        assertEquals(false, vm.state.value.providersLoading)
        assertNull(vm.state.value.providersError)
    }

    @Test
    fun `papers failing is shown as a message not as an empty list`() = runPickerTest {
        exams.papersResult = Result.failure(AppError(AppErrorKind.SERVER))

        val papers = newViewModel().state.value.papers

        assertTrue(papers is ContentState.Error)
        assertEquals(AppError(AppErrorKind.SERVER).userMessage, (papers as ContentState.Error).message)
    }

    @Test
    fun `no papers at all is the empty state`() = runPickerTest {
        exams.papersResult = Result.success(emptyList())

        val papers = newViewModel().state.value.papers

        assertTrue(papers is ContentState.Empty)
    }

    @Test
    fun `retrying the voice route replaces the error with the route`() = runPickerTest {
        voice.providersResult = Result.failure(AppError(AppErrorKind.SERVER))
        val vm = newViewModel()
        assertTrue(vm.state.value.providersError != null)

        voice.providersResult = Result.success(com.ailearningos.app.testutil.voiceProvidersFixture("cloud"))
        vm.retryProviders()

        assertEquals("cloud", vm.state.value.providers?.voiceMode)
        assertNull(vm.state.value.providersError)
    }

}
