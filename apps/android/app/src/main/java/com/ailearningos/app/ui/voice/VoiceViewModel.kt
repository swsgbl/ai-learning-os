package com.ailearningos.app.ui.voice

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.VoiceGateway
import com.ailearningos.app.data.asAppError
import com.ailearningos.app.data.local.VoiceResumeSlot
import com.ailearningos.app.data.local.VoiceResumeStore
import com.ailearningos.app.data.model.ExamSession
import com.ailearningos.app.data.model.VoiceIntentResult
import com.ailearningos.app.data.model.VoiceProviders
import com.ailearningos.app.data.model.VoiceQuestion
import com.ailearningos.app.data.model.VoiceReport
import com.ailearningos.app.data.model.VoiceResume
import com.ailearningos.app.data.model.VoiceSession
import com.ailearningos.app.voice.AudioCaptureEngine
import com.ailearningos.app.voice.AudioEngineException
import com.ailearningos.app.voice.AudioPlaybackEngine
import com.ailearningos.app.voice.StreamNotStartedException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

/** 语音页入口：按试卷开新、按会话恢复（语音融入课程与首页，不再有独立的语音标签页） */
sealed interface VoiceEntry {
    data class Start(val paperId: String) : VoiceEntry
    data class Resume(val sessionId: String) : VoiceEntry
}

/** 语音陪练进行中视图（服务端权威状态的镜像 + 客户端交互位） */
data class VoiceLive(
    val sessionId: String,
    val examId: String,
    val status: String,
    val questionIndex: Int,
    val questionTotal: Int,
    val question: VoiceQuestion?,
    val committedAnswer: String?,
    val restored: Boolean = false,
    val clarifiedQuestion: String? = null,
    val notice: String? = null,
    val busy: Boolean = false,
    val playing: Boolean = false,
    val paused: Boolean = false,
    val recording: Boolean = false,
    val transcribing: Boolean = false,
    val inputText: String = "",
    val micGranted: Boolean = false,
    val micNotice: String? = null,
    val error: String? = null,
    val ttsError: String? = null,
    /** 非空 = 考试已超时或已交卷（以服务端考试状态为准）：不能再作答，只能结束陪练看结果 */
    val examClosed: String? = null,
) {
    val isReportReady: Boolean get() = status == "REPORT_READY"
    val questionPosition: Int get() = questionIndex + 1
    val isAnnouncing: Boolean get() = status == "READING_QUESTION" || status == "READING_OPTIONS"

    /** 当前题没有选项（简答、论述等）：答案是一段话或一个词，不是「选项」——走服务端 /answers 按文本收 */
    val needsWrittenAnswer: Boolean get() = question?.options?.isEmpty() == true

    /** 现在能不能作答（选择题：口述或点选项；书面作答题：录音或输入文字后提交） */
    val acceptsAnswer: Boolean
        get() = examClosed == null && (
            status == "WAITING_ANSWER" || status == "CLARIFYING" || status == "ANSWER_COMMITTED"
        )

    /** 能不能按「选项」作答（点选，或口述「选 B」）——书面作答题没有选项 */
    val acceptsSpokenOption: Boolean get() = acceptsAnswer && !needsWrittenAnswer
}

/** 没有选项的题在读选项阶段播的一句说明（不发起空的合成请求——服务端对空文本直接拒绝） */
internal const val WRITTEN_ANSWER_ANNOUNCEMENT =
    "这道题需要自己作答。请点「录音」，说出你的答案，说完再点一次；也可以直接输入文字。识别结果会先显示出来，确认后再提交。"

/** 需要书面作答的题在作答区显示的说明 */
internal const val WRITTEN_ANSWER_HINT =
    "这道题没有选项。点「录音作答」说出你的答案，或直接输入文字；识别结果会先显示出来，点「提交作答」确认。"

/** 录音识别完、还没提交时的一句说明（识别可能有错，先让人看一眼） */
internal const val WRITTEN_ANSWER_DRAFT_NOTICE =
    "听到的是上面这句话。确认无误请点「提交作答」；不对可以重新录音，或直接修改文字。"

