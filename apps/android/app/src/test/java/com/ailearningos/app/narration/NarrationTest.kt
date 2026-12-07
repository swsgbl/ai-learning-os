package com.ailearningos.app.narration

import com.ailearningos.app.data.remote.LectureSectionDto
import com.ailearningos.app.testutil.lectureFixture
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class NarrationTest {

    // ---------- splitForSpeech：把文字切成「每段一次合成」的小段 ----------

    @Test
    fun `short lines are kept as they are`() {
        assertEquals(
            listOf("导数衡量变化。", "它是切线斜率。"),
            Narration.splitForSpeech("导数衡量变化。\n它是切线斜率。\n"),
        )
    }

    @Test
    fun `blank lines are dropped`() {
        assertEquals(listOf("只有这一句。"), Narration.splitForSpeech("\n  \n只有这一句。\r\n \n"))
        assertEquals(emptyList<String>(), Narration.splitForSpeech("  \n "))
    }

    @Test
    fun `long text is cut at sentence ends and every piece fits the limit`() {
        val sentences = (1..40).map { "这是第${it}句，用来把一段话撑长。" }
        val pieces = Narration.splitForSpeech(sentences.joinToString(""))

        assertTrue("应该被切成多段，实际 ${pieces.size} 段", pieces.size > 1)
        pieces.forEach { assertTrue("超过上限：${it.length}", it.length <= NARRATION_MAX_PARAGRAPH) }
        assertEquals("切完拼回去应与原文一致", sentences.joinToString(""), pieces.joinToString(""))
        // 切在句末标点上：最后一段之外的每段都以标点收尾
        pieces.dropLast(1).forEach { assertTrue("没有切在句末：…${it.takeLast(6)}", it.last() in "。！？!?；;") }
    }

    @Test
    fun `a sentence with no end mark longer than the limit is still cut to size`() {
        val text = "啊".repeat(NARRATION_MAX_PARAGRAPH + 40) + "。"
        val pieces = Narration.splitForSpeech(text)

        assertTrue(pieces.all { it.length <= NARRATION_MAX_PARAGRAPH })
        assertEquals(text, pieces.joinToString(""))
    }

    @Test
    fun `a very long run without any punctuation is hard-cut`() {
        val text = "字".repeat(NARRATION_MAX_PARAGRAPH * 2 + 20)
        val pieces = Narration.splitForSpeech(text)

        assertEquals(listOf(160, 160, 20), pieces.map { it.length })
        assertEquals(text, pieces.joinToString(""))
    }

    @Test
    fun `a short line is never split even where sentence marks are`() {
        assertEquals(listOf("Hello world. Next one!"), Narration.splitForSpeech("Hello world. Next one!"))
    }

    @Test
    fun `question and exclamation marks count as cut points`() {
        val questions = (1..24).map { "Are you ready $it?" }

        val pieces = Narration.splitForSpeech(questions.joinToString(" "))

        assertTrue("应该被切成多段，实际 ${pieces.size} 段", pieces.size > 1)
        assertTrue(pieces.all { it.length <= NARRATION_MAX_PARAGRAPH })
        pieces.dropLast(1).forEach { assertTrue("没有切在问号上：…${it.takeLast(8)}", it.endsWith("?")) }
        assertEquals(questions.joinToString(""), pieces.joinToString(""))
    }

    // ---------- 条目组装 ----------

    @Test
    fun `of drops blank paragraphs`() {
        val items = Narration.of("课名", "标题", "一。", " ", "", "二。")

        assertEquals(1, items.size)
        assertEquals("标题", items.single().heading)
        assertEquals(listOf("一。", "二。"), items.single().paragraphs)
    }

    @Test
    fun `fromText yields one item whose paragraphs all fit the limit`() {
        val text = (1..60).joinToString("") { "第${it}句话。" }
        val items = Narration.fromText("课名", "标题", text)

        assertEquals(1, items.size)
        assertTrue(items.single().paragraphs.size > 1)
        assertTrue(items.single().paragraphs.all { it.length <= NARRATION_MAX_PARAGRAPH })
        assertEquals(text, items.single().paragraphs.joinToString(""))
    }

    @Test
    fun `fromLecture orders intro chapters and outro and folds the takeaway into its chapter`() {
        val items = Narration.fromLecture(lectureFixture())

        assertEquals(listOf("intro", "chapter-1", "chapter-2", "outro"), items.map { it.id })
        assertEquals("开场", items[0].heading)
        assertEquals(listOf("导数是什么。", "它衡量变化。", "本章小结：导数是变化率"), items[1].paragraphs)
        // 没有小结就不凭空加一段
        assertEquals(listOf("练习。"), items[2].paragraphs)
        assertEquals("第二章", items[2].heading)
        assertEquals("收尾", items[3].heading)
    }

    @Test
    fun `the source note tells the listener when a lecture was not explained by AI`() {
        assertNull(Narration.lectureSourceNote("llm"))
        assertNull(Narration.lectureSourceNote(""))

        val template = Narration.lectureSourceNote("template")
        val mixed = Narration.lectureSourceNote("mixed")
        assertTrue(template.orEmpty().contains("没有经过 AI 讲解"))
        assertTrue(template.orEmpty().contains("我的 → AI 密钥"))
        assertTrue(mixed.orEmpty().contains("其余章节是章节要点"))
    }

    @Test
    fun `fromLecture leaves out an intro or outro that says nothing`() {
        val items = Narration.fromLecture(lectureFixture().copy(intro = listOf(" ", ""), outro = emptyList()))

        assertEquals(listOf("chapter-1", "chapter-2"), items.map { it.id })
    }

    @Test
    fun `fromLecture splits a long takeaway and a long chapter paragraph`() {
        val long = "讲".repeat(NARRATION_MAX_PARAGRAPH + 30) + "。"
        val lecture = lectureFixture(
            intro = emptyList(),
            outro = emptyList(),
            sections = listOf(LectureSectionDto(chapter_no = 1, heading = "第一章", paragraphs = listOf(long), takeaway = long)),
        )
        val paragraphs = Narration.fromLecture(lecture).single().paragraphs

        assertTrue(paragraphs.all { it.length <= NARRATION_MAX_PARAGRAPH })
        assertEquals(long + "本章小结：" + long, paragraphs.joinToString(""))
    }
}
