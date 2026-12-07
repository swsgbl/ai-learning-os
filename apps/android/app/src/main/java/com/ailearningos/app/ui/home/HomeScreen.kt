package com.ailearningos.app.ui.home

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
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.pulltorefresh.PullToRefreshBox
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.ui.common.ContentState
import com.ailearningos.app.ui.common.difficultyLabel
import com.ailearningos.app.ui.components.LocalNarrator
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.PillChip
import com.ailearningos.app.ui.components.SearchBarField
import com.ailearningos.app.ui.components.SectionHeader
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.narration.LectureUiState
import com.ailearningos.app.ui.narration.LectureViewModel
import com.ailearningos.app.narration.NarratorStatus
import com.ailearningos.app.ui.narration.rememberNarrationStart
import com.ailearningos.app.ui.session.SessionState
import com.ailearningos.app.ui.session.SessionViewModel
import com.ailearningos.app.ui.theme.AiosColors
import com.ailearningos.app.ui.theme.BrandStyle
import com.ailearningos.app.ui.voice.SpeechInputStatus
import com.ailearningos.app.ui.voice.SpeechInputViewModel
import com.ailearningos.app.ui.voice.rememberSpeechInput
import java.util.Calendar

/**
 * 首页 = 学习。打开 App 第一眼就是自己的课程：
 * 品牌与问候 → 搜索框（右侧麦克风可语音搜索）→ 登录/连接引导 → 上次没听完的语音陪练 →
 * **我的课程**（上次在学的排第一）→ 公共试卷（默认收起）。
 * 每张课程卡右侧的耳机图标直接让 AI 讲师讲这门课。
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(
    learnViewModel: LearnViewModel,
    speechViewModel: SpeechInputViewModel,
    lectureViewModel: LectureViewModel,
    sessionViewModel: SessionViewModel,
    firstLaunch: Boolean,
    onOpenLogin: () -> Unit,
    onOpenCreateCourse: () -> Unit,
    onOpenSearch: (String?) -> Unit,
    onOpenCourse: (String) -> Unit,
    onOpenExamCenter: () -> Unit,
    onResumeVoice: (String) -> Unit,
    onOpenSettings: () -> Unit,
    onOpenProfile: () -> Unit = onOpenSettings,
) {
    val state by learnViewModel.state.collectAsStateWithLifecycle()
    val speech by speechViewModel.state.collectAsStateWithLifecycle()
    val lecture by lectureViewModel.state.collectAsStateWithLifecycle()
    val sessionState by sessionViewModel.state.collectAsStateWithLifecycle()
    val mic = rememberSpeechInput(speechViewModel)
    val narrationStart = rememberNarrationStart()
    var refreshing by remember { mutableStateOf(false) }
    var publicExpanded by remember { mutableStateOf(false) }
    val listening = speech.status == SpeechInputStatus.Recording

    LaunchedEffect(Unit) {
        sessionViewModel.refresh()
        learnViewModel.refresh()
        // 语音搜索：说出来的那句话直接进搜索页
        speechViewModel.results.collect { heard -> onOpenSearch(heard) }
    }
    LaunchedEffect(state.papers) { refreshing = false }
    // 离开首页时还在录音就收掉（不识别、不填）
    DisposableEffect(Unit) {
        onDispose { speechViewModel.cancel() }
    }

    val narrator = LocalNarrator.current
    val narratorState by narrator.state.collectAsStateWithLifecycle()

    PullToRefreshBox(
        isRefreshing = refreshing,
        onRefresh = {
            refreshing = true
            learnViewModel.refresh()
        },
        modifier = Modifier.fillMaxSize(),
    ) {
        LazyColumn(
            modifier = Modifier.fillMaxSize(),
            contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 4.dp, bottom = 20.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp),
        ) {
            item(key = "header") {
                HomeHeader(
                    username = (sessionState as? SessionState.Authenticated)?.user?.username,
                    onOpenProfile = onOpenProfile,
                )
            }
            item(key = "search") {
                Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    SearchBarField(
                        placeholder = "搜索试卷、科目或知识点",
                        onClick = { onOpenSearch(null) },
                        query = if (listening) "正在听，说完再点一下" else null,
                        listening = listening,
                        onMic = mic.tap,
                    )
                    speech.notice?.let { NoticeLine(it, speechViewModel::clearNotice) }
                    lectureNotice(lecture)?.let { NoticeLine(it, lectureViewModel::clearNotice) }
                }
            }
            when (val current = sessionState) {
                is SessionState.Anonymous -> item(key = "signin") {
                    SignInCard(onOpenLogin = onOpenLogin)
                }

                else -> Unit
            }
            if (firstLaunch) {
                item(key = "connect") {
                    PaperCard {
                        Text("欢迎使用砚席", style = MaterialTheme.typography.titleMedium)
                        Text(
                            "这是调试包：先连接你的砚席服务器，再登录开始学习。",
                            style = MaterialTheme.typography.bodyMedium,
                            color = AiosColors.muted,
                        )
                        Button(onClick = onOpenSettings) { Text("连接服务器") }
                    }
                }
            }
            state.voiceResume?.let { slot ->
                item(key = "voice-resume") {
                    PaperCard(onClick = { onResumeVoice(slot.sessionId) }) {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            Icon(AiosIcons.Mic, contentDescription = null, tint = AiosColors.accent)
                            Column(Modifier.weight(1f)) {
                                Text("继续上次的语音陪练", style = MaterialTheme.typography.titleSmall)
                                Text("从上次那一题接着听、接着答", style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
                            }
                            Icon(AiosIcons.ChevronRight, contentDescription = null, tint = AiosColors.subtle)
                        }
                    }
                }
            }
            item(key = "courses-header") {
                val count = state.courses.size
                SectionHeader(
                    title = if (count == 0) "我的课程" else "我的课程（$count）",
                    caption = if (count == 0) "定制的课程会出现在这里" else null,
                    action = {
                        NewCourseButton(onClick = onOpenCreateCourse)
                    },
                )
            }
            val anonymous = sessionState is SessionState.Anonymous
            val papers = state.papers
            when {
                // 没登录时课程接口本来就拒绝：不把「没登录」画成加载失败，登录卡片已经在上面
                anonymous && papers !is ContentState.Success -> Unit

                papers is ContentState.Loading -> item(key = "loading") { CourseSkeleton() }
                papers is ContentState.Error -> item(key = "error") {
                    PaperCard {
                        Text("课程没加载出来", style = MaterialTheme.typography.titleSmall)
                        Text(papers.message, style = MaterialTheme.typography.bodyMedium, color = AiosColors.muted)
                        Button(onClick = learnViewModel::refresh) { Text("重试") }
                    }
                }

                else -> {
                    val courses = state.orderedCourses
                    if (courses.isEmpty()) {
                        item(key = "empty") { EmptyCoursesCard(onOpenCreateCourse = onOpenCreateCourse) }
                    } else {
                        items(courses, key = { "course-${it.id}" }) { paper ->
                            val narrating = narratorState.hasContent &&
                                narratorState.status != NarratorStatus.Ended &&
                                narratorState.title == paper.displayName
                            CourseCard(
                                paper = paper,
                                lastScore = state.latestScore(paper.id),
                                badge = if (state.lastCourseId == paper.id && courses.size > 1) {
                                    // 还在第 1 章的课没什么可「继续」的——刚创建的课尤其如此
                                    if (state.lastCourseChapter > 0) "继续学习" else "开始学习"
                                } else {
                                    null
                                },
                                narrating = narrating,
                                lectureBusy = lecture.loading,
                                onClick = {
                                    learnViewModel.markOpened(paper.id)
                                    onOpenCourse(paper.id)
                                },
                                onListen = {
                                    if (narrating) {
                                        if (narratorState.status == NarratorStatus.Playing) narrator.pause() else narrator.resume()
                                    } else {
                                        narrationStart { lectureViewModel.start(paper.id) }
                                    }
                                },
                                modifier = Modifier.animateItem(),
                            )
                        }
                    }
                }
            }
            val publicPapers = state.publicPapers
            if (publicPapers.isNotEmpty()) {
                item(key = "public-header") {
                    SectionHeader(
                        title = "公共试卷（${publicPapers.size}）",
                        action = {
                            TextButton(onClick = { publicExpanded = !publicExpanded }) {
                                Text(if (publicExpanded) "收起" else "展开", color = AiosColors.accentStrong)
                            }
                        },
                    )
                }
                if (publicExpanded) {
                    items(publicPapers, key = { "public-${it.id}" }) { paper ->
                        PublicPaperRow(paper = paper, onClick = onOpenExamCenter, modifier = Modifier.animateItem())
                    }
                }
            }
        }
    }
}

private fun lectureNotice(lecture: LectureUiState): String? = when {
    lecture.loading -> "AI 讲师正在备课…"
    lecture.error != null -> lecture.error
    lecture.unavailable -> "这门课暂时没有讲稿（不是定制课程）"
    else -> null
}

@Composable
private fun HomeHeader(username: String?, onOpenProfile: () -> Unit) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(start = 6.dp, end = 2.dp, top = 12.dp, bottom = 2.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text("砚席", style = BrandStyle)
            Spacer(Modifier.height(2.dp))
            Text(
                greeting(username),
                style = MaterialTheme.typography.bodyMedium,
                color = AiosColors.muted,
            )
        }
        IconButton(onClick = onOpenProfile) {
            Box(
                Modifier
                    .size(38.dp)
                    .clip(CircleShape)
                    .background(AiosColors.accent),
                contentAlignment = Alignment.Center,
            ) {
                Text(
                    username?.take(1)?.uppercase() ?: "客",
                    style = MaterialTheme.typography.titleSmall,
                    color = AiosColors.accentFg,
                )
            }
        }
    }
}

private fun greeting(username: String?): String {
    val hour = Calendar.getInstance().get(Calendar.HOUR_OF_DAY)
    val hello = when {
        hour < 6 -> "夜深了"
        hour < 11 -> "早上好"
        hour < 14 -> "中午好"
        hour < 18 -> "下午好"
        else -> "晚上好"
    }
    return if (username.isNullOrBlank()) "$hello，今天想学点什么？" else "$hello，$username"
}

@Composable
private fun NewCourseButton(onClick: () -> Unit) {
    Button(
        onClick = onClick,
        colors = ButtonDefaults.buttonColors(
            containerColor = AiosColors.accentSoft,
            contentColor = AiosColors.accentStrong,
        ),
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 8.dp),
    ) {
        Icon(AiosIcons.Add, contentDescription = null, modifier = Modifier.size(18.dp))
        Spacer(Modifier.width(4.dp))
        Text("新建课程")
    }
}

@Composable
private fun SignInCard(onOpenLogin: () -> Unit) {
    PaperCard {
        Text("登录后，你的课程会在这里", style = MaterialTheme.typography.titleMedium)
        Text(
            "定制的课程、练习记录和错题报告都跟着账号走。",
            style = MaterialTheme.typography.bodyMedium,
            color = AiosColors.muted,
        )
        Button(onClick = onOpenLogin) { Text("登录 / 注册") }
    }
}

@Composable
private fun EmptyCoursesCard(onOpenCreateCourse: () -> Unit) {
    PaperCard {
        Text("定制你的第一门课程", style = MaterialTheme.typography.titleMedium)
        Text(
            "说出你想学的主题、学科或行业，AI 会生成章节方案；确认后它就是一门可以学、可以练、也可以让 AI 讲师讲给你听的课程。",
            style = MaterialTheme.typography.bodyMedium,
            color = AiosColors.muted,
        )
        Button(onClick = onOpenCreateCourse, modifier = Modifier.align(Alignment.End)) {
            Icon(AiosIcons.Add, contentDescription = null, modifier = Modifier.size(18.dp))
            Spacer(Modifier.width(4.dp))
            Text("新建课程")
        }
    }
}

@Composable
private fun CourseCard(
    paper: PaperSummary,
    lastScore: Int?,
    badge: String?,
    narrating: Boolean,
    lectureBusy: Boolean,
    onClick: () -> Unit,
    onListen: () -> Unit,
    modifier: Modifier = Modifier,
) {
    PaperCard(modifier = modifier, onClick = onClick) {
        Row(verticalAlignment = Alignment.Top) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                badge?.let { PillChip(it, color = AiosColors.accentSoft, contentColor = AiosColors.accentStrong) }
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
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                }
                Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    // 这次发版之前生成的课程，学科/难度还是导入器写的占位值（imported / unknown），不拿来充数
                    if (paper.subject.isNotBlank() && paper.subject != "imported") PillChip(paper.subject)
                    if (paper.difficulty != "unknown") PillChip(difficultyLabel(paper.difficulty))
                    if (paper.durationMinutes > 0) PillChip("${paper.durationMinutes} 分钟")
                }
            }
            Spacer(Modifier.width(10.dp))
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                if (lastScore != null) {
                    Text("$lastScore", style = MaterialTheme.typography.headlineSmall, color = AiosColors.accentStrong)
                    Text("最近得分", style = MaterialTheme.typography.labelSmall, color = AiosColors.muted)
                    Spacer(Modifier.height(6.dp))
                }
                // 耳机：让 AI 讲师直接讲这门课（退到后台也能继续听）
                IconButton(onClick = onListen, enabled = !lectureBusy) {
                    when {
                        lectureBusy -> LinearProgressIndicator(modifier = Modifier.size(22.dp))
                        narrating -> Icon(AiosIcons.Pause, contentDescription = "暂停 AI 讲师", tint = AiosColors.accent)
                        else -> Icon(AiosIcons.Headphones, contentDescription = "AI 讲师讲这门课", tint = AiosColors.accent)
                    }
                }
            }
        }
    }
}

@Composable
private fun PublicPaperRow(paper: PaperSummary, onClick: () -> Unit, modifier: Modifier = Modifier) {
    PaperCard(
        modifier = modifier,
        onClick = onClick,
        shape = MaterialTheme.shapes.medium,
        contentPadding = PaddingValues(horizontal = 16.dp, vertical = 12.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(2.dp)) {
                Text(paper.title, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text(
                    listOf(paper.subject, difficultyLabel(paper.difficulty)).filter(String::isNotBlank).joinToString(" · "),
                    style = MaterialTheme.typography.bodySmall,
                    color = AiosColors.muted,
                )
            }
            Icon(AiosIcons.ChevronRight, contentDescription = "去考场", tint = AiosColors.subtle)
        }
    }
}

@Composable
private fun NoticeLine(text: String, onDismiss: () -> Unit) {
    Row(
        Modifier
            .fillMaxWidth()
            .padding(horizontal = 6.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            text,
            style = MaterialTheme.typography.bodySmall,
            color = AiosColors.warn,
            modifier = Modifier.weight(1f),
        )
        TextButton(onClick = onDismiss) { Text("知道了", color = AiosColors.accentStrong) }
    }
}

@Composable
private fun CourseSkeleton() {
    PaperCard {
        Box(
            Modifier
                .fillMaxWidth(0.6f)
                .height(20.dp)
                .clip(CircleShape)
                .background(AiosColors.surface2),
        )
        Spacer(Modifier.height(10.dp))
        Box(
            Modifier
                .fillMaxWidth()
                .height(14.dp)
                .clip(CircleShape)
                .background(AiosColors.surface2),
        )
    }
}
