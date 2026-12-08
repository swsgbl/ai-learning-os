package com.ailearningos.app.ui.workbench

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.Button
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.data.remote.DailyPlanDto
import com.ailearningos.app.data.remote.PlanTaskDto
import com.ailearningos.app.ui.components.ListRow
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.SectionHeader
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.progress.ProgressUiState
import com.ailearningos.app.ui.progress.ProgressViewModel
import com.ailearningos.app.ui.study.StudyViewModel
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 工作台：先是一张**功能菜单**（考场 / 语音陪练 / 学习冲刺 / 教材工作台），再是今天学什么。
 *
 * 这些入口以前被排在任务清单后面——一有任务就被挤到屏幕外，等于藏起来了（真机实测反馈）。
 * 菜单始终在第一屏；任务清单默认只露前几条，想全看再展开。
 */
@Composable
fun WorkbenchScreen(
    progressViewModel: ProgressViewModel,
    studyViewModel: StudyViewModel,
    onOpenExamCenter: () -> Unit,
    onResumeExam: (String) -> Unit,
    onOpenVoicePicker: () -> Unit,
    onOpenLearningSprint: () -> Unit,
    onOpenTextbook: () -> Unit,
    onOpenLearn: () -> Unit,
) {
    val plan by progressViewModel.state.collectAsStateWithLifecycle()
    val study by studyViewModel.state.collectAsStateWithLifecycle()

    LaunchedEffect(Unit) {
        progressViewModel.load()
        studyViewModel.refresh()
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item(key = "title") {
            Column(Modifier.padding(horizontal = 6.dp)) {
                Text("工作台", style = MaterialTheme.typography.headlineMedium)
                Text(
                    "考试、语音陪练与学习工具都在下面的菜单里",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.muted,
                )
            }
        }
        study.resumeExamId?.let { resumeExamId ->
            item(key = "resume") {
                PaperCard {
                    Text("有一场考试还没收卷", style = MaterialTheme.typography.titleSmall)
                    Text(
                        "进入后按服务端状态恢复作答；如果已经结束，会直接进入审阅或重新开考。",
                        style = MaterialTheme.typography.bodyMedium,
                        color = AiosColors.muted,
                    )
                    Button(onClick = { onResumeExam(resumeExamId) }) { Text("继续考试") }
                }
            }
        }
        item(key = "menu-header") { SectionHeader(title = "菜单") }
        item(key = "menu") {
            PaperCard(contentPadding = PaddingValues(vertical = 6.dp)) {
                ListRow(
                    icon = AiosIcons.BookOpen,
                    title = "考场",
                    subtitle = "选择试卷开考 · 考试记录与审阅报告",
                    onClick = onOpenExamCenter,
                )
                HorizontalDivider(color = AiosColors.border, modifier = Modifier.padding(horizontal = 10.dp))
                ListRow(
                    icon = AiosIcons.Mic,
                    title = "语音陪练",
                    subtitle = "选一份试卷，按题听读、口述作答",
                    onClick = onOpenVoicePicker,
                    tint = AiosColors.warn,
                    tintBackground = AiosColors.warnSoft,
                )
                HorizontalDivider(color = AiosColors.border, modifier = Modifier.padding(horizontal = 10.dp))
                ListRow(
                    icon = AiosIcons.Bolt,
                    title = "学习冲刺",
                    subtitle = "48 小时可验证闭环：前测 → 学习练习 → 后测 → 报告",
                    onClick = onOpenLearningSprint,
                    tint = AiosColors.bad,
                    tintBackground = AiosColors.badSoft,
                )
                HorizontalDivider(color = AiosColors.border, modifier = Modifier.padding(horizontal = 10.dp))
                ListRow(
                    icon = AiosIcons.School,
                    title = "教材工作台",
                    subtitle = "搜教材目录 → 导入我的教材 → 解析 → 一键开学习冲刺",
                    onClick = onOpenTextbook,
                    tint = AiosColors.accent,
                    tintBackground = AiosColors.accentSoft,
                )
            }
        }
        item(key = "plan-header") { SectionHeader(title = "今天学什么") }
        item(key = "plan") { DailyPlanCard(plan, onOpenLearn = onOpenLearn) }
    }
}

