package com.ailearningos.app.ui.home

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyListScope
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.data.remote.ExamHistoryItemDto
import com.ailearningos.app.ui.common.ContentState
import com.ailearningos.app.ui.common.difficultyLabel
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.PillChip
import com.ailearningos.app.ui.components.SectionHeader
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 学习页的「试卷」子菜单：全部试卷都在这里——我的试卷（定制课程、导入卷、冲刺卷……）
 * 和公共试卷。每一卷都能直接学习、开考、语音陪练、回看报告。
 *
 * 以前首页只列定制课程，用户自己生成的其它试卷在这里找不到（真机实测反馈「被隐藏了」）。
 */
internal fun LazyListScope.paperLibrary(
    state: LearnUiState,
    anonymous: Boolean,
    onOpenLogin: () -> Unit,
    onRefresh: () -> Unit,
    onOpenCourse: (String) -> Unit,
    onStartExam: (String) -> Unit,
    onStartVoice: (String) -> Unit,
    onOpenReview: (String) -> Unit,
) {
    when {
        // 试卷接口要登录：没登录就请人登录，不画成「加载失败」
        anonymous -> item(key = "papers-signin") {
            PaperCard {
                Text("登录后查看你的试卷", style = MaterialTheme.typography.titleSmall)
                Text(
                    "你定制的课程、生成的试卷和考试记录都跟着账号走。",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.muted,
                )
                Button(onClick = onOpenLogin) { Text("登录 / 注册") }
            }
        }

        state.papers is ContentState.Loading -> item(key = "papers-loading") {
            PaperSkeleton()
        }

        state.papers is ContentState.Error -> item(key = "papers-error") {
            val message = (state.papers as ContentState.Error).message
            PaperCard {
                Text("试卷没加载出来", style = MaterialTheme.typography.titleSmall)
                Text(message, style = MaterialTheme.typography.bodyMedium, color = AiosColors.muted)
                Button(onClick = onRefresh) { Text("重试") }
            }
        }

        else -> {
            val all = (state.papers as? ContentState.Success)?.value.orEmpty()
            val mine = all.filter { it.mine }
            val public = all.filter { !it.mine }
            item(key = "mine-header") {
                SectionHeader(
                    title = if (mine.isEmpty()) "我的试卷" else "我的试卷（${mine.size}）",
                    caption = "课程、导入卷和冲刺卷都在这里",
                )
            }
            if (mine.isEmpty()) {
                item(key = "mine-empty") {
                    PaperCard {
                        Text("你还没有试卷", style = MaterialTheme.typography.titleSmall)
                        Text(
                            "回到「我的课程」新建一门课，或到工作台的学习冲刺生成一份。",
                            style = MaterialTheme.typography.bodyMedium,
                            color = AiosColors.muted,
                        )
                    }
                }
            }
            items(mine, key = { "mine-${it.id}" }) { paper ->
                LibraryPaperCard(
                    paper = paper,
                    history = state.examHistory[paper.id].orEmpty(),
                    onOpenCourse = onOpenCourse,
                    onStartExam = onStartExam,
                    onStartVoice = onStartVoice,
                    onOpenReview = onOpenReview,
                )
            }
            if (public.isNotEmpty()) {
                item(key = "public-header") {
                    SectionHeader(title = "公共试卷（${public.size}）", caption = "系统公共卷，任何人都可以练")
                }
                items(public, key = { "public-${it.id}" }) { paper ->
                    LibraryPaperCard(
                        paper = paper,
                        history = state.examHistory[paper.id].orEmpty(),
                        onOpenCourse = onOpenCourse,
                        onStartExam = onStartExam,
                        onStartVoice = onStartVoice,
                        onOpenReview = onOpenReview,
                    )
                }
            }
        }
    }
}

/** 一份试卷：标题、元信息、最近成绩，以及这一卷能做的全部事情 */
@Composable
private fun LibraryPaperCard(
    paper: PaperSummary,
    history: List<ExamHistoryItemDto>,
    onOpenCourse: (String) -> Unit,
    onStartExam: (String) -> Unit,
    onStartVoice: (String) -> Unit,
    onOpenReview: (String) -> Unit,
) {
    PaperCard {
        Text(
            paper.displayName,
            style = MaterialTheme.typography.titleMedium,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
        )
        if (paper.subtitle.isNotBlank()) {
            Text(
                paper.subtitle,
                style = MaterialTheme.typography.bodySmall,
                color = AiosColors.muted,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis,
            )
        }
        Row(
            Modifier.horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(6.dp),
        ) {
            if (paper.isCustomCourse) PillChip("课程", color = AiosColors.accentSoft, contentColor = AiosColors.accentStrong)
            paper.displaySubject?.let { PillChip(it) }
            if (paper.difficulty.isNotBlank() && paper.difficulty != "unknown") PillChip(difficultyLabel(paper.difficulty))
            if (paper.durationMinutes > 0) PillChip("${paper.durationMinutes} 分钟")
            paper.year?.let { PillChip(it.toString()) }
        }
        history.firstOrNull()?.let { latest ->
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text(
                    historyLine(latest),
                    style = MaterialTheme.typography.bodySmall,
                    color = AiosColors.muted,
                    modifier = Modifier.weight(1f),
                )
                val reportable = history.firstOrNull { it.has_report }
                if (reportable != null) {
                    TextButton(onClick = { onOpenReview(reportable.exam_id) }) { Text("查看报告") }
                }
            }
        }
        if (paper.isCustomCourse) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.fillMaxWidth()) {
                Button(onClick = { onOpenCourse(paper.id) }, modifier = Modifier.weight(1f)) {
                    Icon(AiosIcons.School, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("学习课程")
                }
                OutlinedButton(onClick = { onStartExam(paper.id) }, modifier = Modifier.weight(1f)) {
                    Icon(AiosIcons.BookOpen, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("开始考试")
                }
            }
            VoiceButton(paper.id, onStartVoice)
        } else {
            Button(onClick = { onStartExam(paper.id) }, modifier = Modifier.fillMaxWidth()) {
                Icon(AiosIcons.BookOpen, contentDescription = null, modifier = Modifier.size(16.dp))
                Spacer(Modifier.width(6.dp))
                Text("开始考试")
            }
            VoiceButton(paper.id, onStartVoice)
        }
    }
}

@Composable
private fun VoiceButton(paperId: String, onStartVoice: (String) -> Unit) {
    OutlinedButton(onClick = { onStartVoice(paperId) }, modifier = Modifier.fillMaxWidth()) {
        Icon(AiosIcons.Mic, contentDescription = null, modifier = Modifier.size(16.dp))
        Spacer(Modifier.width(6.dp))
        Text("语音陪练")
    }
}

/** 最近一次考试的一句话：分数 · 日期 · 对题数；没交卷就说没交卷 */
internal fun historyLine(item: ExamHistoryItemDto): String = buildString {
    append(item.score?.let { "$it 分" } ?: "未交卷")
    item.correct_count?.let { append(" · $it/${item.question_count ?: "?"} 对") }
    append(" · ${item.started_at.take(10)}")
}

@Composable
private fun PaperSkeleton() {
    PaperCard {
        repeat(3) {
            LinearProgressIndicator(modifier = Modifier.fillMaxWidth().height(6.dp))
        }
    }
}
