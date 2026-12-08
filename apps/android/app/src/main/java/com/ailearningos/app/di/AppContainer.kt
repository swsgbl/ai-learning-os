package com.ailearningos.app.di

import android.content.Context
import com.ailearningos.app.BuildConfig
import com.ailearningos.app.data.ApiConfigProvider
import com.ailearningos.app.data.ApiProvider
import com.ailearningos.app.data.AuthGateway
import com.ailearningos.app.data.AuthRepository
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.ExamRepository
import com.ailearningos.app.data.GovernanceGateway
import com.ailearningos.app.data.LearningGateway
import com.ailearningos.app.data.TextbookGateway
import com.ailearningos.app.data.TextbookRepository
import com.ailearningos.app.data.LearningRepository
import com.ailearningos.app.data.GovernanceRepository
import com.ailearningos.app.data.SearchGateway
import com.ailearningos.app.data.SearchRepository
import com.ailearningos.app.data.SessionTokenCache
import com.ailearningos.app.data.SystemGateway
import com.ailearningos.app.data.VoiceGateway
import com.ailearningos.app.data.VoiceRepository
import com.ailearningos.app.data.local.DataStoreExamResumeStore
import com.ailearningos.app.data.local.DataStoreSettingsStore
import com.ailearningos.app.data.local.TextbookFileStore
import com.ailearningos.app.data.local.PrefsCourseProgressStore
import com.ailearningos.app.data.local.DataStoreVoiceResumeStore
import com.ailearningos.app.data.local.ExamResumeStore
import com.ailearningos.app.data.local.KeystoreTokenStore
import com.ailearningos.app.data.local.CourseProgressStore
import com.ailearningos.app.data.local.CredentialVault
import com.ailearningos.app.data.local.KeystoreCredentialVault
import com.ailearningos.app.data.local.SettingsStore
import com.ailearningos.app.data.local.TokenStore
import com.ailearningos.app.data.local.VoiceResumeStore
import com.ailearningos.app.voice.AndroidWavCaptureEngine
import com.ailearningos.app.voice.AndroidWavPlaybackEngine
import com.ailearningos.app.voice.AudioCaptureEngine
import com.ailearningos.app.voice.AudioPlaybackEngine
import com.ailearningos.app.narration.AndroidAudioFocus
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.narration.NarratorServiceController
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob

/**
 * 手工依赖装配（M12-01 不引入 DI 框架）。
 * 不打任何日志：token、base URL、header 不进日志/崩溃信息。
 */
class AppContainer(context: Context) {

    /** M21 应用内自更新：私有缓存目录（updates/）等需要应用上下文 */
    val appContext: Context = context.applicationContext


    /** debug 构建放行 loopback/局域网 http；release 强制 https */
    val allowInsecureHttp: Boolean = BuildConfig.ALLOW_INSECURE_HTTP

    val configurationBus = ConfigurationBus()

    private val tokenStore: TokenStore = KeystoreTokenStore(context.applicationContext)

    val settingsStore: SettingsStore = DataStoreSettingsStore(context.applicationContext)

    /** M15-007 记住密码：Keystore 加密凭据保险库 */
    val credentialVault: CredentialVault = KeystoreCredentialVault(context.applicationContext)

    /** 断线恢复槽：本地只保存 exam_id（恢复提示），不保存答案/时间/判分 */
    val examResumeStore: ExamResumeStore = DataStoreExamResumeStore(context.applicationContext)

    /** 语音陪练恢复槽：本地只保存 session_id/exam_id，不保存音频/transcript/判分 */
    val voiceResumeStore: VoiceResumeStore = DataStoreVoiceResumeStore(context.applicationContext)

    /** 学习位置（上次打开的课程、读到第几章）：纯 UI 便利，不是真相源 */
    val courseProgressStore: CourseProgressStore = PrefsCourseProgressStore(context.applicationContext)

    private val tokenCache = SessionTokenCache(tokenStore)

    private val apiProvider = ApiProvider(
        config = ApiConfigProvider(settingsStore, allowInsecureHttp),
        tokenCache = tokenCache,
    )

    private val repository = AuthRepository(apiProvider, tokenCache)

    val authGateway: AuthGateway = repository

    val systemGateway: SystemGateway = repository

    val examGateway: ExamGateway = ExamRepository(apiProvider)

    val voiceGateway: VoiceGateway = VoiceRepository(apiProvider)

    /** 搜索链路：计划/执行/排序全部服务端权威，客户端只投影（M12-04） */
    val searchGateway: SearchGateway = SearchRepository(apiProvider)

    /** 治理链路：版本/快照/审计全部服务端权威，客户端只投影（M12-05） */
    val governanceGateway: GovernanceGateway = GovernanceRepository(apiProvider)

    /** 学习冲刺链路（M16-012）：合同/阶段/前后测全部服务端权威，客户端只投影 */
    val learningGateway: LearningGateway = LearningRepository(apiProvider)
    /** 教材缓存目录（files/textbooks/）：取回本机的教材在这里，离线可打开 */
    val textbookFileStore: TextbookFileStore = TextbookFileStore(java.io.File(context.applicationContext.filesDir, "textbooks"))

    /** 教材工作流（M20-001）：目录/书架/一键冲刺——服务端权威客户端投影 */
    val textbookGateway: TextbookGateway = TextbookRepository(apiProvider, textbookFileStore)

    /** 录音采集：16kHz/单声道 PCM16 WAV（授权由 UI 层先请求，拒绝则文本作答降级） */
    val audioCaptureEngine: AudioCaptureEngine = AndroidWavCaptureEngine()

    /** 播报播放：以服务端 WAV header 的采样率/声道为准 */
    val audioPlaybackEngine: AudioPlaybackEngine = AndroidWavPlaybackEngine()

    /** 应用级作用域：AI 讲师的朗读不跟着页面走 */
    private val appScope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)

    /**
     * AI 讲师（全局朗读器）：应用级单例，任何页面都能把内容交给它；退到后台、锁屏继续讲
     * （由前台媒体服务承接）。与语音陪练共用同一个播放引擎——两边不同时出声。
     */
    val narrator: Narrator = Narrator(
        voice = voiceGateway,
        playback = audioPlaybackEngine,
        focus = AndroidAudioFocus(appContext),
        service = NarratorServiceController(appContext),
        scope = appScope,
    )
}
