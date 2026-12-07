package com.ailearningos.app.testutil

import com.ailearningos.app.data.local.CourseProgressStore
import com.ailearningos.app.data.model.PaperSummary
import com.ailearningos.app.data.remote.ExamHistoryItemDto
import com.ailearningos.app.data.remote.LectureDto
import com.ailearningos.app.data.remote.LectureSectionDto
import com.ailearningos.app.data.remote.StudyChapterDto
import com.ailearningos.app.data.remote.StudyViewDto
import com.ailearningos.app.narration.AudioFocus
import com.ailearningos.app.narration.NarratorServiceBridge
import com.ailearningos.app.voice.AudioPlaybackEngine
import com.ailearningos.app.voice.PcmStreamSource
import kotlinx.coroutines.CompletableDeferred

/**
 * 播放挂起到测试放行为止：真引擎是「写完 ≠ 播完」，这里用一道闸门模拟播放时长——
 * 测试调 [finishCurrent] 就是「这一段播完了」。
 */
class GatedPlaybackEngine : AudioPlaybackEngine {

    private val gates = ArrayDeque<CompletableDeferred<Unit>>()

    /** playStream 按调用顺序出队抛出的异常；队列空了就正常播放 */
    val streamFailures = ArrayDeque<Exception>()

    val played = mutableListOf<ByteArray>()

    var stopCalls = 0
        private set

    /** 正在播的那一段的闸门（拿来模拟「旧循环等的那一段」） */
    val currentGate: CompletableDeferred<Unit> get() = gates.first()

    val speaking: Boolean get() = gates.isNotEmpty()

    override suspend fun playStream(source: PcmStreamSource) {
        streamFailures.removeFirstOrNull()?.let { throw it }
        val gate = CompletableDeferred<Unit>()
        gates.addLast(gate)
        try {
            gate.await()
        } finally {
            // 被取消（暂停/停止）的这段不算在播：别让后面的「放行」错放到它身上
            gates.remove(gate)
        }
    }

    override suspend fun play(wav: ByteArray) {
        played.add(wav)
    }

    override fun stop() {
        stopCalls++
    }

    /** 让当前这一段播完 */
    fun finishCurrent() {
        gates.removeFirstOrNull()?.complete(Unit)
    }
}

class FakeAudioFocus(var granted: Boolean = true) : AudioFocus {

    var requests = 0
        private set

    var abandons = 0
        private set

    var held = false
        private set

    private var onLoss: ((Boolean) -> Unit)? = null

    override fun request(onLoss: (transient: Boolean) -> Unit): Boolean {
        this.onLoss = onLoss
        requests++
        held = granted
        return granted
    }

    override fun abandon() {
        abandons++
        held = false
        onLoss = null
    }

    /** 别的应用要出声了（transient = 临时的，如来电） */
    fun lose(transient: Boolean = false) {
        onLoss?.invoke(transient)
    }
}

class FakeNarratorServiceBridge : NarratorServiceBridge {

    var runningCalls = 0
        private set

    var stopCalls = 0
        private set

    override fun ensureRunning() {
        runningCalls++
    }

    override fun stop() {
        stopCalls++
    }
}

/** 本机学习位置（内存版）：上次打开的课程 + 每门课读到第几章 */
class FakeCourseProgressStore : CourseProgressStore {

    val chapters = mutableMapOf<String, Int>()
    var last: String? = null
    var saves = 0
        private set

    override fun lastCourseId(): String? = last

    override fun chapterIndex(paperId: String): Int = chapters[paperId] ?: 0

    override fun save(paperId: String, chapterIndex: Int) {
        last = paperId
        chapters[paperId] = chapterIndex
        saves++
    }
}

// ---------- 改版 / AI 讲师 fixtures（显式假值） ----------

fun lectureFixture(
    paperId: String = "functions-basics",
    title: String = "函数与导数基础",
    intro: List<String> = listOf("欢迎。"),
    outro: List<String> = listOf("到这里结束。"),
    sections: List<LectureSectionDto> = listOf(
        LectureSectionDto(chapter_no = 1, heading = "第一章", paragraphs = listOf("导数是什么。", "它衡量变化。"), takeaway = "导数是变化率"),
        LectureSectionDto(chapter_no = 2, heading = "第二章", paragraphs = listOf("练习。"), takeaway = "", source = "llm"),
    ),
) = LectureDto(
    paper_id = paperId,
    title = title,
    goal = "学会求导",
    source = "mixed",
    intro = intro,
    sections = sections,
    outro = outro,
)

fun studyViewFixture(paperId: String = "functions-basics", chapters: Int = 3) = StudyViewDto(
    paper_id = paperId,
    paper_title = "函数与导数基础",
    goal = "学会求导",
    chapter_count = chapters,
    chapters = (1..chapters).map {
        StudyChapterDto(chapter_no = it, title = "第${it}章标题", objectives = "目标$it", assessment_stem = "题干$it")
    },
)

fun examHistoryItemFixture(examId: String, paperId: String, score: Int?, startedAt: String) = ExamHistoryItemDto(
    exam_id = examId,
    paper_id = paperId,
    paper_title = "函数与导数基础",
    mode = "exam",
    status = "submitted",
    started_at = startedAt,
    score = score,
)

/** 我的定制课程（mine = true） */
fun ownCourseFixture(id: String, title: String) = PaperSummary(
    id = id,
    title = title,
    subtitle = "定制课程",
    source = "AI Learning OS",
    university = null,
    year = 2026,
    subject = "math",
    difficulty = "core",
    durationMinutes = 10,
    tags = emptyList(),
    originUrl = null,
    mine = true,
    isCourse = true,
)
