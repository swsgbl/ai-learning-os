package com.ailearningos.app.ui.voice

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.Button
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.ui.common.ContentState
import com.ailearningos.app.ui.common.EmptyView
import com.ailearningos.app.ui.common.ErrorView
import com.ailearningos.app.ui.common.LoadingView
import com.ailearningos.app.ui.common.difficultyLabel
import com.ailearningos.app.ui.components.AiosTopBar
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.PillChip
import com.ailearningos.app.ui.components.SectionHeader
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 语音陪练（工作台里的子菜单）：语音链路 → 上次没听完的 → 从全部试卷里挑一份开始。
 * 点哪份试卷就直接进哪份，不用先回学习页找。
 */
@Composable
fun VoicePickerScreen(
    viewModel: VoicePickerViewModel,
    onBack: () -> Unit,
    onStartVoice: (String) -> Unit,
    onResumeVoice: (String) -> Unit,
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    LaunchedEffect(Unit) { viewModel.refresh() }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 4.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item(key = "topbar") { AiosTopBar(title = "语音陪练", onBack = onBack) }
        item(key = "intro") {
            Text(
                "选一份试卷开始：按题听读、口述作答，随时可以暂停、打断或结束。",
                style = MaterialTheme.typography.bodyMedium,
                color = AiosColors.muted,
                modifier = Modifier.padding(horizontal = 6.dp),
            )
        }
        item(key = "providers") {
            PaperCard {
                Text("语音链路", style = MaterialTheme.typography.titleSmall)
                val providers = state.providers
                when {
                    state.providersLoading -> Text("正在获取语音链路…", style = MaterialTheme.typography.bodyMedium, color = AiosColors.muted)
                    providers != null -> Text(
                        "当前模式：${modeLabel(providers.voiceMode)}。听写：${engineLabel(providers.asr)}；播报：${engineLabel(providers.tts)}。",
                        style = MaterialTheme.typography.bodyMedium,
                    )
                    else -> Text(
                        "语音链路状态暂时拿不到（${state.providersError}）。不影响选卷，进了会话如果用不了会如实提示。",
                        style = MaterialTheme.typography.bodyMedium,
                        color = AiosColors.warn,
                    )
                }
                if (!state.providersLoading && (providers == null || providers.asr.fallback || providers.tts.fallback)) {
                    TextButton(onClick = viewModel::retryProviders) { Text("重新检测") }
                }
            }
        }
        state.resumeSlot?.let { slot ->
            item(key = "resume") {
                PaperCard {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        Icon(AiosIcons.Headphones, contentDescription = null, tint = AiosColors.accent)
                        Column(Modifier.weight(1f)) {
                            Text("继续上次的语音陪练", style = MaterialTheme.typography.titleSmall)
                            Text("从上次那一题接着听、接着答", style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
                        }
                        FilledTonalButton(onClick = { onResumeVoice(slot.sessionId) }) { Text("继续") }
                    }
                }
            }
        }
        item(key = "papers-header") { SectionHeader(title = "选择试卷", caption = "我的试卷在前，公共试卷在后") }
        when (val papersState = state.papers) {
            is ContentState.Loading -> item(key = "papers-loading") { LoadingView("正在加载试卷…") }
            is ContentState.Empty -> item(key = "papers-empty") { EmptyView("还没有可以陪练的试卷") }
            is ContentState.Error -> item(key = "papers-error") {
                ErrorView(papersState.message, onRetry = viewModel::refresh)
            }
            is ContentState.Success -> {
                val papers = papersState.value
                val mine = papers.filter { it.mine }
                val public = papers.filter { !it.mine }
                item(key = "mine-list") {
                    PaperCard(contentPadding = PaddingValues(vertical = 6.dp)) {
                        if (mine.isEmpty()) {
                            Text(
                                "你还没有自己的试卷",
                                style = MaterialTheme.typography.bodyMedium,
                                color = AiosColors.muted,
                                modifier = Modifier.padding(horizontal = 10.dp, vertical = 12.dp),
                            )
                        }
                        mine.forEachIndexed { index, paper ->
                            if (index > 0) HorizontalDivider(color = AiosColors.border, modifier = Modifier.padding(horizontal = 10.dp))
                            PickerRow(paper = paper, onStart = { onStartVoice(paper.id) })
                        }
                    }
                }
                if (public.isNotEmpty()) {
                    item(key = "public-list") {
                        PaperCard(contentPadding = PaddingValues(vertical = 6.dp)) {
                            public.forEachIndexed { index, paper ->
                                if (index > 0) HorizontalDivider(color = AiosColors.border, modifier = Modifier.padding(horizontal = 10.dp))
                                PickerRow(paper = paper, onStart = { onStartVoice(paper.id) })
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun PickerRow(paper: PaperSummary, onStart: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 10.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(paper.displayName, style = MaterialTheme.typography.bodyLarge, maxLines = 2, overflow = TextOverflow.Ellipsis)
            Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                if (paper.isCustomCourse) PillChip("课程", color = AiosColors.accentSoft, contentColor = AiosColors.accentStrong)
                paper.displaySubject?.let { PillChip(it) }
                if (paper.difficulty.isNotBlank() && paper.difficulty != "unknown") PillChip(difficultyLabel(paper.difficulty))
            }
        }
        Button(onClick = onStart) {
            Icon(AiosIcons.Mic, contentDescription = null, modifier = Modifier.size(16.dp))
            Spacer(Modifier.width(4.dp))
            Text("开始")
        }
    }
}

private fun modeLabel(mode: String): String = when (mode) {
    "local" -> "本地"
    "cloud" -> "云端"
    "hybrid" -> "混合"
    else -> mode
}

private fun engineLabel(view: com.ailearningos.app.data.model.VoiceProviderView): String =
    view.provider + if (view.fallback) "（已降级）" else ""
