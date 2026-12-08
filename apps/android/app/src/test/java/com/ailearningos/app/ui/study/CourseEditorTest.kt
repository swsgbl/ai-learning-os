package com.ailearningos.app.ui.study

import com.ailearningos.app.data.remote.CourseManageRequest
import com.ailearningos.app.data.remote.StudyChapterDto
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** 「管理课程」编辑栏的规则：打开时输入框里放什么、什么时候能提交、提交什么 */
class CourseEditorTest {

    private val chapter = StudyChapterDto(
        chapter_no = 2,
        title = "WHERE 条件过滤",
        difficulty = 2,
        objectives = "会用条件筛出需要的行",
        assessment_stem = "请解释 WHERE 条件过滤",
    )

    @Test
    fun `the optimize note starts empty and the course name is not a request`() {
        // 真机上曾把课程名预填进「想怎么改」，一进编辑栏就能把课程名当要求提交出去
        val opened = initialEditorInput(CourseEdit.Optimize, "学 SQL", chapter)

        assertEquals(EditorInput(), opened)
        assertNull(editorRequest(CourseEdit.Optimize, opened, "学 SQL", chapter))
        assertEquals(
            CourseManageRequest(action = "optimize", note = "多举生活里的例子"),
            editorRequest(CourseEdit.Optimize, opened.copy(text = " 多举生活里的例子 "), "学 SQL", chapter),
        )
    }

    @Test
    fun `rename starts from the current name and only submits a real change`() {
        val opened = initialEditorInput(CourseEdit.Rename, "学 SQL", null)

        assertEquals("学 SQL", opened.text)
        assertNull(editorRequest(CourseEdit.Rename, opened, "学 SQL", null))
        assertNull(editorRequest(CourseEdit.Rename, opened.copy(text = "   "), "学 SQL", null))
        assertNull(editorRequest(CourseEdit.Rename, opened.copy(text = " 学 SQL "), "学 SQL", null)) // 只多了空格不算改
        assertEquals(
            CourseManageRequest(action = "rename", goal = "学会数据分析"),
            editorRequest(CourseEdit.Rename, opened.copy(text = " 学会数据分析 "), "学 SQL", null),
        )
    }

    @Test
    fun `editing a chapter starts from its content and submits only the fields that changed`() {
        val edit = CourseEdit.Chapter(2)
        val opened = initialEditorInput(edit, "学 SQL", chapter)

        assertEquals("WHERE 条件过滤", opened.text)
        assertEquals("会用条件筛出需要的行", opened.objectives)
        assertEquals("请解释 WHERE 条件过滤", opened.stem)
        assertNull(editorRequest(edit, opened, "学 SQL", chapter))
        assertEquals(
            CourseManageRequest(action = "edit", chapter_no = 2, assessment_stem = "写一个 WHERE 的例子"),
            editorRequest(edit, opened.copy(stem = "写一个 WHERE 的例子"), "学 SQL", chapter),
        )
        assertEquals(
            CourseManageRequest(action = "edit", chapter_no = 2, title = "条件过滤", objectives = "会比较"),
            editorRequest(edit, opened.copy(text = "条件过滤", objectives = "会比较"), "学 SQL", chapter),
        )
    }

    @Test
    fun `clearing a field is not a change`() {
        val edit = CourseEdit.Chapter(2)
        val opened = initialEditorInput(edit, "学 SQL", chapter)

        assertNull(editorRequest(edit, opened.copy(objectives = "", stem = "  "), "学 SQL", chapter))
    }

    @Test
    fun `deepen and extend need no input`() {
        assertEquals("", initialEditorInput(CourseEdit.Deepen, "学 SQL", chapter).text)
        assertEquals(CourseManageRequest(action = "deepen"), editorRequest(CourseEdit.Deepen, EditorInput(), "学 SQL", chapter))
        assertEquals(
            CourseManageRequest(action = "extend", count = 2),
            editorRequest(CourseEdit.Extend, initialEditorInput(CourseEdit.Extend, "学 SQL", chapter), "学 SQL", chapter),
        )
        assertEquals(
            CourseManageRequest(action = "extend", count = 4),
            editorRequest(CourseEdit.Extend, EditorInput(count = 4), "学 SQL", chapter),
        )
    }
}
