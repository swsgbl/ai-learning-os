package com.ailearningos.app.ui

import android.content.Intent
import android.net.Uri
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutHorizontally
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.ailearningos.app.BuildConfig
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.ui.components.LocalNarrator
import com.ailearningos.app.ui.create.CreateCourseScreen
import com.ailearningos.app.ui.create.CreateCourseViewModel
import com.ailearningos.app.ui.exam.ExamCenterScreen
import com.ailearningos.app.ui.exam.ExamScreen
import com.ailearningos.app.ui.exam.ExamViewModel
import com.ailearningos.app.ui.governance.GovernanceScreen
import com.ailearningos.app.ui.governance.GovernanceViewModel
import com.ailearningos.app.ui.home.HomeScreen
import com.ailearningos.app.ui.home.HomeViewModel
import com.ailearningos.app.ui.home.LearnViewModel
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.learning.LearningSprintScreen
import com.ailearningos.app.ui.learning.LearningSprintViewModel
import com.ailearningos.app.ui.learning.TextbookViewModel
import com.ailearningos.app.ui.learning.TextbookWorkbenchScreen
import com.ailearningos.app.ui.login.LoginScreen
import com.ailearningos.app.ui.login.LoginViewModel
import com.ailearningos.app.ui.narration.LectureViewModel
import com.ailearningos.app.ui.narration.NarratorDock
import com.ailearningos.app.ui.narration.NarratorScreen
import com.ailearningos.app.ui.progress.ProgressViewModel
import com.ailearningos.app.ui.review.ReviewScreen
import com.ailearningos.app.ui.review.ReviewViewModel
import com.ailearningos.app.ui.search.SearchScreen
import com.ailearningos.app.ui.search.SearchViewModel
import com.ailearningos.app.ui.session.SessionViewModel
import com.ailearningos.app.ui.settings.SettingsScreen
import com.ailearningos.app.ui.settings.SettingsViewModel
import com.ailearningos.app.ui.study.CourseScreen
import com.ailearningos.app.ui.study.CourseViewModel
import com.ailearningos.app.ui.study.StudyViewModel
import com.ailearningos.app.ui.theme.AiosColors
import com.ailearningos.app.ui.theme.AiosMotion
import com.ailearningos.app.ui.theme.paperGrain
import com.ailearningos.app.ui.voice.SpeechInputViewModel
import com.ailearningos.app.ui.voice.VoicePickerScreen
import com.ailearningos.app.ui.voice.VoiceScreen
import com.ailearningos.app.ui.voice.VoiceViewModel
import com.ailearningos.app.ui.workbench.WorkbenchScreen

/**
 * 应用外壳：三个标签——学习 / 工作台 / 我的。
 *
 * 信息架构按「打开 App 是来学习的」排：
 * - **学习**（首页）：搜索、二级菜单「我的课程 | 全部试卷」——课程排第一，全部试卷
 *   （自己的每一份卷 + 公共卷，每一卷都能学习/开考/语音陪练/回看报告）在子菜单里；
 * - **工作台**：先是一张功能菜单（考场 / 语音陪练 / 学习冲刺 / 教材工作台），再是今天学什么；
 * - **我的**：账号、服务器、更新、隐私与安全。
 * 底栏只留三个标签，其余都是子菜单——**收进子菜单不等于拿掉**：0.6.0 把旧「学习」页的
 * 试卷清单、语音入口做没了，工作台的入口又被任务清单挤到屏幕外（真机实测反馈「菜单被隐藏」）。
 *
 * 页面切换：标签之间淡入淡出并轻微上移；进入详情从右侧滑入，返回滑出（支持预测性返回）。
 */
enum class AiosTab(val route: String, val label: String, val icon: ImageVector) {
    Learn("home", "学习", AiosIcons.BookOpen),
    Workbench("workbench", "工作台", AiosIcons.Dashboard),
    Profile("profile", "我的", AiosIcons.Person),
}

internal val TAB_ROUTES: Set<String> = AiosTab.entries.map { it.route }.toSet()

const val LOGIN_ROUTE = "login"
const val EXAM_PAPER_ROUTE = "exam-paper/{paperId}"
const val EXAM_RESUME_ROUTE = "exam/{examId}"
const val REVIEW_ROUTE = "review/{examId}"
const val GOVERNANCE_ROUTE = "governance"
const val CREATE_COURSE_ROUTE = "create-course"
const val LEARNING_SPRINT_ROUTE = "learning-sprint"
const val TEXTBOOK_ROUTE = "textbook-workbench"
const val EXAM_CENTER_ROUTE = "exam-center"
const val SEARCH_ROUTE = "search?query={query}"
const val COURSE_ROUTE = "course/{paperId}"
const val VOICE_PICKER_ROUTE = "voice-picker"
const val VOICE_PAPER_ROUTE = "voice-paper/{paperId}"
const val VOICE_SESSION_ROUTE = "voice-session/{sessionId}"
const val NARRATOR_ROUTE = "narrator"

