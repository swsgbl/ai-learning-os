package com.ailearningos.app.ui.study

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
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
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.pager.HorizontalPager
import androidx.compose.foundation.pager.rememberPagerState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.runtime.SideEffect
import androidx.compose.runtime.snapshotFlow
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.data.model.CUSTOM_COURSE_TITLE_PREFIX
import com.ailearningos.app.data.remote.StudyChapterDto
import com.ailearningos.app.narration.Narration
import com.ailearningos.app.ui.components.AiosTopBar
import com.ailearningos.app.ui.components.LocalNarrator
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.PillChip
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.narration.LectureViewModel
import com.ailearningos.app.narration.NarratorStatus
import com.ailearningos.app.ui.narration.rememberNarrationStart
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 课程页（先学习再考试）：一门定制课程一页看完——
 * 课程目标 → AI 讲师（整门课逐章讲，后台继续）→ 章节横滑卡片（学习目标 / 练一练 / 朗读本章 / 语音陪练）→ 模拟考。
 * 读到哪一章记在本机，下次从那一章开始。右上角「管理课程」随时可以改这门课（见 [CourseEditor]）。
 */
@Composable
fun CourseScreen(
    viewModel: CourseViewModel,
    lectureViewModel: LectureViewModel,
    paperId: String,
    onStartExam: () -> Unit,
    onStartVoice: () -> Unit,
    onOpenReview: (String) -> Unit,
    onBack: () -> Unit,
) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val lecture by lectureViewModel.state.collectAsStateWithLifecycle()
    val narrator = LocalNarrator.current
    val narratorState by narrator.state.collectAsStateWithLifecycle()
    val narrationStart = rememberNarrationStart()
    LaunchedEffect(paperId) { viewModel.load(paperId) }

    val view = state.view
    // 试卷标题带「定制课程 · 」前缀；页面与朗读器用的是去掉前缀的名字
    val courseName = view?.paper_title?.removePrefix(CUSTOM_COURSE_TITLE_PREFIX)?.ifBlank { null } ?: view?.paper_title.orEmpty()
    var menuOpen by remember(paperId) { mutableStateOf(false) }

    // 课程改过之后，正在讲的还是旧讲稿：停掉，并提示重新点「AI 讲师讲这门课」
    // （改名之后课程名变了，所以记下这门课用过的每一个名字来认出它的讲稿）
    var lectureStale by remember(paperId) { mutableStateOf(false) }
    var courseNames by remember(paperId) { mutableStateOf(setOf<String>()) }
    SideEffect { if (courseName.isNotBlank()) courseNames = courseNames + courseName }
    LaunchedEffect(state.notice) {
        if (state.notice != null && narratorState.hasContent && narratorState.title in courseNames) {
            narrator.stop()
            lectureStale = true
        }
    }
    LaunchedEffect(lecture.loading) { if (lecture.loading) lectureStale = false }
    // 编辑栏开着时按返回键 = 不改了（不离开课程页）
    BackHandler(enabled = state.edit != null && state.saving == null, onBack = viewModel::cancelEdit)
    val pagerState = rememberPagerState(initialPage = state.chapterIndex.coerceAtLeast(0)) {
        state.chapterCount.coerceAtLeast(1)
    }

    // 按钮翻章 → 滑到那一页；用户横滑 → 记下读到第几章
    LaunchedEffect(state.chapterIndex) {
        if (state.chapterCount > 0 && pagerState.currentPage != state.chapterIndex) {
            pagerState.animateScrollToPage(state.chapterIndex)
        }
    }
    LaunchedEffect(pagerState) {
        snapshotFlow { pagerState.settledPage }.collect { page ->
            if (state.chapterCount > 0 && page != state.chapterIndex) viewModel.goTo(page)
        }
    }

    // AI 讲师讲到哪一章，卡片就翻到哪一章；自己滑动浏览不打扰，下次换章再跟
    LaunchedEffect(narratorState.hasContent, narratorState.title, narratorState.itemIndex, state.chapterCount) {
        val narrating = narratorState.hasContent && narratorState.status == NarratorStatus.Playing && narratorState.title == courseName
        val chapterNo = narratorState.currentItem?.id?.removePrefix("chapter-")?.toIntOrNull()
        val page = view?.chapters?.indexOfFirst { it.chapter_no == chapterNo } ?: -1
        if (narrating && chapterNo != null && page >= 0 && page != state.chapterIndex) viewModel.goTo(page)
    }

    Column(Modifier.fillMaxSize()) {
        AiosTopBar(
            title = "课程",
            onBack = onBack,
            trailing = if (view != null) {
                {
                    ManageCourseEntry(
                        open = menuOpen,
                        onOpenChange = { menuOpen = it },
                        chapterNo = state.chapter?.chapter_no,
                        onPick = {
                            menuOpen = false
                            viewModel.startEdit(it)
                        },
                    )
                }
            } else {
                null
            },
        )
        when {
            state.loading -> Column(Modifier.fillMaxSize()) {
                Text(
                    "正在翻开这门课…",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.muted,
                    modifier = Modifier.padding(16.dp),
                )
            }

            view == null -> Column(Modifier.fillMaxSize()) {
                PaperCard {
                    Text("这门课暂时打不开", style = MaterialTheme.typography.titleMedium)
                    Text(
                        state.error ?: "不是定制课程，或者网络有问题。",
                        style = MaterialTheme.typography.bodyMedium,
                        color = AiosColors.muted,
                    )
                    Spacer(Modifier.height(10.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Button(onClick = viewModel::retry) { Text("重试") }
                        OutlinedButton(onClick = onBack) { Text("返回") }
                    }
                }
            }

            else -> {
                // 页头很矮：课程名、目标、章节信息，右侧就是「AI 讲师讲这门课」——这一页的主操作
                // 不该藏在折叠线下面（模拟器实测：放在卡片里要滚动才看得到）。
                // 字体放大时页头最多占四成高、可以滚；其余高度都留给章节卡片
                val narrating = narratorState.hasContent &&
                    narratorState.status != NarratorStatus.Ended &&
                    narratorState.title == courseName
                val playing = narratorState.status == NarratorStatus.Playing
                val lectureNotice = lecture.error ?: if (lecture.unavailable) "这门课暂时没有讲稿" else null
                LazyColumn(
                    modifier = Modifier
                        .fillMaxWidth()
                        .weight(HEADER_WEIGHT, fill = false),
                    contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 12.dp),
                    verticalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    item(key = "hero") {
                        Column(Modifier.padding(horizontal = 6.dp)) {
                            Text(courseName, style = MaterialTheme.typography.headlineMedium)
                            // 目标说的就是课程名时不重复一遍
                            val goal = view.goal.trim()
                            if (goal.isNotBlank() && goal != courseName.trim()) {
                                Spacer(Modifier.height(4.dp))
                                Text(
                                    "学习目标：$goal",
                                    style = MaterialTheme.typography.bodyMedium,
                                    color = AiosColors.muted,
                                    maxLines = 2,
                                    overflow = TextOverflow.Ellipsis,
                                )
                            }
                            Spacer(Modifier.height(10.dp))
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                horizontalArrangement = Arrangement.spacedBy(6.dp),
                            ) {
                                PillChip("共 ${view.chapters.size} 章")
                                if (view.chapters.isNotEmpty()) {
                                    PillChip("难度 ${view.chapters[state.chapterIndex].difficulty}/5")
                                }
                                Spacer(Modifier.weight(1f))
                                LecturerButton(
                                    loading = lecture.loading,
                                    narrating = narrating,
                                    playing = playing,
                                    onStart = { narrationStart { lectureViewModel.start(paperId) } },
                                    onToggle = { if (playing) narrator.pause() else narrator.resume() },
                                )
                            }
                            if (lecture.loading) {
                                Spacer(Modifier.height(10.dp))
                                LinearProgressIndicator(
                                    modifier = Modifier.fillMaxWidth(),
                                    color = AiosColors.accent,
                                    trackColor = AiosColors.surface3,
                                )
                            }
                        }
                    }
                    val notice = state.notice?.let { summary ->
                        if (lectureStale) "$summary 之前的讲稿已停播——点「AI 讲师讲这门课」听新版。" else summary
                    }
                    if (notice != null) {
                        item(key = "notice") {
                            LectureNotice(notice = notice, onDismiss = viewModel::clearNotice, color = AiosColors.accentStrong)
                        }
                    }
                    if (lectureNotice != null) {
                        item(key = "lecture-notice") {
                            LectureNotice(notice = lectureNotice, onDismiss = lectureViewModel::clearNotice)
                        }
                    }
                }
                val edit = state.edit
                if (edit != null) {
                    CourseEditor(
                        edit = edit,
                        goal = view.goal,
                        chapter = state.chapter,
                        chapterCount = view.chapters.size,
                        saving = state.saving != null,
                        saveError = state.saveError,
                        onSubmit = viewModel::submit,
                        onCancel = viewModel::cancelEdit,
                    )
                } else if (view.chapters.isEmpty()) {
                    PaperCard(
                        modifier = Modifier.weight(1f),
                        contentPadding = PaddingValues(start = 16.dp, end = 16.dp),
                    ) { Text("这门课还没有章节。", style = MaterialTheme.typography.bodyMedium) }
                } else {
                    HorizontalPager(
                        state = pagerState,
                        modifier = Modifier
                            .fillMaxWidth()
                            .weight(1f),
                        contentPadding = PaddingValues(horizontal = 28.dp),
                        pageSpacing = 12.dp,
                    ) { page ->
                        val chapter = view.chapters.getOrNull(page) ?: return@HorizontalPager
                        ChapterCard(
                            chapter = chapter,
                            position = page + 1,
                            total = view.chapters.size,
                            onReadAloud = {
                                narrationStart {
                                    narrator.play(courseName, chapterNarration(courseName, chapter, page + 1))
                                }
                            },
                            onStartVoice = onStartVoice,
                        )
                    }
                    ChapterPagerControls(
                        position = state.chapterIndex + 1,
                        total = view.chapters.size,
                        onPrevious = viewModel::previous,
                        onNext = viewModel::next,
                        onStartExam = onStartExam,
                        onStartVoice = onStartVoice,
                    )
                }
            }
        }
    }
}

