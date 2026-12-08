package com.ailearningos.app.ui.home

import com.ailearningos.app.testutil.examHistoryItemFixture
import org.junit.Assert.assertEquals
import org.junit.Test

/** 「全部试卷」每一卷下面那一行最近成绩 */
class HistoryLineTest {

    @Test
    fun `a graded exam shows score, correct count and date`() {
        val line = historyLine(
            examHistoryItemFixture("e1", "p1", score = 85, startedAt = "2026-12-05T08:00:00Z").copy(
                correct_count = 17,
                question_count = 20,
            ),
        )

        assertEquals("85 分 · 17/20 对 · 2026-12-05", line)
    }

    @Test
    fun `an unsubmitted exam says so instead of showing a zero`() {
        val line = historyLine(examHistoryItemFixture("e1", "p1", score = null, startedAt = "2026-12-06T08:00:00Z"))

        assertEquals("未交卷 · 2026-12-06", line)
    }
}
