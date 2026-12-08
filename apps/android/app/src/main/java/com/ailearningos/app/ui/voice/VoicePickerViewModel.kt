package com.ailearningos.app.ui.voice

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.VoiceGateway
import com.ailearningos.app.data.local.VoiceResumeStore
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.data.model.VoiceProviders
import com.ailearningos.app.data.local.VoiceResumeSlot
import com.ailearningos.app.ui.common.ContentState
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class VoicePickerUiState(
    /** 语音链路概要（听写/播报走哪家）；null = 还没拿到 */
    val providers: VoiceProviders? = null,
    val providersLoading: Boolean = true,
    /** 链路概要拿不到时的如实说明（不影响选卷——能不能用要进了会话才知道） */
    val providersError: String? = null,
    /** 上次没听完的语音陪练；没有则 null */
    val resumeSlot: VoiceResumeSlot? = null,
    val papers: ContentState<List<PaperSummary>> = ContentState.Loading,
)

/**
 * 语音陪练的选卷页（工作台 → 语音陪练）。以前语音是底栏单独一个标签，改版后入口被拿掉了；
 * 现在它是工作台里的一个子菜单：先看语音链路与上次进度，再从全部试卷里挑一份开始。
 */
class VoicePickerViewModel(
    private val voice: VoiceGateway,
    private val exam: ExamGateway,
    private val resumeStore: VoiceResumeStore,
) : ViewModel() {

    private val _state = MutableStateFlow(VoicePickerUiState())
    val state: StateFlow<VoicePickerUiState> = _state.asStateFlow()

    init {
        refresh()
    }

    fun refresh() {
        loadProviders()
        loadPapers()
    }

    fun retryProviders() = loadProviders()

    private fun loadProviders() {
        viewModelScope.launch {
            _state.update { it.copy(providersLoading = true) }
            // 恢复槽读不出来不算错：它只是提示，会话能不能续以服务端为准
            val slot = try {
                resumeStore.load()
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (_: Throwable) {
                null
            }
            try {
                val providers = voice.providers()
                _state.update {
                    it.copy(providers = providers, providersError = null, providersLoading = false, resumeSlot = slot)
                }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: Throwable) {
                _state.update {
                    it.copy(
                        providersError = (cause as? AppError)?.userMessage
                            ?: AppError(AppErrorKind.UNEXPECTED).userMessage,
                        providersLoading = false,
                        resumeSlot = slot,
                    )
                }
            }
        }
    }

    private fun loadPapers() {
        viewModelScope.launch {
            _state.update { it.copy(papers = ContentState.Loading) }
            val papers = try {
                exam.papers().let { list ->
                    if (list.isEmpty()) ContentState.Empty else ContentState.Success(list)
                }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AppError) {
                ContentState.Error(cause.userMessage)
            } catch (_: Throwable) {
                ContentState.Error(AppError(AppErrorKind.UNEXPECTED).userMessage)
            }
            _state.update { it.copy(papers = papers) }
        }
    }
}