/** 录音里没有识别出任何字（没出声、太轻或识别失败）：如实说没听清，不摆出「听到的是上面这句话」 */
internal const val BLANK_TRANSCRIPT_NOTICE =
    "没有听清。请靠近麦克风再说一次，或直接输入文字。"

/** 考试已不能作答时的一句话；仍可作答返回 null */
internal fun examClosedMessage(session: ExamSession): String? = when {
    session.isActive -> null
    session.isExpired -> "考试时间已到，不能再作答。已提交的答案会照常判分，可结束陪练查看本次结果。"
    else -> "这场考试已交卷，不能再作答。可结束陪练查看本次结果。"
}

sealed interface VoiceUiState {
    data object Loading : VoiceUiState
    data class Unavailable(val message: String) : VoiceUiState
    data class Live(val value: VoiceLive) : VoiceUiState
    data class Report(val value: VoiceReport) : VoiceUiState
}

/** 播报失败提示的固定后半句（「语音流中断」等音频引擎文案里也带着它） */
internal const val ANNOUNCE_RETRY_HINT = "可点击重试，或直接点选项作答"
internal const val ANNOUNCE_FAILED_MESSAGE = "语音播报失败，$ANNOUNCE_RETRY_HINT"

/**
 * 播报失败时给用户看的一句话。音频引擎与 API 的失败都自带面向用户的文案——有就用它，
 * 用户才分得清是「网络没连上」「登录失效」还是「语音流中途断了」；其余未知异常用通用
 * 文案，绝不把异常文本原样透出。
 */
internal fun announceFailureMessage(cause: Throwable): String {
    val reason = when (cause) {
        is AudioEngineException -> cause.userMessage
        is AppError -> cause.userMessage
        else -> null
    } ?: return ANNOUNCE_FAILED_MESSAGE
    return if (reason.contains(ANNOUNCE_RETRY_HINT)) reason else "$reason；$ANNOUNCE_RETRY_HINT"
}

/**
 * 语音陪练状态机（M12-03）。服务端权威语义：
 * - 状态/题面/已提交答案全部来自服务端响应（commands/intents/resume），
 *   客户端不推演 FSM、不缓存答案、不虚构语音结果；
 * - 读题→读选项→倾听由「播报完成」驱动链式推进；播报失败停在当前状态
 *   并显示可重试错误，绝不静默推进；
 * - 409（如播报期提交）先向服务端对齐再提示；404 清本地恢复槽；
 * - 本地只保留 session_id/exam_id 恢复提示（[VoiceResumeStore]），
 *   进程重启后凭 resume 端点对齐；语音音频、transcript、判分绝不落本地。
 */
