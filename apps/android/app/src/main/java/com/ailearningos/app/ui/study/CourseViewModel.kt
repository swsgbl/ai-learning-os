package com.ailearningos.app.ui.study

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.local.CourseProgressStore
import com.ailearningos.app.data.remote.StudyViewDto
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class CourseUiState(
    val loading: Boolean = false,
    val view: StudyViewDto? = null,
    val error: String? = null,
    /** 正在读第几章（从 0 开始） */
    val chapterIndex: Int = 0,
) {
    val chapterCount: Int get() = view?.chapters?.size ?: 0
    val chapter get() = view?.chapters?.getOrNull(chapterIndex)
    val isLastChapter: Boolean get() = chapterCount > 0 && chapterIndex >= chapterCount - 1
    val progress: Float get() = if (chapterCount == 0) 0f else (chapterIndex + 1f) / chapterCount
}

/** 课程页：一门定制课程的章节、读到哪了（本机记位置），以及「让 AI 讲师讲这门课」 */
class CourseViewModel(
    private val exams: ExamGateway?,
    private val progress: CourseProgressStore? = null,
) : ViewModel() {

    private val _state = MutableStateFlow(CourseUiState())
    val state: StateFlow<CourseUiState> = _state.asStateFlow()

    private var loadedPaperId: String? = null

    fun load(paperId: String) {
        if (loadedPaperId == paperId) return
        loadedPaperId = paperId
        _state.value = CourseUiState(loading = true, chapterIndex = progress?.chapterIndex(paperId) ?: 0)
        viewModelScope.launch {
            val result = try {
                exams?.paperStudy(paperId)
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (_: Throwable) {
                null
            }
            val chapterCount = result?.chapters?.size ?: 0
            _state.update {
                it.copy(
                    loading = false,
                    view = result,
                    error = if (result == null) "这门课暂时打不开（不是定制课程，或网络有问题）" else null,
                    // 课程重新生成后章数可能变少：别停在越界的那一章
                    chapterIndex = it.chapterIndex.coerceIn(0, (chapterCount - 1).coerceAtLeast(0)),
                )
            }
        }
    }

    fun goTo(index: Int) {
        val count = _state.value.chapterCount
        if (count == 0) return
        val target = index.coerceIn(0, count - 1)
        if (target == _state.value.chapterIndex) return
        _state.update { it.copy(chapterIndex = target) }
        loadedPaperId?.let { progress?.save(it, target) }
    }

    fun next() = goTo(_state.value.chapterIndex + 1)

    fun previous() = goTo(_state.value.chapterIndex - 1)

    /** 打不开时页面上的「重试」：再请求一次同一门课 */
    fun retry() {
        val paperId = loadedPaperId ?: return
        loadedPaperId = null
        load(paperId)
    }
}
