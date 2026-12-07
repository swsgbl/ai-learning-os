package com.ailearningos.app.ui.create

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.material3.Button
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.compose.material3.IconButton
import com.ailearningos.app.ui.components.AiosTopBar
import com.ailearningos.app.ui.common.ContentState
import com.ailearningos.app.ui.components.MicWithPulse
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.ReadAloudButton
import com.ailearningos.app.ui.theme.AiosColors
import com.ailearningos.app.ui.voice.SpeechInputStatus
import com.ailearningos.app.ui.voice.SpeechInputViewModel
import com.ailearningos.app.ui.voice.rememberSpeechInput

/**
 * 定制课程（App 端闭环）：说出或输入学习目标 → 章节方案 → 一键生成课程。
 * 学习目标可以**用说的**：输入框右侧的麦克风把听到的话填进去，确认后再生成。
 * 目标没有概念匹配时如实展示服务端返回的引导；生成后回到首页，课程排在「我的课程」最前面。
 */
@Composable
fun CreateCourseScreen(
    viewModel: CreateCourseViewModel,
    speechViewModel: SpeechInputViewModel,
    onDone: () -> Unit,
    onBack: () -> Unit,
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val speech by speechViewModel.state.collectAsStateWithLifecycle()
    val mic = rememberSpeechInput(speechViewModel)

    LaunchedEffect(state.createdPaper) {
        if (state.createdPaper != null) {
            viewModel.consumeCreatedPaper()
            onDone()
        }
    }
    LaunchedEffect(Unit) {
        // 语音输入：听到的话填进学习目标
        speechViewModel.results.collect { heard -> viewModel.onGoalChange(heard) }
    }
    DisposableEffect(Unit) {
        onDispose { speechViewModel.cancel() }
    }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item(key = "topbar") { AiosTopBar(title = "新建课程", onBack = onBack) }
        item(key = "intro") {
            Column(Modifier.padding(horizontal = 6.dp)) {
                Text("想学什么？", style = MaterialTheme.typography.headlineMedium)
                Spacer(Modifier.height(4.dp))
                Text(
                    "说出主题、学科或行业，比如「我想学 SQL 数据分析」。AI 会先给出章节方案，确认后变成一门可以学、可以练、也可以听课的课程。",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.muted,
                )
            }
        }
        item(key = "goal") {
            PaperCard {
                Text("学习目标", style = MaterialTheme.typography.titleSmall, color = AiosColors.accentStrong)
                Spacer(Modifier.height(8.dp))
                OutlinedTextField(
                    value = state.goal,
                    onValueChange = viewModel::onGoalChange,
                    placeholder = { Text("我想学 ……（也可以点右边麦克风说出来）") },
                    minLines = 3,
                    modifier = Modifier.fillMaxWidth(),
                    trailingIcon = {
                        IconButton(
                            onClick = mic.tap,
                            enabled = speech.status != SpeechInputStatus.Transcribing,
                        ) {
                            MicWithPulse(active = speech.status == SpeechInputStatus.Recording)
                        }
                    },
                )
                speech.notice?.let {
                    Spacer(Modifier.height(6.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text(
                            if (speech.status == SpeechInputStatus.Transcribing) "正在识别…" else it,
                            style = MaterialTheme.typography.bodySmall,
                            color = if (speech.status == SpeechInputStatus.Transcribing) AiosColors.muted else AiosColors.warn,
                            modifier = Modifier.weight(1f),
                        )
                        TextButton(onClick = speechViewModel::clearNotice) {
                            Text("知道了", color = AiosColors.accentStrong)
                        }
                    }
                }
                Spacer(Modifier.height(10.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    Button(
                        onClick = viewModel::generate,
                        enabled = !state.generating && state.goal.isNotBlank(),
                        modifier = Modifier.weight(1f),
                    ) {
                        if (state.generating) {
                            CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp, color = AiosColors.accentFg)
                            Spacer(Modifier.width(8.dp))
                        }
                        Text(if (state.generating) "正在组织课程…" else "生成课程方案")
                    }
                }
            }
        }
        when (val draft = state.draft) {
            is ContentState.Success -> item(key = "plan") {
                CoursePlanCard(draft.value, state.materializing, viewModel::materialize)
            }

            is ContentState.Error -> item(key = "plan-error") {
                Text(draft.message, style = MaterialTheme.typography.bodyMedium, color = AiosColors.warn)
            }

            else -> Unit
        }
        state.notice?.let { notice ->
            item(key = "notice") {
                Text(notice, style = MaterialTheme.typography.bodyMedium, color = AiosColors.warn, textAlign = TextAlign.Start)
            }
        }
    }
}

@Composable
private fun CoursePlanCard(plan: CoursePlanView, materializing: Boolean, onMaterialize: () -> Unit) {
    PaperCard {
        Text("课程方案（${plan.chapters.size} 章）", style = MaterialTheme.typography.titleMedium)
        Spacer(Modifier.height(4.dp))
        Text(plan.goal, style = MaterialTheme.typography.bodyMedium)
        if (plan.note.isNotBlank()) {
            Text(plan.note, style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
        }
        Spacer(Modifier.height(8.dp))
        plan.chapters.forEach { chapter ->
            Column(Modifier.padding(start = 4.dp, bottom = 6.dp)) {
                Text(
                    "第${chapter.chapterNo}章 · ${chapter.title}（难度 ${chapter.difficulty}）",
                    style = MaterialTheme.typography.bodyMedium,
                )
                if (chapter.assessmentStem.isNotBlank()) {
                    Text(
                        "评估：${chapter.assessmentStem}",
                        style = MaterialTheme.typography.bodySmall,
                        color = AiosColors.muted,
                    )
                }
            }
        }
        Spacer(Modifier.height(6.dp))
        Button(onClick = onMaterialize, enabled = !materializing, modifier = Modifier.fillMaxWidth()) {
            Text(if (materializing) "正在生成课程…" else "生成课程")
        }
        Text(
            "课程只对你自己可见。生成后会出现在首页「我的课程」，可以让 AI 讲师逐章讲给你听。",
            style = MaterialTheme.typography.bodySmall,
            color = AiosColors.muted,
        )
        ReadAloudButton(
            text = plan.chapters.joinToString("。") { "第${it.chapterNo}章，${it.title}" },
            title = plan.goal,
            heading = "课程方案",
            label = "朗读方案",
        )
    }
}
