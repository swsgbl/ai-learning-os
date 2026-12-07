package com.ailearningos.app.ui.narration

import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.narration.NarratorState
import com.ailearningos.app.narration.NarratorStatus
import com.ailearningos.app.narration.Narration
import com.ailearningos.app.testutil.FakeAudioFocus
import com.ailearningos.app.testutil.FakeExamGateway
import com.ailearningos.app.testutil.FakeNarratorServiceBridge
import com.ailearningos.app.testutil.FakeVoiceGateway
import com.ailearningos.app.testutil.GatedPlaybackEngine
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.testutil.lectureFixture
import kotlinx.coroutines.CompletableDeferred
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

/** 让 AI 讲师讲一门课：取讲稿 → 交给全局朗读器 */
class LectureViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var exams: FakeExamGateway
    private lateinit var narrator: Narrator
    private lateinit var scope: CoroutineScope

    @Before
    fun setUp() {
        exams = FakeExamGateway()
        scope = CoroutineScope(mainDispatcherRule.testDispatcher)
        narrator = Narrator(FakeVoiceGateway(), GatedPlaybackEngine(), FakeAudioFocus(), FakeNarratorServiceBridge(), scope)
    }

    @After
    fun tearDown() {
        scope.cancel()
    }

    private fun runLectureTest(block: suspend TestScope.() -> Unit) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        block()
    }

    @Test
    fun `loads the lecture and hands it to the narrator`() = runLectureTest {
        val lecture = lectureFixture(title = "定制课程 · 函数与导数基础").copy(source = "template")
        exams.paperLectureResult = Result.success(lecture)
        val model = LectureViewModel(exams, narrator)

        model.start("functions-basics")

        assertEquals(LectureUiState(), model.state.value) // 不再加载、没有报错
        assertEquals(listOf("functions-basics"), exams.paperLectureCalls)
        val state = narrator.state.value
        // 试卷标题带「定制课程 · 」前缀：给朗读器的是去掉前缀的名字
        assertEquals("函数与导数基础", state.title)
        assertEquals("这份讲稿由章节要点组织而成，没有经过 AI 讲解。在「我的 → AI 密钥」里配置后，可以生成完整的讲解。", state.note)
        assertEquals(Narration.fromLecture(lecture), state.items)
        assertEquals(NarratorStatus.Playing, state.status) // 拿到讲稿就开讲
    }

    @Test
    fun `a paper without a lecture says so and leaves the narrator alone`() = runLectureTest {
        exams.paperLectureResult = Result.success(null)
        val model = LectureViewModel(exams, narrator)

        model.start("essay-verify")

        assertTrue(model.state.value.unavailable)
        assertFalse(model.state.value.loading)
        assertEquals(NarratorState(), narrator.state.value)
    }

    @Test
    fun `a network failure shows the message and leaves the narrator alone`() = runLectureTest {
        exams.paperLectureResult = Result.failure(AppError(AppErrorKind.NETWORK))
        val model = LectureViewModel(exams, narrator)

        model.start("functions-basics")

        assertEquals(AppError(AppErrorKind.NETWORK).userMessage, model.state.value.error)
        assertFalse(model.state.value.unavailable)
        assertEquals(NarratorState(), narrator.state.value)
    }

    @Test
    fun `an unexpected failure is still reported in plain words`() = runLectureTest {
        exams.paperLectureResult = Result.failure(IllegalStateException("boom"))
        val model = LectureViewModel(exams, narrator)

        model.start("functions-basics")

        assertEquals(AppError(AppErrorKind.UNEXPECTED).userMessage, model.state.value.error)
    }

    @Test
    fun `tapping again while the lecture is loading does not start a second request`() = runLectureTest {
        exams.paperLectureResult = Result.success(lectureFixture())
        val gate = CompletableDeferred<Unit>()
        var calls = 0
        val counting = object : ExamGateway by exams {
            override suspend fun paperLecture(paperId: String): com.ailearningos.app.data.remote.LectureDto? {
                calls++
                gate.await()
                return exams.paperLecture(paperId)
            }
        }
        val model = LectureViewModel(counting, narrator)
        model.start("functions-basics")

        assertTrue(model.state.value.loading)
        model.start("functions-basics")
        model.start("functions-basics")

        assertEquals(1, calls)
        gate.complete(Unit)
        assertEquals(LectureUiState(), model.state.value)
    }

    @Test
    fun `the previous notice is cleared before the next attempt`() = runLectureTest {
        exams.paperLectureResult = Result.failure(AppError(AppErrorKind.NETWORK))
        val model = LectureViewModel(exams, narrator)
        model.start("functions-basics")
        assertTrue(model.state.value.error != null)

        model.clearNotice()

        assertEquals(LectureUiState(), model.state.value)
    }
}