class VoiceViewModel(
    private val voice: VoiceGateway,
    private val exam: ExamGateway,
    private val resumeStore: VoiceResumeStore,
    private val capture: AudioCaptureEngine,
    private val playback: AudioPlaybackEngine,
    private val entry: VoiceEntry,
    /** AI 讲师：语音陪练开始前先让它停下来——两边共用一个播放引擎，不能同时出声 */
    private val narrator: Narrator? = null,
    private val clock: () -> Long = System::currentTimeMillis,
) : ViewModel() {

    private val _state = MutableStateFlow<VoiceUiState>(VoiceUiState.Loading)
    val state: StateFlow<VoiceUiState> = _state.asStateFlow()

    // ---------- 服务端权威状态镜像（只在成功响应后更新） ----------

    private var sessionId: String? = null
    private var examId: String? = null
    private var lastSession: VoiceSession? = null

    /** 已自动播报过的 (状态:题号)，防止 resume 对齐/命令自环重复开播 */
    private var announcedKey: String? = null

    /**
     * 麦克风权限记在 VM 上而不是只放在会话快照里：页面一进入就会读系统授权并写进来，
     * 那时会话往往还在加载（Live 还不存在），只写快照会丢——之后每次进入都录不了音
     * （模拟器实测：已授权后重新进入，点「录音作答」提示未授权且不弹系统弹窗）。
     */
    private var micGranted: Boolean = false

    private var beginJob: Job? = null
    private var commandJob: Job? = null
    private var playbackJob: Job? = null
    private var recordingJob: Job? = null

    init {
        begin()
    }

    /** 离开语音页：立即停掉在途播放。只取消协程不够——流式播放可能正阻塞在等下一个音频块
     *  （等它到达才让出），已写进轨道的音频也会继续播完。stop 只做内存写与断开连接，可在主线程调 */
    override fun onCleared() {
        stopPlayback()
        capture.cancel()
    }

    /**
     * 这一页不再可见（切到别的标签、退到后台）：停掉在途播放，收掉没结束的录音。
     * 底部标签切换只是把这一页存起来、不销毁，[onCleared] 不会来——不能让它在别的页面后面
     * 继续出声、继续开着麦克风。
     */
    fun leaveScreen() {
        stopPlayback()
        if (capture.isActive) {
            recordingJob?.cancel()
            capture.cancel()
            updateLive { it.copy(recording = false) }
        }
    }

    /** 进入/重试进入语音页（重入会取消在途 begin） */
    fun begin() {
        // 进入/重试语音陪练：AI 讲师如果还在讲就先暂停（由用户再决定要不要继续听）
        narrator?.pause()
        beginJob?.cancel()
        beginJob = viewModelScope.launch {
            _state.value = VoiceUiState.Loading
            try {
                when (val source = entry) {
                    is VoiceEntry.Start -> startOrResume(source.paperId)
                    is VoiceEntry.Resume -> resumeFrom(source.sessionId)
                }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AppError) {
                _state.value = VoiceUiState.Unavailable(cause.userMessage)
            } catch (_: Throwable) {
                _state.value = VoiceUiState.Unavailable(AppError(AppErrorKind.UNEXPECTED).userMessage)
            }
        }
    }

    // ---------- 进入流程 ----------
    /** 点击试卷开语音陪练：本地若有恢复槽先尝试续接（能恢复才续），否则开新 */
    private suspend fun startOrResume(paperId: String) {
        // 只续「这份试卷」上次的会话。槽位只有一个、记着最近一次陪练——不看是哪份卷就续，
        // 点 B 卷的「语音陪练」会把 A 卷没听完的题端上来（真机实测）。旧版本存的槽不带
        // paperId（null），认不出是哪份卷：同样不续，按点击的意图开新的。
        val slot = resumeStore.load()?.takeIf { it.paperId == paperId }
        if (slot != null) {
            when (tryResume(slot.sessionId)) {
                ResumeOutcome.Adopted -> return
                ResumeOutcome.Stale -> Unit // 槽已清理，按点击意图开新
                ResumeOutcome.Failed -> return // 网络等服务端失败：不盲目开新考（避免重复考试），如实报错
            }
        }
        openNew(paperId)
    }

    /** 从恢复卡进入：一切以服务端 resume 结果为准 */
    private suspend fun resumeFrom(targetSessionId: String) {
        when (tryResume(targetSessionId)) {
            ResumeOutcome.Adopted -> Unit
            ResumeOutcome.Stale -> _state.value = VoiceUiState.Unavailable("语音会话已收口或不存在，请从学习页重新开始")
            ResumeOutcome.Failed -> Unit
        }
    }

    private enum class ResumeOutcome { Adopted, Stale, Failed }

    private suspend fun tryResume(targetSessionId: String): ResumeOutcome = try {
        adoptResume(voice.resume(targetSessionId), restored = true)
        ResumeOutcome.Adopted
    } catch (cause: AppError) {
        when (cause.kind) {
            // 恢复提示失效（服务端已无此会话）或会话已终态（无可恢复状态）：清槽
            AppErrorKind.NOT_FOUND, AppErrorKind.CONFLICT -> {
                resumeStore.clear()
                ResumeOutcome.Stale
            }
            else -> {
                _state.value = VoiceUiState.Unavailable(cause.userMessage)
                ResumeOutcome.Failed
            }
        }
    }

    private suspend fun openNew(paperId: String) {
        // 语音会话必须挂在进行中的考试上：先开考（服务端权威），再建语音会话
        val examSession = exam.startExam(paperId)
        val session = voice.createSession(examSession.examId)
        resumeStore.save(
            VoiceResumeSlot(sessionId = session.sessionId, examId = session.examId, paperId = paperId),
        )
        adoptResume(voice.resume(session.sessionId), restored = false)
    }

    // ---------- 会话采纳（服务端快照 → UI 状态） ----------

    private suspend fun adoptResume(resumed: VoiceResume, restored: Boolean) {
        sessionId = resumed.session.sessionId
        examId = resumed.session.examId
        lastSession = resumed.session
        announcedKey = null
        _state.value = VoiceUiState.Live(
            VoiceLive(
                sessionId = resumed.session.sessionId,
                examId = resumed.session.examId,
                status = resumed.session.status,
                questionIndex = resumed.session.questionIndex,
                questionTotal = resumed.questionTotal,
                question = resumed.question,
                committedAnswer = resumed.committedAnswer,
                restored = restored,
                micGranted = micGranted,
            ),
        )
        if (restored) refreshExamClosure() // 续接的会话可能挂在早已超时/交卷的考试上
        maybeAutoAnnounce(clarifiedQuestion = null)
    }

    /**
     * 考试是否还能作答以服务端考试状态为准：语音会话状态不随考试超时或交卷改变，
     * 只看会话状态会把人留在一道已经不能作答的题上。查不到考试状态就不下结论。
     */
    private suspend fun refreshExamClosure() {
        val currentExamId = examId ?: return
        val examSession = try {
            exam.exam(currentExamId)
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (_: Throwable) {
            return
        }
        updateLive { it.copy(examClosed = examClosedMessage(examSession)) }
    }

    /**
     * 命令/意图成功后采纳新会话状态；新题或题面缺失时拉 resume 对齐题面。
     */
    private suspend fun adoptSessionAfterCommand(session: VoiceSession, clarifiedQuestion: String?) {
        val previous = lastSession
        lastSession = session
        val indexChanged = previous == null || previous.questionIndex != session.questionIndex
        updateLive {
            it.copy(
                status = session.status,
                questionIndex = session.questionIndex,
                clarifiedQuestion = clarifiedQuestion,
                // 换题后旧答案/澄清不再相关；同题覆盖提交保留旧值等 resume 刷新
                committedAnswer = if (indexChanged) null else it.committedAnswer,
                // 换题后输入框里没提交的草稿（上一题听到的话）不能带到下一题
                inputText = if (indexChanged) "" else it.inputText,
                notice = null,
                // 状态已经推进：上一段播报的失败不再成立（跳过播报后别一直挂着「播报失败」）
                ttsError = if (previous?.status == session.status) it.ttsError else null,
            )
        }
        if (session.isReportReady) {
            resumeStore.clear() // 终态收口：报告仍可按 sessionId 获取
        }
        if (!session.isReportReady && (indexChanged || currentLive()?.question == null)) {
            refreshQuestion()
        } else {
            maybeAutoAnnounce(clarifiedQuestion)
        }
    }

    /** 拉服务端恢复视图对齐题面/已提交答案/题数（只读幂等；失败保留旧题面不虚构） */
    private suspend fun refreshQuestion() {
        val currentSessionId = sessionId ?: return
        val resumed = try {
            voice.resume(currentSessionId)
        } catch (_: Throwable) {
            return
        }
        lastSession = resumed.session
        updateLive {
            it.copy(
                status = resumed.session.status,
                questionIndex = resumed.session.questionIndex,
                questionTotal = resumed.questionTotal,
                question = resumed.question,
                committedAnswer = resumed.committedAnswer,
            )
        }
        refreshExamClosure()
        maybeAutoAnnounce(clarifiedQuestion = null)
    }

    // ---------- 命令（UI 单命令在途；播报链推进绕过防重入） ----------

    fun sendCommand(type: String) {
        if (currentLive()?.busy == true) return
        commandJob?.cancel()
        commandJob = viewModelScope.launch {
            updateLive { it.copy(busy = true, error = null) }
            try {
                applyCommandDirect(type, questionId = null, answer = null, after = null)
            } finally {
                updateLive { it.copy(busy = false) }
            }
        }
    }

    /** 直接应用命令并采纳（无 UI 防重入门）：播报完成链与录音转写链复用 */
    private suspend fun applyCommandDirect(
        type: String,
        questionId: String?,
        answer: String?,
        after: (suspend () -> Unit)?,
    ) {
        val currentSessionId = sessionId ?: return
        try {
            val out = voice.command(currentSessionId, type, questionId, answer)
            adoptSessionAfterCommand(out.session, out.clarifiedQuestion)
            after?.invoke()
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (cause: AppError) {
            handleCommandFailure(currentSessionId, cause)
        } catch (_: Throwable) {
            updateLive { it.copy(error = AppError(AppErrorKind.UNEXPECTED).userMessage) }
        }
    }

    /** 命令失败：409 以服务端为准对齐后提示；404 清槽退出；其余如实提示可重试 */
    private suspend fun handleCommandFailure(currentSessionId: String, cause: AppError) {
        when (cause.kind) {
            AppErrorKind.CONFLICT -> {
                try {
                    val resumed = voice.resume(currentSessionId)
                    lastSession = resumed.session
                    updateLive {
                        it.copy(
                            status = resumed.session.status,
                            questionIndex = resumed.session.questionIndex,
                            questionTotal = resumed.questionTotal,
                            question = resumed.question,
                            committedAnswer = resumed.committedAnswer,
                            error = cause.userMessage,
                        )
                    }
                    refreshExamClosure() // 「考试已结束，不能再修改答案」这类 409 的原因在考试状态里
                } catch (_: Throwable) {
                    updateLive { it.copy(error = cause.userMessage) }
                }
            }
            AppErrorKind.NOT_FOUND -> {
                resumeStore.clear()
                _state.value = VoiceUiState.Unavailable(cause.userMessage)
            }
            else -> updateLive { it.copy(error = cause.userMessage) }
        }
    }

    // ---------- 播报（读题→读选项链由播放完成驱动；失败可重试不推进） ----------

    private fun maybeAutoAnnounce(clarifiedQuestion: String?) {
        val live = currentLive() ?: return
        if (live.paused || live.examClosed != null) return // 考试已结束：不再读一道不能作答的题
        if (clarifiedQuestion != null) {
            announce(clarifiedQuestion, expectedStatus = null, completionEvent = null)
            return
        }
        val key = "${live.status}:${live.questionIndex}"
        if (announcedKey == key) return
        val question = live.question ?: return
        when (live.status) {
            "READING_QUESTION" -> {
                announcedKey = key
                announce(question.stem, expectedStatus = "READING_QUESTION", completionEvent = "question_read")
            }
            "READING_OPTIONS" -> {
                announcedKey = key
                announceOptionsSegment(question)
            }
        }
    }

    /** 读选项段：有选项照常读；没有选项的题（简答等）改读一句说明，不发空的合成请求（服务端对空文本直接拒绝） */
    private fun announceOptionsSegment(question: VoiceQuestion) {
        val speech = optionsSpeech(question).ifEmpty { WRITTEN_ANSWER_ANNOUNCEMENT }
        announce(speech, expectedStatus = "READING_OPTIONS", completionEvent = "options_read")
    }

    private fun announce(text: String, expectedStatus: String?, completionEvent: String?) {
        playbackJob = viewModelScope.launch {
            updateLive { it.copy(playing = true, ttsError = null) }
            try {
                speak(text)
                updateLive { it.copy(playing = false) }
                if (completionEvent != null) {
                    val live = currentLive()
                    if (live != null && (expectedStatus == null || live.status == expectedStatus)) {
                        commandJob?.join() // 等在途 UI 命令收口，保证命令顺序
                        applyCommandDirect(completionEvent, questionId = null, answer = null, after = null)
                    }
                }
            } catch (cancellation: CancellationException) {
                updateLive { it.copy(playing = false) }
                throw cancellation
            } catch (cause: Throwable) {
                // TTS 合成或播放失败：如实显示具体原因（拿不到才用通用文案），不推进状态、不静默假装成功
                updateLive { it.copy(playing = false, ttsError = announceFailureMessage(cause)) }
            }
        }
    }

    /**
     * 朗读一段（流式优先，ADR-002「渐进播放」）：缺省走服务端 /synthesize/stream，
     * 攒够 2 s 即起播——tts 时延由服务端端点自动埋点权威记录，客户端零 trace。
     * 扬声器出声之前的任何流式失败（[StreamNotStartedException]）回落整段
     * synthesize → WAV（M12-03 原通道，权威错误由它给出；这条通道的 tts trace 保留）。
     * 出声之后的中断如实失败，不重播、不谎报完成。
     */
    private suspend fun speak(text: String) {
        try {
            playback.playStream(voice.openSpeechStream(text))
        } catch (_: StreamNotStartedException) {
            val started = clock()
            val wav = voice.synthesize(text)
            reportTraceBestEffort(stage = "tts", durationMillis = clock() - started)
            playback.play(wav)
        }
    }

    /** 重试播报 / 恢复后重播当前段 */
    fun retryAnnounce() {
        stopPlayback()
        val live = currentLive() ?: return
        val question = live.question
        when {
            live.clarifiedQuestion != null -> announce(live.clarifiedQuestion, expectedStatus = null, completionEvent = null)
            live.status == "READING_QUESTION" && question != null ->
                announce(question.stem, expectedStatus = "READING_QUESTION", completionEvent = "question_read")
            live.status == "READING_OPTIONS" && question != null -> announceOptionsSegment(question)
        }
    }

    fun pauseAnnounce() {
        stopPlayback()
        updateLive { it.copy(paused = true) }
        sendCommand("pause") // 服务端自环留审计；TTS 停播是客户端行为
    }

    fun resumeAnnounce() {
        updateLive { it.copy(paused = false) }
        if (currentLive()?.busy == true) return
        commandJob?.cancel()
        commandJob = viewModelScope.launch {
            updateLive { it.copy(busy = true) }
            try {
                applyCommandDirect("resume", questionId = null, answer = null, after = { announceCurrentSegment() })
            } finally {
                updateLive { it.copy(busy = false) }
            }
        }
    }

    fun bargeIn() {
        stopPlayback()
        sendCommand("barge_in")
    }

    private suspend fun announceCurrentSegment() {
        val live = currentLive() ?: return
        val question = live.question ?: return
        when (live.status) {
            "READING_QUESTION" -> announce(question.stem, expectedStatus = "READING_QUESTION", completionEvent = "question_read")
            "READING_OPTIONS" -> announceOptionsSegment(question)
        }
    }

    private fun stopPlayback() {
        playbackJob?.cancel()
        playback.stop()
        updateLive { it.copy(playing = false) }
    }

    private fun optionsSpeech(question: VoiceQuestion): String =
        question.options.joinToString(separator = "。") { "选项${it.key}，${it.text}" }

    // ---------- 作答（点选直提；文本/语音 transcript 统一走 intents） ----------

    fun chooseOption(key: String) {
        val live = currentLive() ?: return
        val question = live.question ?: return
        if (live.busy) return
        when {
            live.acceptsSpokenOption -> sendAnswerCommand(question.id, key)
            live.isAnnouncing -> updateLive { it.copy(notice = "正在播报本题，播报完成或打断后再作答") }
        }
    }

    private fun sendAnswerCommand(questionId: String, answer: String) {
        commandJob?.cancel()
        commandJob = viewModelScope.launch {
            updateLive { it.copy(busy = true, error = null) }
            try {
                applyCommandDirect("answer_proposed", questionId = questionId, answer = answer, after = null)
            } finally {
                updateLive { it.copy(busy = false) }
            }
        }
    }

    fun setInputText(value: String) = updateLive { it.copy(inputText = value) }

    /** 文本转写入口（可测试的 ASR 代理）与服务端转写结果共用路径 */
    fun submitTranscript() {
        val live = currentLive() ?: return
        val transcript = live.inputText.trim()
        // 文字/口述：选择题只认选项；书面作答题把整段文字当答案。考试已结束时都不能提交
        if (transcript.isEmpty() || live.busy || !live.acceptsAnswer) return
        commandJob?.cancel()
        commandJob = viewModelScope.launch {
            updateLive { it.copy(busy = true, error = null) }
            try {
                applyTranscript(transcript)
            } finally {
                updateLive { it.copy(busy = false) }
            }
        }
    }

    private suspend fun applyTranscript(transcript: String) {
        val currentSessionId = sessionId ?: return
        val live = currentLive()
        if (live != null && live.needsWrittenAnswer) {
            applyWrittenAnswer(currentSessionId, transcript)
            return
        }
        try {
            val out = voice.intent(currentSessionId, transcript)
            if (out.fsmApplied && out.session != null) {
                updateLive { it.copy(inputText = "") }
                adoptSessionAfterCommand(out.session, out.clarifiedQuestion)
            } else {
                // 服务端未应用（unknown/pause/resume）：如实反馈，不改状态
                updateLive { it.copy(notice = intentNotice(out)) }
            }
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (cause: AppError) {
            handleCommandFailure(currentSessionId, cause)
        } catch (_: Throwable) {
            updateLive { it.copy(error = AppError(AppErrorKind.UNEXPECTED).userMessage) }
        }
    }

    private fun intentNotice(out: VoiceIntentResult): String = when {
        out.intent == "unknown" -> "没有理解这句话，请换个说法或直接点选项作答"
        else -> "该语音指令请使用界面上的播放控制按钮"
    }

    /** 书面作答题：整段文字当答案交给服务端 /answers（与网页端同一条路）；服务端不收就把它说的原因告诉用户 */
    private suspend fun applyWrittenAnswer(currentSessionId: String, transcript: String) {
        try {
            val out = voice.submitAnswer(currentSessionId, transcript)
            if (out.accepted && out.session != null) {
                updateLive { it.copy(inputText = "", notice = null) }
                adoptSessionAfterCommand(out.session, out.clarifiedQuestion)
                // 服务端收下的就是这段文字：当场显示「已提交答案」，不等下一次恢复
                out.normalizedAnswer?.let { answer -> updateLive { it.copy(committedAnswer = answer) } }
            } else if (out.session != null) {
                // 服务端没收：以它返回的状态为准，把原因显示并读出来；草稿留着，方便修改后重提
                adoptSessionAfterCommand(out.session, out.clarifiedQuestion ?: "没有听清作答内容，请重新说或修改文字后再提交。")
            } else {
                updateLive { it.copy(notice = "没有听清作答内容，请重新说或修改文字后再提交") }
            }
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (cause: AppError) {
            handleCommandFailure(currentSessionId, cause)
        } catch (_: Throwable) {
            updateLive { it.copy(error = AppError(AppErrorKind.UNEXPECTED).userMessage) }
        }
    }

    // ---------- 录音（真实 ASR 代理：采集 WAV → 服务端转写 → intents） ----------

    fun setMicGranted(granted: Boolean) {
        micGranted = granted
        updateLive { it.copy(micGranted = granted) }
    }

    fun toggleRecording() {
        val live = currentLive() ?: return
        if (live.transcribing) return
        if (live.recording) {
            stopRecording()
            return
        }
        if (!live.micGranted) {
            updateLive { it.copy(micNotice = "未开启麦克风权限，请在系统弹窗中允许，或使用文字作答") }
            return
        }
        recordingJob?.cancel()
        recordingJob = viewModelScope.launch {
            try {
                capture.start()
                updateLive { it.copy(recording = true, micNotice = null, error = null) }
            } catch (cause: AudioEngineException) {
                updateLive { it.copy(recording = false, error = cause.userMessage) }
            } catch (_: Throwable) {
                updateLive { it.copy(recording = false, error = AppError(AppErrorKind.UNEXPECTED).userMessage) }
            }
        }
    }

    private fun stopRecording() {
        recordingJob?.cancel()
        recordingJob = viewModelScope.launch {
            updateLive { it.copy(recording = false, transcribing = true) }
            try {
                val wav = capture.stop()
                val started = clock()
                val transcription = voice.transcribe(wav)
                reportTraceBestEffort(stage = "asr", durationMillis = clock() - started)
                if (currentLive()?.needsWrittenAnswer == true) {
                    // 书面作答题：识别可能有错，先把听到的话放进输入框，等人确认后再提交（不直接记成答案）。
                    // 一个字都没识别出来时输入框保持原样，如实提示没听清（模拟器虚拟麦克风实测：静音转写为空）
                    val heard = transcription.text.trim()
                    updateLive {
                        if (heard.isEmpty()) {
                            it.copy(notice = BLANK_TRANSCRIPT_NOTICE)
                        } else {
                            it.copy(inputText = heard, notice = WRITTEN_ANSWER_DRAFT_NOTICE)
                        }
                    }
                } else {
                    applyTranscript(transcription.text)
                }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AudioEngineException) {
                updateLive { it.copy(error = cause.userMessage) }
            } catch (cause: AppError) {
                updateLive { it.copy(error = cause.userMessage) }
            } catch (_: Throwable) {
                updateLive { it.copy(error = AppError(AppErrorKind.UNEXPECTED).userMessage) }
            } finally {
                updateLive { it.copy(transcribing = false) }
            }
        }
    }

    // ---------- 全卷报告（REPORT_READY 后先提交判分再投影语音报告） ----------

    fun requestReport() {
        val live = currentLive() ?: return
        if (live.busy) return
        commandJob?.cancel()
        commandJob = viewModelScope.launch {
            updateLive { it.copy(busy = true, error = null) }
            try {
                // 报告的分数/错题来自服务端判分：先提交考试（幂等），再取语音播报投影
                exam.submit(live.examId)
                val report = voice.report(live.sessionId)
                resumeStore.clear()
                _state.value = VoiceUiState.Report(report)
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: Throwable) {
                updateLive { it.copy(error = cause.asAppError().userMessage) }
            } finally {
                updateLive { it.copy(busy = false) }
            }
        }
    }

    // ---------- 观测（客户端实测耗时；尽力而为不扰动业务） ----------

    private suspend fun reportTraceBestEffort(stage: String, durationMillis: Long) {
        if (durationMillis <= 0) return
        try {
            voice.reportTrace(
                stage = stage,
                durationMillis = durationMillis,
                sessionId = sessionId,
                examId = examId,
                questionId = currentLive()?.question?.id,
            )
        } catch (_: Throwable) {
            // 观测尽力而为：trace 失败绝不影响业务主流程（与服务端同款语义）
        }
    }

    // ---------- 一次性提示 ----------

    fun dismissRestored() = updateLive { it.copy(restored = false) }

    fun dismissNotice() = updateLive { it.copy(notice = null, micNotice = null) }

    fun dismissError() = updateLive { it.copy(error = null, ttsError = null) }

    // ---------- 内部 ----------

    private fun currentLive(): VoiceLive? = (_state.value as? VoiceUiState.Live)?.value

    private fun updateLive(transform: (VoiceLive) -> VoiceLive) {
        val current = _state.value
        if (current is VoiceUiState.Live) {
            _state.value = VoiceUiState.Live(transform(current.value))
        }
    }
}
