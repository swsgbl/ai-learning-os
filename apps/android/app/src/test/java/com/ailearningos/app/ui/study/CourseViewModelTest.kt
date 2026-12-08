package com.ailearningos.app.ui.study

import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.remote.CourseManageRequest
import com.ailearningos.app.data.remote.CourseManageResponse
import com.ailearningos.app.data.remote.StudyViewDto
import com.ailearningos.app.testutil.FakeCourseProgressStore
import com.ailearningos.app.testutil.FakeExamGateway
import com.ailearningos.app.testutil.MainDispatcherRule
import com.ailearningos.app.testutil.studyViewFixture
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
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

    // ---------- 管理课程：生成好的课程随时可以改 ----------

    @Test
    fun `a change opens in the editor and the returned course replaces the page`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 3))
        val renamed = studyViewFixture(chapters = 5).copy(goal = "学会数据分析")
        exams.manageResult = Result.success(CourseManageResponse("rename", "课程已改名为「学会数据分析」", renamed))
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")

        model.startEdit(CourseEdit.Rename)
        assertEquals(CourseEdit.Rename, model.state.value.edit)

        model.submit(CourseManageRequest(action = "rename", goal = "学会数据分析"))
        advanceUntilIdle()

        val state = model.state.value
        assertNull(state.edit)
        assertNull(state.saving)
        assertSame(renamed, state.view)
        assertEquals("课程已改名为「学会数据分析」", state.notice)
        assertNull(state.saveError)
        assertEquals(
            "functions-basics" to CourseManageRequest(action = "rename", goal = "学会数据分析"),
            exams.manageCalls.single(),
        )
    }

    @Test
    fun `a change the server refuses leaves the course alone and says why`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 3))
        exams.manageResult = Result.failure(
            AppError(AppErrorKind.CONFLICT, messageOverride = "这门课有一场考试还没交卷——先交卷（或等它结束）再改课程"),
        )
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")
        val before = model.state.value.view

        model.startEdit(CourseEdit.Deepen)
        model.submit(CourseManageRequest(action = "deepen"))
        advanceUntilIdle()

        val state = model.state.value
        assertSame(before, state.view)
        assertEquals(CourseEdit.Deepen, state.edit) // 停在编辑栏里，原因就地看得见
        assertNull(state.saving)
        assertNull(state.notice)
        assertEquals("这门课有一场考试还没交卷——先交卷（或等它结束）再改课程", state.saveError)

        model.cancelEdit()
        assertNull(model.state.value.edit)
        assertNull(model.state.value.saveError)
    }

    @Test
    fun `while a change is being saved nothing else is submitted or dismissed`() = runCourseTest {
        val original = studyViewFixture(chapters = 2)
        val longer = studyViewFixture(chapters = 4)
        val gate = CompletableDeferred<Unit>()
        val calls = mutableListOf<CourseManageRequest>()
        val slow = object : ExamGateway by exams {
            override suspend fun manageCourse(paperId: String, request: CourseManageRequest): CourseManageResponse {
                calls.add(request)
                gate.await()
                return CourseManageResponse(request.action, "已续写 2 章，现在共 4 章", longer)
            }
        }
        exams.paperStudyResult = Result.success(original)
        val model = CourseViewModel(slow, progress).also(created::add)
        model.load("functions-basics")
        model.next() // 读到第 2 章

        model.startEdit(CourseEdit.Extend)
        model.submit(CourseManageRequest(action = "extend", count = 2))
        runCurrent()
        assertEquals("extend", model.state.value.saving)

        model.submit(CourseManageRequest(action = "deepen")) // AI 改稿要几十秒：不能重复提交
        model.cancelEdit()
        model.startEdit(CourseEdit.Rename)
        runCurrent()
        assertEquals(1, calls.size)
        assertEquals(CourseEdit.Extend, model.state.value.edit)

        gate.complete(Unit)
        advanceUntilIdle()

        val state = model.state.value
        assertNull(state.saving)
        assertNull(state.edit)
        assertSame(longer, state.view)
        assertEquals("已续写 2 章，现在共 4 章", state.notice)
        assertEquals(1, state.chapterIndex) // 续写不打断正在读的那一章
        assertEquals(1, progress.chapterIndex("functions-basics"))
    }

    @Test
    fun `a change that shortens the course cannot leave the reader past the end`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 5))
        exams.manageResult = Result.success(CourseManageResponse("optimize", "已优化", studyViewFixture(chapters = 2)))
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")
        model.goTo(4)

        model.startEdit(CourseEdit.Optimize)
        model.submit(CourseManageRequest(action = "optimize", note = "更简单"))
        advanceUntilIdle()

        assertEquals(1, model.state.value.chapterIndex)
        assertTrue(model.state.value.isLastChapter)
    }

    @Test
    fun `a new change replaces the previous receipt and clears an old failure`() = runCourseTest {
        exams.paperStudyResult = Result.success(studyViewFixture(chapters = 3))
        exams.manageResult = Result.failure(AppError(AppErrorKind.SERVER, messageOverride = "课程没有改动：未配置 LLM"))
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")
        model.startEdit(CourseEdit.Optimize)
        model.submit(CourseManageRequest(action = "optimize", note = "更简单"))
        advanceUntilIdle()
        assertEquals("课程没有改动：未配置 LLM", model.state.value.saveError)

        exams.manageResult =
            Result.success(CourseManageResponse("optimize", "已按你的要求优化全部 3 章", studyViewFixture(chapters = 3)))
        model.submit(CourseManageRequest(action = "optimize", note = "更简单"))
        runCurrent()
        assertNull(model.state.value.saveError)
        assertEquals("已按你的要求优化全部 3 章", model.state.value.notice)

        model.clearNotice()
        assertNull(model.state.value.notice)
    }

    @Test
    fun `nothing can be changed before the course has opened`() = runCourseTest {
        exams.paperStudyResult = Result.success(null)
        val model = CourseViewModel(exams, progress).also(created::add)
        model.load("functions-basics")

        model.startEdit(CourseEdit.Rename)
        model.submit(CourseManageRequest(action = "rename", goal = "新名字"))

        assertNull(model.state.value.edit)
        assertNull(model.state.value.saving)
        assertTrue(exams.manageCalls.isEmpty())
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
