package com.ailearningos.app.ui.voice

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.VoiceGateway
import com.ailearningos.app.narration.Narrator
import com.ailearningos.app.voice.AudioCaptureEngine
import com.ailearningos.app.voice.AudioEngineException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

enum class SpeechInputStatus { Idle, Recording, Transcribing }

data class SpeechInputState(
    val status: SpeechInputStatus = SpeechInputStatus.Idle,
    val micGranted: Boolean = false,
    /** 录音/识别失败或没听清时的一句话（已脱敏） */
    val notice: String? = null,
) {
    val busy: Boolean get() = status != SpeechInputStatus.Idle
}

internal const val SPEECH_NOTHING_HEARD = "没有听清，请靠近麦克风再说一次，或直接输入文字。"

/**
 * 「说一句话填进输入框」：搜索框、学习目标这类短文本的语音输入。
 *
 * 与语音陪练的录音互不相关但共用采集引擎：同一时间只能有一个在录。
 * 识别结果经 [results] 交给页面（页面决定填到哪里）；页面离开时 [cancel] 会收掉录音——
 * 只取消协程不够，麦克风会一直开着。
 */
class SpeechInputViewModel(
    private val voice: VoiceGateway,
    private val capture: AudioCaptureEngine,
    /** AI 讲师：开口说话前先让它停下来——不该录进它自己的声音 */
    private val narrator: Narrator? = null,
    private val clock: () -> Long = System::currentTimeMillis,
) : ViewModel() {

    private val _state = MutableStateFlow(SpeechInputState())
    val state: StateFlow<SpeechInputState> = _state.asStateFlow()

    private val _results = MutableSharedFlow<String>(extraBufferCapacity = 1)
    val results: SharedFlow<String> = _results

    /** trace 上报失败不影响业务 */
    var onTranscribed: ((durationMillis: Long) -> Unit)? = null

    private var recordJob: Job? = null

    fun setMicGranted(granted: Boolean) {
        _state.update { it.copy(micGranted = granted) }
    }

    fun clearNotice() {
        _state.update { it.copy(notice = null) }
    }

    /** 点一下开始录，再点一下结束并识别；没授权时页面先去申请 */
    fun toggle() {
        val current = _state.value
        when (current.status) {
            SpeechInputStatus.Recording -> stopAndTranscribe()
            SpeechInputStatus.Transcribing -> Unit
            SpeechInputStatus.Idle -> if (current.micGranted) start() else _state.update { it.copy(notice = "未开启麦克风权限，请在系统弹窗中允许，或直接输入文字") }
        }
    }

    private fun start() {
        recordJob?.cancel()
        narrator?.pause()
        recordJob = viewModelScope.launch {
            try {
                capture.start()
                _state.update { it.copy(status = SpeechInputStatus.Recording, notice = null) }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AudioEngineException) {
                _state.update { it.copy(status = SpeechInputStatus.Idle, notice = cause.userMessage) }
            } catch (_: Throwable) {
                _state.update { it.copy(status = SpeechInputStatus.Idle, notice = AppError(AppErrorKind.UNEXPECTED).userMessage) }
            }
        }
    }

    private fun stopAndTranscribe() {
        recordJob?.cancel()
        recordJob = viewModelScope.launch {
            _state.update { it.copy(status = SpeechInputStatus.Transcribing) }
            try {
                val wav = capture.stop()
                val started = clock()
                val heard = voice.transcribe(wav).text.trim()
                onTranscribed?.invoke(clock() - started)
                if (heard.isEmpty()) {
                    // 没出声或太轻：如实说没听清，不往输入框里填空字符串
                    _state.update { it.copy(notice = SPEECH_NOTHING_HEARD) }
                } else {
                    _results.emit(heard)
                }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AudioEngineException) {
                _state.update { it.copy(notice = cause.userMessage) }
            } catch (cause: AppError) {
                _state.update { it.copy(notice = cause.userMessage) }
            } catch (_: Throwable) {
                _state.update { it.copy(notice = AppError(AppErrorKind.UNEXPECTED).userMessage) }
            } finally {
                _state.update { it.copy(status = SpeechInputStatus.Idle) }
            }
        }
    }

    /** 页面离开：还没结束的录音直接作废（不识别、不填），并把麦克风还回去 */
    fun cancel() {
        recordJob?.cancel()
        releaseCapture()
        _state.update { it.copy(status = SpeechInputStatus.Idle) }
    }

    override fun onCleared() {
        recordJob?.cancel()
        releaseCapture()
    }

    /** 没在录就不去碰引擎（与真实现的语义一致：没在录音时 cancel 什么都不做） */
    private fun releaseCapture() {
        if (capture.isActive) capture.cancel()
    }
}
