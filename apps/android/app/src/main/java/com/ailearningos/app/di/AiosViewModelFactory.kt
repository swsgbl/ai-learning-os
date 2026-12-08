package com.ailearningos.app.di

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.createSavedStateHandle
import androidx.lifecycle.viewmodel.CreationExtras
import com.ailearningos.app.ui.learning.LearningSprintViewModel
import com.ailearningos.app.ui.learning.TextbookViewModel
import com.ailearningos.app.ui.home.LearnViewModel
import com.ailearningos.app.ui.narration.LectureViewModel
import com.ailearningos.app.ui.study.CourseViewModel
import com.ailearningos.app.ui.voice.SpeechInputViewModel
import com.ailearningos.app.ui.progress.ProgressViewModel
import com.ailearningos.app.ui.create.CreateCourseViewModel
import com.ailearningos.app.ui.exam.ExamEntry
import com.ailearningos.app.ui.exam.ExamViewModel
import com.ailearningos.app.ui.governance.GovernanceViewModel
import com.ailearningos.app.ui.home.HomeViewModel
import com.ailearningos.app.ui.login.LoginViewModel
import com.ailearningos.app.ui.review.ReviewViewModel
import com.ailearningos.app.ui.search.SearchViewModel
import com.ailearningos.app.ui.session.SessionViewModel
import com.ailearningos.app.ui.settings.SettingsViewModel
import com.ailearningos.app.ui.study.StudyViewModel
import com.ailearningos.app.ui.voice.VoiceEntry
import com.ailearningos.app.ui.voice.VoicePickerViewModel
import com.ailearningos.app.ui.voice.VoiceViewModel

/**
 * 手工装配的 ViewModel 工厂（无 DI 框架）。
 * 路由参数（paperId/examId）经 SavedStateHandle 注入（M12-02）。
 */
class AiosViewModelFactory(
    private val container: AppContainer,
) : ViewModelProvider.Factory {

    @Suppress("UNCHECKED_CAST")
    override fun <T : ViewModel> create(modelClass: Class<T>, extras: CreationExtras): T {
        val handle = extras.createSavedStateHandle()
        return when {
            modelClass.isAssignableFrom(SessionViewModel::class.java) -> SessionViewModel(
                auth = container.authGateway,
                configurationBus = container.configurationBus,
            ) as T

            modelClass.isAssignableFrom(LoginViewModel::class.java) -> LoginViewModel(
                auth = container.authGateway,
                credentialVault = container.credentialVault,
            ) as T

            modelClass.isAssignableFrom(HomeViewModel::class.java) -> HomeViewModel(
                system = container.systemGateway,
            ) as T

            modelClass.isAssignableFrom(LearnViewModel::class.java) -> LearnViewModel(
                exam = container.examGateway,
                voiceResumeStore = container.voiceResumeStore,
                progress = container.courseProgressStore,
            ) as T

            modelClass.isAssignableFrom(CourseViewModel::class.java) -> CourseViewModel(
                exams = container.examGateway,
                progress = container.courseProgressStore,
            ) as T

            modelClass.isAssignableFrom(LectureViewModel::class.java) -> LectureViewModel(
                exams = container.examGateway,
                narrator = container.narrator,
            ) as T

            modelClass.isAssignableFrom(SpeechInputViewModel::class.java) -> SpeechInputViewModel(
                voice = container.voiceGateway,
                capture = container.audioCaptureEngine,
                narrator = container.narrator,
            ) as T

            modelClass.isAssignableFrom(ProgressViewModel::class.java) -> ProgressViewModel(
                system = container.systemGateway,
                exams = container.examGateway,
            ) as T

            modelClass.isAssignableFrom(CreateCourseViewModel::class.java) -> CreateCourseViewModel(
                system = container.systemGateway,
                progress = container.courseProgressStore,
            ) as T

            modelClass.isAssignableFrom(SettingsViewModel::class.java) -> SettingsViewModel(
                settingsStore = container.settingsStore,
                configurationBus = container.configurationBus,
                system = container.systemGateway,
                allowInsecureHttp = container.allowInsecureHttp,
            ) as T

            modelClass.isAssignableFrom(StudyViewModel::class.java) -> StudyViewModel(
                exam = container.examGateway,
                resumeStore = container.examResumeStore,
            ) as T

            modelClass.isAssignableFrom(LearningSprintViewModel::class.java) -> LearningSprintViewModel(
                learning = container.learningGateway,
            ) as T

            modelClass.isAssignableFrom(TextbookViewModel::class.java) -> TextbookViewModel(
                textbook = container.textbookGateway,
            ) as T

            modelClass.isAssignableFrom(ExamViewModel::class.java) -> ExamViewModel(
                exam = container.examGateway,
                resumeStore = container.examResumeStore,
                entry = examEntry(handle),
            ) as T

            modelClass.isAssignableFrom(ReviewViewModel::class.java) -> ReviewViewModel(
                exam = container.examGateway,
                examId = handle.get<String>(KEY_EXAM_ID).orEmpty(),
            ) as T

            modelClass.isAssignableFrom(VoicePickerViewModel::class.java) -> VoicePickerViewModel(
                voice = container.voiceGateway,
                exam = container.examGateway,
                resumeStore = container.voiceResumeStore,
            ) as T

            modelClass.isAssignableFrom(VoiceViewModel::class.java) -> VoiceViewModel(
                voice = container.voiceGateway,
                exam = container.examGateway,
                resumeStore = container.voiceResumeStore,
                capture = container.audioCaptureEngine,
                playback = container.audioPlaybackEngine,
                entry = voiceEntry(handle),
                narrator = container.narrator,
            ) as T

            modelClass.isAssignableFrom(SearchViewModel::class.java) -> SearchViewModel(
                search = container.searchGateway,
            ) as T

            modelClass.isAssignableFrom(GovernanceViewModel::class.java) -> GovernanceViewModel(
                governance = container.governanceGateway,
            ) as T

            else -> throw IllegalArgumentException("Unknown ViewModel: ${modelClass.name}")
        }
    }

    /** 考试页入口：恢复路由带 examId，开考路由带 paperId；二者缺一不可 */
    private fun examEntry(handle: SavedStateHandle): ExamEntry {
        val examId = handle.get<String>(KEY_EXAM_ID)
        val paperId = handle.get<String>(KEY_PAPER_ID)
        return when {
            !examId.isNullOrBlank() -> ExamEntry.Resume(examId)
            !paperId.isNullOrBlank() -> ExamEntry.Start(paperId)
            else -> throw IllegalArgumentException("ExamViewModel 需要 examId 或 paperId 路由参数")
        }
    }

    /** 语音页入口：会话恢复路由带 sessionId，按试卷开新带 paperId（没有独立语音标签，二者必居其一） */
    private fun voiceEntry(handle: SavedStateHandle): VoiceEntry {
        val sessionId = handle.get<String>(KEY_SESSION_ID)
        val paperId = handle.get<String>(KEY_PAPER_ID)
        return when {
            !sessionId.isNullOrBlank() -> VoiceEntry.Resume(sessionId)
            !paperId.isNullOrBlank() -> VoiceEntry.Start(paperId)
            else -> throw IllegalArgumentException("VoiceViewModel 需要 sessionId 或 paperId 路由参数")
        }
    }

    private companion object {
        const val KEY_EXAM_ID = "examId"
        const val KEY_PAPER_ID = "paperId"
        const val KEY_SESSION_ID = "sessionId"
    }
}
