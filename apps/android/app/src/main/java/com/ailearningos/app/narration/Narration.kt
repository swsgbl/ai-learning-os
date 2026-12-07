package com.ailearningos.app.narration

import com.ailearningos.app.data.remote.LectureDto

/** 朗读器播放的最大段落：再长的文本按句切开，每段一次合成（出声快、失败只重播一小段） */
const val NARRATION_MAX_PARAGRAPH = 160

/**
 * 把各种内容变成朗读器能播的条目列表（纯函数，JVM 单测锁定）。
 */
object Narration {

    /**
     * 讲稿来源的一句说明：没有接入 AI（或 AI 讲解失败）时讲稿是章节要点，如实告诉听的人，
     * 并指出在哪里配置 AI。AI 讲解的讲稿不加说明。
     */
    fun lectureSourceNote(source: String): String? = when (source) {
        "template" -> "这份讲稿由章节要点组织而成，没有经过 AI 讲解。在「我的 → AI 密钥」里配置后，可以生成完整的讲解。"
        "mixed" -> "部分章节由 AI 讲解，其余章节是章节要点（AI 讲解没有成功）。可以在「我的 → AI 密钥」里检查配置。"
        else -> null
    }

    /** 一段或多段现成的话 */
    fun of(title: String, heading: String, vararg paragraphs: String): List<NarrationItem> =
        listOf(NarrationItem(id = "text", heading = heading, paragraphs = paragraphs.filter { it.isNotBlank() }))

    /** 任意一段文本：先按换行分，再按句号/问号/感叹号切到不超过 [NARRATION_MAX_PARAGRAPH] */
    fun fromText(title: String, heading: String, text: String): List<NarrationItem> =
        of(title, heading, *splitForSpeech(text).toTypedArray())

    /** AI 讲师讲稿：开场 → 逐章（小结并进本章最后一段）→ 收尾；开场/收尾只有空白时不占一条 */
    fun fromLecture(lecture: LectureDto): List<NarrationItem> = buildList {
        lecture.intro.flatMap(::splitForSpeech).takeIf { it.isNotEmpty() }?.let {
            add(NarrationItem(id = "intro", heading = "开场", paragraphs = it))
        }
        lecture.sections.forEach { section ->
            val paragraphs = section.paragraphs.flatMap(::splitForSpeech) +
                (section.takeaway.takeIf { it.isNotBlank() }?.let { splitForSpeech("本章小结：$it") } ?: emptyList())
            add(NarrationItem(id = "chapter-${section.chapter_no}", heading = section.heading, paragraphs = paragraphs))
        }
        lecture.outro.flatMap(::splitForSpeech).takeIf { it.isNotEmpty() }?.let {
            add(NarrationItem(id = "outro", heading = "收尾", paragraphs = it))
        }
    }

    fun splitForSpeech(text: String): List<String> {
        val lines = text.split('\n', '\r').map(String::trim).filter(String::isNotEmpty)
        val out = mutableListOf<String>()
        for (line in lines) {
            if (line.length <= NARRATION_MAX_PARAGRAPH) {
                out.add(line)
                continue
            }
            // 在句末标点处切（标点留在句尾）；找不到标点的超长句按固定长度硬切
            val buffer = StringBuilder()
            for (sentence in SENTENCE_END.split(line).map(String::trim).filter(String::isNotEmpty)) {
                if (buffer.isNotEmpty() && buffer.length + sentence.length > NARRATION_MAX_PARAGRAPH) {
                    out.add(buffer.toString())
                    buffer.setLength(0)
                }
                buffer.append(sentence)
            }
            if (buffer.isNotEmpty()) out.add(buffer.toString())
        }
        // 一句里没有任何句末标点、自己就超过上限：按固定长度硬切，保证每段都不超过上限
        return out.flatMap { chunk ->
            if (chunk.length <= NARRATION_MAX_PARAGRAPH) {
                listOf(chunk)
            } else {
                chunk.chunked(NARRATION_MAX_PARAGRAPH)
            }
        }
    }

    private val SENTENCE_END = Regex("(?<=[。！？!?；;])")
}
