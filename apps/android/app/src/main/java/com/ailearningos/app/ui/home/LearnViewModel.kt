package com.ailearningos.app.ui.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.data.ExamGateway
import com.ailearningos.app.data.local.CourseProgressStore
import com.ailearningos.app.data.local.VoiceResumeStore
import com.ailearningos.app.data.local.VoiceResumeSlot
import com.ailearningos.app.data.remote.ExamHistoryItemDto
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.ui.common.ContentState
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

/** 首页「学习」的数据：我的课程在前，公共试卷在后；另有上次的语音陪练与上次打开的课程 */
data class LearnUiState(
    val papers: ContentState<List<PaperSummary>> = ContentState.Loading,
    /** 试卷 id → 该卷的考试历史（新→旧），用于课程卡上的最近成绩 */
    val examHistory: Map<String, List<ExamHistoryItemDto>> = emptyMap(),
    /** 上次没听完的语音陪练；没有则 null */
    val voiceResume: VoiceResumeSlot? = null,
    /** 上次打开的课程 id（首页把它排在最前，读到第 2 章以后标「继续学习」） */
    val lastCourseId: String? = null,
    /** 那门课上次读到的章（从 0 开始）：还在第 1 章时标的是「开始学习」 */
    val lastCourseChapter: Int = 0,
) {
    /** 我的定制课程（自有卷里不是课程的——导入卷等——不算，它们归考场） */
    val courses: List<PaperSummary>
        get() = (papers as? ContentState.Success)?.value?.filter { it.mine && it.isCustomCourse }.orEmpty()
    val publicPapers: List<PaperSummary>
        get() = (papers as? ContentState.Success)?.value?.filter { !it.mine }.orEmpty()

    /** 我的课程：上次在学的那门排第一 */
    val orderedCourses: List<PaperSummary>
        get() {
            val mine = courses
            val last = lastCourseId?.let { id -> mine.firstOrNull { it.id == id } } ?: return mine
            return listOf(last) + mine.filter { it.id != last.id }
        }

    fun latestScore(paperId: String): Int? = examHistory[paperId]?.firstNotNullOfOrNull { it.score }
}

class LearnViewModel(
    private val exam: ExamGateway,
    private val voiceResumeStore: VoiceResumeStore,
    private val progress: CourseProgressStore?,
) : ViewModel() {

    private val _state = MutableStateFlow(LearnUiState())
    val state: StateFlow<LearnUiState> = _state.asStateFlow()

    private var loadJob: kotlinx.coroutines.Job? = null

    init {
        refresh()
    }

    fun refresh() {
        loadJob?.cancel()
        loadJob = viewModelScope.launch {
            // 已经有列表时不清空：下拉刷新不该让课程闪没
            if (_state.value.let { it.papers !is ContentState.Success }) {
                _state.update { it.copy(papers = ContentState.Loading) }
            }
            val slot = try {
                voiceResumeStore.load()
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (_: Throwable) {
                null
            }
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
            // 考试历史是增强不是门槛：失败就当没有
            val history = try {
                exam.examHistory().groupBy { it.paper_id }.mapValues { (_, v) -> v.sortedByDescending { it.started_at } }
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (_: Throwable) {
                emptyMap()
            }
            _state.update {
                val last = progress?.lastCourseId()
                it.copy(
                    papers = papers,
                    examHistory = history,
                    voiceResume = slot,
                    lastCourseId = last,
                    lastCourseChapter = if (last == null) 0 else progress?.chapterIndex(last) ?: 0,
                )
            }
        }
    }

    /** 打开一门课时记一下，下次首页把它排在最前 */
    fun markOpened(paperId: String) {
        val chapter = progress?.let { it.save(paperId, it.chapterIndex(paperId)); it.chapterIndex(paperId) } ?: 0
        _state.update { it.copy(lastCourseId = paperId, lastCourseChapter = chapter) }
    }
}