/** 任务清单默认只露这么多条：菜单要留在第一屏 */
internal const val PLAN_PREVIEW_LIMIT = 3

internal data class PlanPreview(
    /** 按类别分好的任务（新学 / 复习 / 错题重测），只含要显示的那些 */
    val groups: List<Pair<String, List<PlanTaskDto>>>,
    /** 折起来没显示的任务数 */
    val hiddenCount: Int,
)

internal fun planPreview(plan: DailyPlanDto?, expanded: Boolean): PlanPreview {
    val kinds = listOf(
        "new_learning" to "新学",
        "review" to "复习",
        "mistake_retry" to "错题重测",
    )
    val all = plan?.tasks.orEmpty()
    val groups = kinds.mapNotNull { (kind, label) ->
        val tasks = all.filter { it.kind == kind }
        if (tasks.isEmpty()) null else label to tasks
    }
    if (expanded) return PlanPreview(groups, hiddenCount = 0)
    var budget = PLAN_PREVIEW_LIMIT
    val trimmed = mutableListOf<Pair<String, List<PlanTaskDto>>>()
    for ((label, tasks) in groups) {
        if (budget <= 0) break
        trimmed += label to tasks.take(budget)
        budget -= tasks.size.coerceAtMost(budget)
    }
    val shown = trimmed.sumOf { it.second.size }
    return PlanPreview(trimmed, hiddenCount = all.size - shown)
}

@Composable
private fun DailyPlanCard(state: ProgressUiState, onOpenLearn: () -> Unit) {
    val plan = state.plan
    var expanded by rememberSaveable { mutableStateOf(false) }
    PaperCard {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
            Stat("今日任务", plan?.task_count?.toString() ?: "—", Modifier.weight(1f))
            Stat("薄弱概念", state.weakConceptCount.toString(), Modifier.weight(1f))
            Stat("可练试卷", state.paperCount.toString(), Modifier.weight(1f))
        }
        state.error?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = AiosColors.bad) }
        val preview = planPreview(plan, expanded)
        // 每类的标题写该类的总数，折叠时也能知道这一类一共几条
        val totals = plan?.tasks.orEmpty().groupBy { it.kind }
        preview.groups.forEach { (label, tasks) ->
            val kind = tasks.first().kind
            Text("$label（${totals[kind]?.size ?: tasks.size}）", style = MaterialTheme.typography.titleSmall)
            tasks.forEach { task ->
                Column(Modifier.padding(start = 4.dp, bottom = 4.dp)) {
                    Text(task.title, style = MaterialTheme.typography.bodyMedium)
                    task.reason?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted) }
                }
            }
        }
        if (preview.hiddenCount > 0) {
            TextButton(onClick = { expanded = true }) { Text("展开全部（还有 ${preview.hiddenCount} 项）") }
        } else if (expanded && plan?.tasks.orEmpty().size > PLAN_PREVIEW_LIMIT) {
            TextButton(onClick = { expanded = false }) { Text("收起") }
        }
        if (preview.groups.isEmpty() && !state.loading) {
            Text(
                if (plan == null) {
                    "今天的任务还没排出来。去学一门课、做几道题，任务会跟着你的作答记录自动出现。"
                } else {
                    "今天没有待办任务。想推进的话，去学一门课或做几道练习。"
                },
                style = MaterialTheme.typography.bodyMedium,
                color = AiosColors.muted,
            )
            Button(onClick = onOpenLearn) { Text("去学习") }
        }
    }
}

@Composable
private fun Stat(label: String, value: String, modifier: Modifier = Modifier) {
    Column(modifier) {
        Text(value, style = MaterialTheme.typography.headlineSmall, color = AiosColors.accentStrong)
        Text(label, style = MaterialTheme.typography.labelMedium, color = AiosColors.muted)
    }
}
