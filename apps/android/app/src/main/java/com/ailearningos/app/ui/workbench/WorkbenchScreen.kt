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
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.ui.components.ListRow
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.SectionHeader
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.progress.ProgressUiState
import com.ailearningos.app.ui.progress.ProgressViewModel
import com.ailearningos.app.ui.study.StudyViewModel
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 工作台：把「不是学习本身、但为学习服务」的东西收在一起——
 * 今天学什么（服务端规划的任务）、考场与考试记录（考试只是结果的验证）、学习冲刺、教材工作台。
 * 以前这里只有今日任务，没有计划时就是一页空白。
 */
@Composable
fun WorkbenchScreen(
    progressViewModel: ProgressViewModel,
    studyViewModel: StudyViewModel,
    onOpenExamCenter: () -> Unit,
    onResumeExam: (String) -> Unit,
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
                    "今天的任务、考试与学习工具",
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
        item(key = "plan-header") { SectionHeader(title = "今天学什么") }
        item(key = "plan") { DailyPlanCard(plan, onOpenLearn = onOpenLearn) }
        item(key = "exam-header") { SectionHeader(title = "考试与验证", caption = "考试用来检验学得怎么样") }
        item(key = "exam-center") {
            PaperCard(contentPadding = PaddingValues(vertical = 6.dp)) {
                ListRow(
                    icon = AiosIcons.BookOpen,
                    title = "考场",
                    subtitle = "选择试卷开考 · 考试记录与审阅报告",
                    onClick = onOpenExamCenter,
                )
            }
        }
        item(key = "tools-header") { SectionHeader(title = "学习工具") }
        item(key = "tools") {
            PaperCard(contentPadding = PaddingValues(vertical = 6.dp)) {
                ListRow(
                    icon = AiosIcons.Bolt,
                    title = "学习冲刺",
                    subtitle = "48 小时可验证闭环：前测 → 学习练习 → 后测 → 报告",
                    onClick = onOpenLearningSprint,
                    tint = AiosColors.warn,
                    tintBackground = AiosColors.warnSoft,
                )
                HorizontalDivider(color = AiosColors.border, modifier = Modifier.padding(horizontal = 10.dp))
                ListRow(
                    icon = AiosIcons.School,
                    title = "教材工作台",
                    subtitle = "搜教材目录 → 导入我的教材 → 解析 → 一键开学习冲刺",
                    onClick = onOpenTextbook,
                    tint = AiosColors.bad,
                    tintBackground = AiosColors.badSoft,
                )
            }
        }
    }
}

@Composable
private fun DailyPlanCard(state: ProgressUiState, onOpenLearn: () -> Unit) {
    val plan = state.plan
    PaperCard {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
            Stat("今日任务", plan?.task_count?.toString() ?: "—", Modifier.weight(1f))
            Stat("薄弱概念", state.weakConceptCount.toString(), Modifier.weight(1f))
            Stat("可练试卷", state.paperCount.toString(), Modifier.weight(1f))
        }
        state.error?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = AiosColors.bad) }
        val kinds = listOf(
            "new_learning" to "新学",
            "review" to "复习",
            "mistake_retry" to "错题重测",
        )
        var shown = false
        kinds.forEach { (kind, label) ->
            val tasks = plan?.tasks?.filter { it.kind == kind }.orEmpty()
            if (tasks.isNotEmpty()) {
                shown = true
                Text("$label（${tasks.size}）", style = MaterialTheme.typography.titleSmall)
                tasks.forEach { task ->
                    Column(Modifier.padding(start = 4.dp, bottom = 4.dp)) {
                        Text(task.title, style = MaterialTheme.typography.bodyMedium)
                        task.reason?.let { Text(it, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted) }
                    }
                }
            }
        }
        if (!shown && !state.loading) {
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
