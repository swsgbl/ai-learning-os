package com.ailearningos.app.data

import com.ailearningos.app.data.model.PaperSummary
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class PaperSummaryLabelsTest {

    private fun paper(subject: String, title: String = "某份试卷") = PaperSummary(
        id = "p", title = title, subtitle = "", source = "", university = null, year = null,
        subject = subject, difficulty = "core", durationMinutes = 10, tags = emptyList(), originUrl = null,
    )

    @Test
    fun `placeholder subjects are not shown as subjects`() {
        assertNull("导入器写的占位值", paper("imported").displaySubject)
        assertNull("课程卷的学科字段写的是「定制课程」", paper("定制课程").displaySubject)
        assertNull(paper("unknown").displaySubject)
        assertNull(paper("").displaySubject)
    }

    @Test
    fun `a real subject is shown as is`() {
        assertEquals("math", paper("math").displaySubject)
        assertEquals("软件工程", paper("软件工程").displaySubject)
    }

    @Test
    fun `the course title prefix is stripped for display but the raw title is kept`() {
        val course = paper("定制课程", title = "定制课程 · 勾股定理入门")

        assertEquals("勾股定理入门", course.displayName)
        assertEquals("定制课程 · 勾股定理入门", course.title)
    }
}
