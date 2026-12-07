package com.ailearningos.app.ui.narration

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.model.CUSTOM_COURSE_TITLE_PREFIX
import com.ailearningos.app.narration.Narration
import com.ailearningos.app.narration.Narrator
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class LectureUiState(
    val loading: Boolean = false,
    /** 讲稿拿不到（网络等）时的一句话 */
    val error: String? = null,
    /** 这份试卷不是定制课程，没有讲稿 */
    val unavailable: Boolean = false,
) {
    val busy: Boolean get() = loading
}

/** 让 AI 讲师讲一门课：取讲稿 → 交给全局朗读器（页面关掉也继续讲） */
class LectureViewModel(
    private val exams: ExamGateway,
    private val narrator: Narrator,
) : ViewModel() {

    private val _state = MutableStateFlow(LectureUiState())
    val state: StateFlow<LectureUiState> = _state.asStateFlow()

    fun start(paperId: String) {
        if (_state.value.loading) return
        viewModelScope.launch {
            _state.value = LectureUiState(loading = true)
            try {
                val lecture = exams.paperLecture(paperId)
                if (lecture == null) {
                    _state.value = LectureUiState(unavailable = true)
                } else {
                    // 试卷标题带着「定制课程 · 」前缀（服务端用它认出旧课程）；给人看、给朗读器念的是去掉前缀的名字
                    val name = lecture.title.removePrefix(CUSTOM_COURSE_TITLE_PREFIX).ifBlank { lecture.title }
                    narrator.play(name, Narration.fromLecture(lecture), note = Narration.lectureSourceNote(lecture.source))
                    _state.value = LectureUiState()
                }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AppError) {
                _state.value = LectureUiState(error = cause.userMessage)
            } catch (_: Throwable) {
                _state.value = LectureUiState(error = AppError(AppErrorKind.UNEXPECTED).userMessage)
            }
        }
    }

    /** 开始讲之前先收掉上一次的提示 */
    fun clearNotice() {
        if (!_state.value.loading) _state.value = LectureUiState()
    }
}