/** 页头最多占页面高度的比例（其余留给章节卡片） */
private const val HEADER_WEIGHT = 0.42f

private fun chapterNarration(paperTitle: String, chapter: StudyChapterDto, position: Int): List<com.ailearningos.app.narration.NarrationItem> {
    val heading = "第${chapter.chapter_no}章 · ${chapter.title}"
    val paragraphs = buildList {
        add("第${chapter.chapter_no}章：${chapter.title}。")
        if (chapter.objectives.isNotBlank()) add("学习目标：${chapter.objectives}")
        if (chapter.assessment_stem.isNotBlank()) add("练一练：${chapter.assessment_stem}")
        chapter.questions.firstOrNull()?.stem?.takeIf(String::isNotBlank)?.let { add("练习题：$it") }
    }
    return Narration.of(paperTitle, heading, *paragraphs.toTypedArray())
}

@Composable
private fun LecturerButton(
    loading: Boolean,
    narrating: Boolean,
    playing: Boolean,
    onStart: () -> Unit,
    onToggle: () -> Unit,
) {
    FilledTonalButton(
        onClick = if (narrating) onToggle else onStart,
        enabled = !loading,
        colors = ButtonDefaults.filledTonalButtonColors(
            containerColor = AiosColors.accentSoft,
            contentColor = AiosColors.accentStrong,
        ),
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp),
    ) {
        when {
            loading -> {
                CircularProgressIndicator(
                    modifier = Modifier.size(16.dp),
                    strokeWidth = 2.dp,
                    color = AiosColors.accentStrong,
                )
                Spacer(Modifier.width(8.dp))
                Text("讲师正在备课…", maxLines = 1)
            }

            narrating -> {
                Icon(
                    if (playing) AiosIcons.Pause else AiosIcons.Play,
                    contentDescription = null,
                    modifier = Modifier.size(18.dp),
                )
                Spacer(Modifier.width(6.dp))
                Text(if (playing) "暂停讲课" else "继续讲课", maxLines = 1)
            }

            else -> {
                Icon(AiosIcons.Headphones, contentDescription = null, modifier = Modifier.size(18.dp))
                Spacer(Modifier.width(6.dp))
                Text("AI 讲师讲这门课", maxLines = 1)
            }
        }
    }
}

