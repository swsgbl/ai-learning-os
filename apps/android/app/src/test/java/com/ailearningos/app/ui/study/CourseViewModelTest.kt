package com.ailearningos.app.ui.study

import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.remote.StudyViewDto
import com.ailearningos.app.testutil.FakeCourseProgressStore
import com.ailearningos.app.testutil.FakeExamGateway
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.testutil.studyViewFixture
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test

/** 课程页：一门定制课程一页看完，读到哪一章记在本机 */
class CourseViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private lateinit var exams: FakeExamGateway
    private lateinit var progress: FakeCourseProgressStore
    private val created = mutableListOf<CourseViewModel>()

    @Test
    fun `loading restores where the reader stopped and asks the server only once`() = runCourseTest {
        var calls = 0
        val counting = object : ExamGateway by exams {
            override suspend fun paperStudy(paperId: String): StudyViewDto? {
                calls++
                return exams.paperStudy(paperId)
            }
        }
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 3))
        progress.save("functions-basics", 2) // 上次读到第 3 章
        val model = CourseViewModel(counting, progress).also(created::add)

        model.load("functions-basics")

        val state = model.state.value
        assertFalse(state.loading)
        assertEquals(3, state.chapterCount)
        assertEquals(2, state.chapterIndex)
        assertNull(state.error)
        assertEquals("学会求导", state.view?.goal)

        model.load("functions-basics")

        assertEquals(1, calls)
    }

    @Test
    fun `a remembered chapter beyond the end is clamped once the course is loaded`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 3))
        progress.save("functions-basics", 6) // 课程重新生成后章数变少了
        val model = CourseViewModel(exams, progress).also(created::add)

        model.load("functions-basics")

        assertEquals(2, model.state.value.chapterIndex)
        assertTrue(model.state.value.isLastChapter)
        assertEquals(1f, model.state.value.progress)
    }

    @Test
    fun `next and previous move one chapter and remember it`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 3))
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")

        model.next()
        assertEquals(1, model.state.value.chapterIndex)
        model.next()
        model.next() // 已经是最后一章
        assertEquals(2, model.state.value.chapterIndex)
        model.previous()

        assertEquals(1, model.state.value.chapterIndex)
        assertEquals(1, progress.chapterIndex("functions-basics"))
        assertEquals("functions-basics", progress.lastCourseId())
        assertEquals(2f / 3f, model.state.value.progress, 0.0001f)
    }

    @Test
    fun `going back on the first chapter stays put`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 2))
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")

        model.previous()

        assertEquals(0, model.state.value.chapterIndex)
        assertEquals(0, progress.saves)
    }

    @Test
    fun `paging before the course is loaded does nothing`() = runCourseTest {
        exams.paperStudyResult = Result.success(null)
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")

        model.next()
        model.goTo(3)

        assertEquals(0, model.state.value.chapterIndex)
        assertEquals(0, model.state.value.chapterCount)
        assertEquals(0, progress.saves)
    }

    @Test
    fun `a course that cannot be opened says so and retry asks again`() = runCourseTest {
        var calls = 0
        val flaky = object : ExamGateway by exams {
            override suspend fun paperStudy(paperId: String): StudyViewDto? {
                calls++
                return exams.paperStudy(paperId)
            }
        }
        exams.paperStudyResult = Result.failure(AppError(AppErrorKind.NETWORK))
        val model = CourseViewModel(flaky, progress).also(created::add)
        model.load("functions-basics")

        val failed = model.state.value
        assertFalse(failed.loading)
        assertNull(failed.view)
        assertEquals("这门课暂时打不开（不是定制课程，或网络有问题）", failed.error)

        exams.paperStudyResult = Result.success(studyViewFixture())
        model.retry()

        assertEquals(2, calls)
        assertNull(model.state.value.error)
        assertEquals(3, model.state.value.chapterCount)
    }

    @Test
    fun `retry when nothing was ever loaded does nothing`() = runCourseTest {
        val model = CourseViewModel(exams, progress).also(created::add)

        model.retry()

        assertEquals(CourseUiState(), model.state.value)
        assertEquals(0, progress.saves)
    }

    @Test
    fun `without a progress store the course still opens and pages`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 2))
        val model = CourseViewModel(exams, null).also(created::add)
        model.load("functions-basics")

        model.next()

        assertEquals(1, model.state.value.chapterIndex)
    }

    @Test
    fun `without a gateway the course reports that it cannot be opened`() = runCourseTest {
        val model = CourseViewModel(null, progress).also(created::add)
        model.load("functions-basics")

        assertNull(model.state.value.view)
        assertTrue(model.state.value.error.orEmpty().isNotEmpty())
    }

    private fun runCourseTest(block: suspend TestScope.() -> Unit) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        exams = FakeExamGateway()
        progress = FakeCourseProgressStore()
        try {
            block()
        } finally {
            created.forEach { it.viewModelScope.cancel() }
        }
    }
}
