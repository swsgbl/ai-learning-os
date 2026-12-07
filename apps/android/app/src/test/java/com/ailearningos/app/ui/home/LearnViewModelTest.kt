package com.ailearningos.app.ui.home

import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.data.local.VoiceResumeSlot
import com.ailearningos.app.testutil.FakeCourseProgressStore
import com.ailearningos.app.testutil.FakeExamGateway
import com.ailearningos.app.testutil.FakeVoiceResumeStore
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.testutil.examHistoryItemFixture
import com.ailearningos.app.testutil.ownCourseFixture
import com.ailearningos.app.testutil.paperFixture
import com.ailearningos.app.ui.common.ContentState
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

/** 首页「学习」的数据：我的课程在前，上次在学的那门排第一 */
class LearnViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var exams: FakeExamGateway
    private lateinit var voiceResumeStore: FakeVoiceResumeStore
    private lateinit var progress: FakeCourseProgressStore
    private val created = mutableListOf<LearnViewModel>()

    private val c1 = ownCourseFixture("c1", "课程一")
    private val c2 = ownCourseFixture("c2", "课程二")
    private val c3 = ownCourseFixture("c3", "课程三")

    private fun newViewModel(exam: ExamGateway = exams): LearnViewModel =
        LearnViewModel(exam, voiceResumeStore, progress).also(created::add)

    private fun runLearnTest(block: suspend TestScope.() -> Unit) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        exams = FakeExamGateway()
        voiceResumeStore = FakeVoiceResumeStore()
        progress = FakeCourseProgressStore()
        try {
            block()
        } finally {
            created.forEach { it.viewModelScope.cancel() }
        }
    }

    @Test
    fun `my courses and public papers are separated`() = runLearnTest {
        exams.papersResult = Result.success(listOf(paperFixture("pub1"), c1, paperFixture("pub2")))

        val state = newViewModel().state.value

        assertEquals(listOf("c1"), state.courses.map { it.id })
        assertEquals(listOf("pub1", "pub2"), state.publicPapers.map { it.id })
        assertTrue(state.papers is ContentState.Success)
    }

    @Test
    fun `owned papers that are not courses are left to the exam room`() = runLearnTest {
        // 自有卷不全是课程：直接导入的练习卷不该出现在「我的课程」里、点开又打不开
        val imported = paperFixture("imported-1", "我导入的练习卷").copy(mine = true, isCourse = false)
        exams.papersResult = Result.success(listOf(imported, c1, paperFixture("pub1")))

        val state = newViewModel().state.value

        assertEquals(listOf("c1"), state.courses.map { it.id })
        assertEquals(listOf("pub1"), state.publicPapers.map { it.id })
    }

    @Test
    fun `an older server without the course flag falls back to the course title prefix`() = runLearnTest {
        val legacyCourse = paperFixture("c9", "定制课程 · SQL 数据分析").copy(mine = true, isCourse = null)
        val legacyPaper = paperFixture("p9", "算法复杂度入门").copy(mine = true, isCourse = null)
        exams.papersResult = Result.success(listOf(legacyPaper, legacyCourse))

        assertEquals(listOf("c9"), newViewModel().state.value.courses.map { it.id })
    }

    @Test
    fun `the course opened last is moved to the front`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1, c2, c3))
        progress.save("c2", 1)

        val state = newViewModel().state.value

        assertEquals("c2", state.lastCourseId)
        assertEquals("读到第几章也一并带出，首页据此区分「开始」和「继续」", 1, state.lastCourseChapter)
        assertEquals(listOf("c2", "c1", "c3"), state.orderedCourses.map { it.id })
    }

    @Test
    fun `a course still on its first chapter is not called continuing`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1, c2))
        progress.save("c2", 3)
        val model = newViewModel()
        assertEquals(3, model.state.value.lastCourseChapter)

        model.markOpened("c1")

        assertEquals("c1", model.state.value.lastCourseId)
        assertEquals("c1 还停在第 1 章", 0, model.state.value.lastCourseChapter)
    }

    @Test
    fun `a remembered course that no longer exists is ignored`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1, c2))
        progress.save("deleted-course", 0)

        val state = newViewModel().state.value

        assertEquals(listOf("c1", "c2"), state.orderedCourses.map { it.id })
        assertEquals(0, state.lastCourseChapter)
    }

    @Test
    fun `the newest score of a course comes from its latest scored exam`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1, c2))
        exams.examHistoryResult = Result.success(
            listOf(
                examHistoryItemFixture("e1", "c1", score = 80, startedAt = "2026-12-05T08:00:00Z"),
                examHistoryItemFixture("e2", "c1", score = 90, startedAt = "2026-12-07T08:00:00Z"),
                examHistoryItemFixture("e3", "c1", score = null, startedAt = "2026-12-06T08:00:00Z"),
            ),
        )

        val state = newViewModel().state.value

        assertEquals(listOf("e2", "e3", "e1"), state.examHistory.getValue("c1").map { it.exam_id })
        assertEquals(90, state.latestScore("c1"))
        assertNull("没有考过就没有成绩", state.latestScore("c2"))
    }

    @Test
    fun `exam history failing is not an error on the page`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1))
        exams.examHistoryResult = Result.failure(AppError(AppErrorKind.NETWORK))

        val state = newViewModel().state.value

        assertTrue(state.papers is ContentState.Success)
        assertEquals(emptyMap<String, List<com.ailearningos.app.data.remote.ExamHistoryItemDto>>(), state.examHistory)
        assertNull(state.latestScore("c1"))
    }

    @Test
    fun `an unfinished voice session is shown on the page`() = runLearnTest {
        val slot = VoiceResumeSlot(sessionId = "s-1", examId = "exam-1")
        voiceResumeStore.seed(slot)
        exams.papersResult = Result.success(emptyList())

        val state = newViewModel().state.value

        assertEquals(slot, state.voiceResume)
        assertTrue(state.papers is ContentState.Empty)
    }

    @Test
    fun `papers failing is shown as a message not as an empty list`() = runLearnTest {
        exams.papersResult = Result.failure(AppError(AppErrorKind.NETWORK))

        val state = newViewModel().state.value

        val papers = state.papers
        assertTrue(papers is ContentState.Error)
        assertEquals(AppError(AppErrorKind.NETWORK).userMessage, (papers as ContentState.Error).message)
        assertTrue(state.courses.isEmpty())
    }

    @Test
    fun `refreshing keeps the list on screen instead of flashing to a spinner`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1))
        val gate = CompletableDeferred<Unit>()
        var calls = 0
        val slow = object : ExamGateway by exams {
            override suspend fun papers(): List<PaperSummary> {
                if (++calls == 2) gate.await()
                return exams.papers()
            }
        }
        val model = newViewModel(slow)
        assertTrue(model.state.value.papers is ContentState.Success)

        exams.papersResult = Result.success(listOf(c1, c2))
        model.refresh()

        assertTrue("刷新途中课程不该消失", model.state.value.papers is ContentState.Success)
        assertEquals(listOf("c1"), model.state.value.courses.map { it.id })

        gate.complete(Unit)

        assertEquals(listOf("c1", "c2"), model.state.value.courses.map { it.id })
    }

    @Test
    fun `opening a course remembers it together with the chapter being read`() = runLearnTest {
        exams.papersResult = Result.success(listOf(c1, c2))
        progress.save("c1", 2)
        val model = newViewModel()
        assertEquals("c1", model.state.value.orderedCourses.first().id)

        model.markOpened("c2")

        assertEquals("c2", progress.lastCourseId())
        assertEquals(0, progress.chapterIndex("c2"))
        assertEquals("c2", model.state.value.lastCourseId)
        assertEquals(listOf("c2", "c1"), model.state.value.orderedCourses.map { it.id })
    }
}
