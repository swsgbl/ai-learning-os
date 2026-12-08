package com.ailearningos.app.ui.study

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.local.CourseProgressStore
import com.ailearningos.app.data.remote.CourseManageRequest
import com.ailearningos.app.data.remote.StudyViewDto
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** 「管理课程」里正在填的那一栏（null = 没在改，页面照常看课） */
sealed interface CourseEdit {
    data object Rename : CourseEdit
    data class Chapter(val chapterNo: Int) : CourseEdit
    data object Deepen : CourseEdit
    data object Extend : CourseEdit
    data object Optimize : CourseEdit
}

data class CourseUiState(
    val loading: Boolean = false,
    val view: StudyViewDto? = null,
    val error: String? = null,
    /** 正在读第几章（从 0 开始） */
    val chapterIndex: Int = 0,
    /** 正在改哪一栏；null = 没在改 */
    val edit: CourseEdit? = null,
    /** 正在提交的动作（AI 改稿可达数十秒，期间不能重复提交）；null = 空闲 */
    val saving: String? = null,
    /** 改好之后服务端给的一句回执 */
    val notice: String? = null,
    /** 改不动的原因（服务端如实给出；这时课程没有任何改动） */
    val saveError: String? = null,
) {
    val chapterCount: Int get() = view?.chapters?.size ?: 0
    val chapter get() = view?.chapters?.getOrNull(chapterIndex)
    val isLastChapter: Boolean get() = chapterCount > 0 && chapterIndex >= chapterCount - 1
    val progress: Float get() = if (chapterCount == 0) 0f else (chapterIndex + 1f) / chapterCount
}

/** 课程页：一门定制课程的章节、读到哪了（本机记位置）、「让 AI 讲师讲这门课」，以及随时改这门课 */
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

    /** 打开「管理课程」里的某一栏（改名 / 手改这一章 / 加深 / 续写 / 优化） */
    fun startEdit(edit: CourseEdit) {
        if (_state.value.view == null || _state.value.saving != null) return
        _state.update { it.copy(edit = edit, notice = null, saveError = null) }
    }

    /** 不改了，回到看课 */
    fun cancelEdit() {
        if (_state.value.saving != null) return
        _state.update { it.copy(edit = null, saveError = null) }
    }

    /**
     * 提交修改。成功后页面直接换成服务端返回的新课程；失败时课程没有任何改动，
     * 停在编辑栏里把原因说清楚（考试还没交卷 / 没有配置 AI / 网络问题）。
     */
    fun submit(request: CourseManageRequest) {
        val paperId = loadedPaperId ?: return
        val gateway = exams ?: return
        if (_state.value.view == null || _state.value.saving != null) return
        _state.update { it.copy(saving = request.action, notice = null, saveError = null) }
        viewModelScope.launch {
            val failure = try {
                val result = gateway.manageCourse(paperId, request)
                val chapterCount = result.study.chapters.size
                _state.update {
                    it.copy(
                        saving = null,
                        edit = null,
                        view = result.study,
                        error = null,
                        notice = result.summary,
                        chapterIndex = it.chapterIndex.coerceIn(0, (chapterCount - 1).coerceAtLeast(0)),
                    )
                }
                null
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AppError) {
                cause.userMessage
            } catch (_: Throwable) {
                AppError(AppErrorKind.UNEXPECTED).userMessage
            }
            if (failure != null) _state.update { it.copy(saving = null, saveError = failure) }
        }
    }

    fun clearNotice() {
        _state.update { it.copy(notice = null) }
    }
}
