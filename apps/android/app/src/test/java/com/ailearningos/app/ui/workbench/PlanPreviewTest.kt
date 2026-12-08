package com.ailearningos.app.ui.workbench

import com.ailearningos.app.data.remote.DailyPlanDto
import com.ailearningos.app.data.remote.PlanTaskDto
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** 工作台的任务清单：默认只露前几条，菜单才不会被挤到屏幕外（真机上「入口被藏起来了」的根因） */
class PlanPreviewTest {

    private fun task(kind: String, title: String) = PlanTaskDto(kind = kind, title = title)

    private fun plan(vararg tasks: PlanTaskDto) = DailyPlanDto(
        generated_at = "2026-12-08T00:00:00Z",
        plan_date = "2026-12-08",
        task_count = tasks.size,
        review_count = 0,
        mistake_retry_count = 0,
        new_learning_count = tasks.size,
        tasks = tasks.toList(),
    )

    @Test
    fun `a long task list is cut to the preview limit and says how many are hidden`() {
        val tasks = (1..10).map { task("new_learning", "新学 $it") }

        val preview = planPreview(plan(*tasks.toTypedArray()), expanded = false)

        assertEquals(PLAN_PREVIEW_LIMIT, preview.groups.sumOf { it.second.size })
        assertEquals(10 - PLAN_PREVIEW_LIMIT, preview.hiddenCount)
    }

    @Test
    fun `a short list is shown in full with nothing hidden`() {
        val tasks = listOf(task("new_learning", "新学"), task("review", "复习"))

        val preview = planPreview(plan(*tasks.toTypedArray()), expanded = false)

        assertEquals(2, preview.groups.sumOf { it.second.size })
        assertEquals(0, preview.hiddenCount)
    }

    @Test
    fun `the budget is shared across kinds so the second kind is not shown whole`() {
        val tasks = listOf(
            task("new_learning", "新学 1"),
            task("new_learning", "新学 2"),
            task("review", "复习 1"),
            task("review", "复习 2"),
        )

        val preview = planPreview(plan(*tasks.toTypedArray()), expanded = false)

        assertEquals(listOf("新学 1", "新学 2"), preview.groups[0].second.map { it.title })
        assertEquals(listOf("复习 1"), preview.groups[1].second.map { it.title })
        assertEquals(1, preview.hiddenCount)
    }

    @Test
    fun `expanding shows every task of every kind`() {
        val tasks = (1..7).map { task("mistake_retry", "错题 $it") }

        val preview = planPreview(plan(*tasks.toTypedArray()), expanded = true)

        assertEquals(7, preview.groups.single().second.size)
        assertEquals(0, preview.hiddenCount)
    }

    @Test
    fun `no plan means no groups`() {
        val preview = planPreview(null, expanded = false)

        assertTrue(preview.groups.isEmpty())
        assertEquals(0, preview.hiddenCount)
    }
}