@Composable
private fun LectureNotice(notice: String, onDismiss: () -> Unit, color: Color = AiosColors.warn) {
    Row(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            notice,
            style = MaterialTheme.typography.bodySmall,
            color = color,
            modifier = Modifier.weight(1f),
        )
        androidx.compose.material3.TextButton(onClick = onDismiss) {
            Text("知道了", color = AiosColors.accentStrong)
        }
    }
}

@Composable
private fun ChapterCard(
    chapter: StudyChapterDto,
    position: Int,
    total: Int,
    onReadAloud: () -> Unit,
    onStartVoice: () -> Unit,
) {
    PaperCard(modifier = Modifier.fillMaxSize(), contentPadding = PaddingValues(18.dp)) {
        // 章节内容可滚：屏幕矮、字大或者通知栏播放条出现时，按钮也不会被挤出卡片
        Column(
            Modifier
                .weight(1f)
                .verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(
                    "第 $position 章 / 共 $total 章",
                    style = MaterialTheme.typography.labelLarge,
                    color = AiosColors.accentStrong,
                )
                PillChip("难度 ${chapter.difficulty}/5", color = AiosColors.surface2)
            }
            Text(chapter.title, style = MaterialTheme.typography.headlineSmall)
            if (chapter.objectives.isNotBlank()) {
                Text("学习目标", style = MaterialTheme.typography.titleSmall, color = AiosColors.accentStrong)
                Text(chapter.objectives, style = MaterialTheme.typography.bodyLarge)
            }
            if (chapter.assessment_stem.isNotBlank()) {
                Text("练一练", style = MaterialTheme.typography.titleSmall, color = AiosColors.accentStrong)
                Text(
                    "读完试着口头回答，再正式考试检验：",
                    style = MaterialTheme.typography.bodySmall,
                    color = AiosColors.muted,
                )
                Text(chapter.assessment_stem, style = MaterialTheme.typography.bodyLarge)
            }
            chapter.questions.drop(1).take(2).forEach { question ->
                Text(
                    "· ${question.stem}",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.inkSoft,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }
        Spacer(Modifier.height(14.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Button(onClick = onReadAloud, modifier = Modifier.weight(1f)) {
                Icon(AiosIcons.Headphones, contentDescription = null, modifier = Modifier.size(18.dp))
                Spacer(Modifier.size(6.dp))
                Text("朗读本章", maxLines = 1)
            }
            OutlinedButton(onClick = onStartVoice, modifier = Modifier.weight(1f)) {
                Text("语音陪练", maxLines = 1)
            }
        }
    }
}

@Composable
private fun ChapterPagerControls(
    position: Int,
    total: Int,
    onPrevious: () -> Unit,
    onNext: () -> Unit,
    onStartExam: () -> Unit,
    onStartVoice: () -> Unit,
) {
    Column(Modifier.fillMaxWidth().padding(horizontal = 24.dp, vertical = 10.dp)) {
        // 进度点：当前章是实心墨绿
        LazyRow(
            horizontalArrangement = Arrangement.spacedBy(6.dp),
            modifier = Modifier.padding(bottom = 10.dp),
        ) {
            items(total) { index ->
                Box(
                    Modifier
                        .size(if (index == position - 1) 10.dp else 6.dp)
                        .clip(CircleShape)
                        .background(if (index == position - 1) AiosColors.accent else AiosColors.borderStrong),
                )
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            OutlinedButton(onClick = onPrevious, enabled = position > 1, modifier = Modifier.weight(1f)) { Text("上一章") }
            Text(
                "$position / $total",
                style = MaterialTheme.typography.labelLarge,
                color = AiosColors.muted,
                textAlign = TextAlign.Center,
            )
            if (position < total) {
                Button(onClick = onNext, modifier = Modifier.weight(1f)) { Text("下一章") }
            } else {
                Button(onClick = onStartExam, modifier = Modifier.weight(1f)) { Text("学完了，去模拟考") }
            }
        }
        Spacer(Modifier.height(4.dp))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center) {
            androidx.compose.material3.TextButton(onClick = onStartVoice) {
                Icon(AiosIcons.Mic, contentDescription = null, modifier = Modifier.size(18.dp), tint = AiosColors.accentStrong)
                Spacer(Modifier.size(6.dp))
                Text("整卷语音陪练", color = AiosColors.accentStrong)
            }
        }
    }
}