fun searchRoute(query: String?): String =
    if (query.isNullOrBlank()) "search" else "search?query=${Uri.encode(query)}"

@Composable
fun AiosApp(viewModelFactory: ViewModelProvider.Factory, narrator: Narrator) {
    CompositionLocalProvider(LocalNarrator provides narrator) {
        val navController = rememberNavController()
        val backStackEntry by navController.currentBackStackEntryAsState()
        val currentRoute = backStackEntry?.destination?.route
        val onTab = currentRoute in TAB_ROUTES
        val dark = isSystemInDarkTheme()
        val appContext = LocalContext.current

        val sessionViewModel: SessionViewModel = viewModel(factory = viewModelFactory)
        val homeViewModel: HomeViewModel = viewModel(factory = viewModelFactory)
        val settingsViewModel: SettingsViewModel = viewModel(factory = viewModelFactory)
        val loginViewModel: LoginViewModel = viewModel(factory = viewModelFactory)
        val settingsState by settingsViewModel.state.collectAsStateWithLifecycle()

        Box(
            Modifier
                .fillMaxSize()
                .background(MaterialTheme.colorScheme.background)
                .paperGrain(dark),
        ) {
            Scaffold(
                containerColor = Color.Transparent,
                bottomBar = {
                    Column(Modifier.navigationBarsPadding()) {
                        // 播放器页自己就是完整的控制面，不再叠一条迷你播放条
                        if (currentRoute != NARRATOR_ROUTE) {
                            NarratorDock(
                                onOpen = { navController.navigate(NARRATOR_ROUTE) { launchSingleTop = true } },
                            )
                        }
                        AnimatedVisibility(
                            visible = onTab,
                            enter = expandVertically(tween(220, easing = AiosMotion.Emphasized)) + fadeIn(tween(200)),
                            exit = shrinkVertically(tween(160, easing = AiosMotion.EmphasizedAccelerate)) + fadeOut(tween(120)),
                        ) {
                            AiosNavigationBar(currentRoute = currentRoute, onSelect = navController::navigateToTab)
                        }
                    }
                },
            ) { padding ->
                NavHost(
                    navController = navController,
                    startDestination = AiosTab.Learn.route,
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(padding),
                    enterTransition = {
                        if (targetState.destination.route in TAB_ROUTES) {
                            fadeIn(AiosMotion.page()) + slideInVertically(tween(320, easing = AiosMotion.Emphasized)) { it / 40 }
                        } else {
                            slideInHorizontally(tween(340, easing = AiosMotion.EmphasizedDecelerate)) { it } + fadeIn(tween(200))
                        }
                    },
                    exitTransition = {
                        if (initialState.destination.route in TAB_ROUTES) {
                            fadeOut(tween(90))
                        } else {
                            slideOutHorizontally(tween(260, easing = AiosMotion.EmphasizedAccelerate)) { -it / 8 } +
                                fadeOut(tween(200))
                        }
                    },
                    popEnterTransition = {
                        if (targetState.destination.route in TAB_ROUTES) {
                            fadeIn(tween(200))
                        } else {
                            slideInHorizontally(tween(300, easing = AiosMotion.EmphasizedDecelerate)) { -it / 8 } +
                                fadeIn(tween(220))
                        }
                    },
                    popExitTransition = {
                        slideOutHorizontally(tween(300, easing = AiosMotion.EmphasizedAccelerate)) { it } + fadeOut(tween(220))
                    },
                ) {
                    composable(AiosTab.Learn.route) {
                        HomeScreen(
                            learnViewModel = viewModel(factory = viewModelFactory),
                            speechViewModel = viewModel(factory = viewModelFactory),
                            lectureViewModel = viewModel(factory = viewModelFactory),
                            sessionViewModel = sessionViewModel,
                            // 只有 debug 包才需要先连服务器：正式包默认连官方服务器
                            firstLaunch = settingsState.effectiveBaseUrl == null && BuildConfig.ALLOW_INSECURE_HTTP,
                            onOpenLogin = { navController.navigate(LOGIN_ROUTE) },
                            onOpenCreateCourse = { navController.navigate(CREATE_COURSE_ROUTE) { launchSingleTop = true } },
                            onOpenSearch = { query -> navController.navigate(searchRoute(query)) { launchSingleTop = true } },
                            onOpenCourse = { paperId -> navController.navigate("course/$paperId") { launchSingleTop = true } },
                            onStartExam = { paperId ->
                                navController.navigate("exam-paper/$paperId") { launchSingleTop = true }
                            },
                            onStartVoice = { paperId ->
                                navController.navigate("voice-paper/$paperId") { launchSingleTop = true }
                            },
                            onOpenReview = { examId ->
                                navController.navigate("review/$examId") { launchSingleTop = true }
                            },
                            onResumeVoice = { sessionId ->
                                navController.navigate("voice-session/$sessionId") { launchSingleTop = true }
                            },
                            onOpenSettings = { navController.navigateToTab(AiosTab.Profile) },
                        )
                    }
                    composable(AiosTab.Workbench.route) {
                        WorkbenchScreen(
                            progressViewModel = viewModel(factory = viewModelFactory),
                            studyViewModel = viewModel(factory = viewModelFactory),
                            onOpenExamCenter = { navController.navigate(EXAM_CENTER_ROUTE) },
                            onResumeExam = { examId -> navController.navigate("exam/$examId") { launchSingleTop = true } },
                            onOpenVoicePicker = { navController.navigate(VOICE_PICKER_ROUTE) { launchSingleTop = true } },
                            onOpenLearningSprint = { navController.navigate(LEARNING_SPRINT_ROUTE) { launchSingleTop = true } },
                            onOpenTextbook = { navController.navigate(TEXTBOOK_ROUTE) { launchSingleTop = true } },
                            onOpenLearn = { navController.navigateToTab(AiosTab.Learn) },
                        )
                    }
                    composable(AiosTab.Profile.route) {
                        SettingsScreen(
                            settingsViewModel = settingsViewModel,
                            sessionViewModel = sessionViewModel,
                            homeViewModel = homeViewModel,
                            onOpenGovernance = { navController.navigate(GOVERNANCE_ROUTE) { launchSingleTop = true } },
                            onOpenLogin = { navController.navigate(LOGIN_ROUTE) },
                            onOpenUpdateUrl = { url ->
                                appContext.startActivity(
                                    Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply {
                                        addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                                    },
                                )
                            },
                        )
                    }
                    composable(CREATE_COURSE_ROUTE) {
                        CreateCourseScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            speechViewModel = viewModel(factory = viewModelFactory),
                            // 生成完成回到首页：用「弹回」而不是「切标签」——切标签会把被弹出的这一页
                            // 存起来并在回到首页时恢复，真机实测课程已生成、页面却还停在新建页
                            onDone = { navController.popBackStack(AiosTab.Learn.route, inclusive = false) },
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(COURSE_ROUTE) { entry ->
                        val paperId = entry.arguments?.getString("paperId") ?: return@composable
                        CourseScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            lectureViewModel = viewModel(factory = viewModelFactory),
                            paperId = paperId,
                            onStartExam = { navController.navigate("exam-paper/$paperId") { launchSingleTop = true } },
                            onStartVoice = { navController.navigate("voice-paper/$paperId") { launchSingleTop = true } },
                            onOpenReview = { examId -> navController.navigate("review/$examId") { launchSingleTop = true } },
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(
                        route = SEARCH_ROUTE,
                        arguments = listOf(navArgument("query") { type = NavType.StringType; defaultValue = "" }),
                    ) { entry ->
                        SearchScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            speechViewModel = viewModel(factory = viewModelFactory),
                            initialQuery = entry.arguments?.getString("query").orEmpty(),
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(TEXTBOOK_ROUTE) {
                        TextbookWorkbenchScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(LEARNING_SPRINT_ROUTE) {
                        LearningSprintScreen(viewModel = viewModel(factory = viewModelFactory))
                    }
                    composable(EXAM_CENTER_ROUTE) {
                        ExamCenterScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onStartPaper = { paperId ->
                                navController.navigate("exam-paper/$paperId") { launchSingleTop = true }
                            },
                            onResumeExam = { examId -> navController.navigate("exam/$examId") { launchSingleTop = true } },
                            onOpenReview = { examId -> navController.navigate("review/$examId") { launchSingleTop = true } },
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(VOICE_PICKER_ROUTE) {
                        VoicePickerScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onBack = { navController.popBackStack() },
                            onStartVoice = { paperId ->
                                navController.navigate("voice-paper/$paperId") { launchSingleTop = true }
                            },
                            onResumeVoice = { sessionId ->
                                navController.navigate("voice-session/$sessionId") { launchSingleTop = true }
                            },
                        )
                    }
                    composable(VOICE_PAPER_ROUTE) { entry ->
                        val paperId = entry.arguments?.getString("paperId") ?: return@composable
                        VoiceScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onBack = { navController.popBackStack() },
                            onOpenVoiceSession = { sessionId ->
                                navController.navigate("voice-session/$sessionId") { launchSingleTop = true }
                            },
                        )
                    }
                    composable(VOICE_SESSION_ROUTE) { entry ->
                        val sessionId = entry.arguments?.getString("sessionId") ?: return@composable
                        VoiceScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onBack = { navController.popBackStack() },
                            onOpenVoiceSession = { target ->
                                navController.navigate("voice-session/$target") { launchSingleTop = true }
                            },
                        )
                    }
                    composable(NARRATOR_ROUTE) {
                        NarratorScreen(onBack = { navController.popBackStack() })
                    }
                    composable(LOGIN_ROUTE) {
                        LoginScreen(
                            loginViewModel = loginViewModel,
                            onSuccess = {
                                sessionViewModel.refresh()
                                navController.popBackStack()
                            },
                            onClose = { navController.popBackStack() },
                        )
                    }
                    composable(EXAM_PAPER_ROUTE) {
                        ExamScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onOpenReview = { examId -> navController.navigateReviewFromExam(examId) },
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(EXAM_RESUME_ROUTE) {
                        ExamScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onOpenReview = { examId -> navController.navigateReviewFromExam(examId) },
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(REVIEW_ROUTE) {
                        ReviewScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            onBack = { navController.popBackStack() },
                        )
                    }
                    composable(GOVERNANCE_ROUTE) {
                        GovernanceScreen(
                            viewModel = viewModel(factory = viewModelFactory),
                            sessionViewModel = sessionViewModel,
                            onBack = { navController.popBackStack() },
                        )
                    }
                }
            }
        }
    }
}

private fun NavHostController.navigateToTab(tab: AiosTab) {
    navigate(tab.route) {
        popUpTo(graph.findStartDestination().id) { saveState = true }
        launchSingleTop = true
        restoreState = true
    }
}

/** 交卷后进审阅：清掉考场页（不能回退到已交卷的考场） */
private fun NavHostController.navigateReviewFromExam(examId: String) {
    navigate("review/$examId") {
        launchSingleTop = true
        popUpTo(AiosTab.Workbench.route)
    }
}

/** 底部标签栏：一张压在纸上的窄纸条，选中项有墨绿圆底并轻微弹一下 */
@Composable
internal fun AiosNavigationBar(currentRoute: String?, onSelect: (AiosTab) -> Unit) {
    Surface(
        color = AiosColors.paper.copy(alpha = 0.97f),
        shadowElevation = 0.dp,
        modifier = Modifier.fillMaxWidth(),
    ) {
        Column(Modifier.padding(horizontal = 16.dp)) {
            HorizontalDivider(
                color = AiosColors.border,
                thickness = 1.dp,
                modifier = Modifier.padding(horizontal = 8.dp),
            )
            Row(
                Modifier
                    .fillMaxWidth()
                    .padding(horizontal = 4.dp, vertical = 8.dp),
                horizontalArrangement = Arrangement.spacedBy(6.dp),
            ) {
                AiosTab.entries.forEach { tab ->
                    val selected = currentRoute == tab.route
                    val scale by animateFloatAsState(
                        targetValue = if (selected) 1.1f else 1f,
                        animationSpec = AiosMotion.bouncy(),
                        label = "tabIconScale",
                    )
                    val tint by animateColorAsState(
                        targetValue = if (selected) AiosColors.accentStrong else AiosColors.muted,
                        animationSpec = tween(200),
                        label = "tabTint",
                    )
                    val interaction = remember { MutableInteractionSource() }
                    Column(
                        modifier = Modifier
                            .weight(1f)
                            .clip(RoundedCornerShape(18.dp))
                            .clickable(interactionSource = interaction, indication = null) { onSelect(tab) }
                            .padding(vertical = 6.dp),
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Box(
                            Modifier
                                .size(46.dp)
                                .clip(CircleShape)
                                .background(if (selected) AiosColors.accentSoft else Color.Transparent),
                            contentAlignment = Alignment.Center,
                        ) {
                            Icon(
                                tab.icon,
                                contentDescription = null,
                                tint = tint,
                                modifier = Modifier
                                    .size(24.dp)
                                    .graphicsLayer {
                                        scaleX = scale
                                        scaleY = scale
                                    },
                            )
                        }
                        Spacer(Modifier.height(2.dp))
                        Text(tab.label, style = MaterialTheme.typography.labelMedium, color = tint)
                    }
                }
            }
        }
    }
}
