package com.ailearningos.app.data.local

import android.content.Context

/**
 * 本机学习位置（纯 UI 便利，不是真相源）：只存「上次打开的课程 id」和「每门课读到第几章」。
 * 不存任何学习内容、答案或成绩——那些都在服务端。
 */
interface CourseProgressStore {
    /** 上次打开的课程（试卷 id）；没有则 null */
    fun lastCourseId(): String?

    /** 某门课上次读到的章（从 0 开始）；没读过是 0 */
    fun chapterIndex(paperId: String): Int

    /** 记下「正在学这门课、读到这一章」 */
    fun save(paperId: String, chapterIndex: Int)
}

class PrefsCourseProgressStore(context: Context) : CourseProgressStore {
    private val prefs = context.applicationContext.getSharedPreferences(PREFS, Context.MODE_PRIVATE)

    override fun lastCourseId(): String? = prefs.getString(KEY_LAST_COURSE, null)

    override fun chapterIndex(paperId: String): Int = prefs.getInt(chapterKey(paperId), 0)

    override fun save(paperId: String, chapterIndex: Int) {
        prefs.edit()
            .putString(KEY_LAST_COURSE, paperId)
            .putInt(chapterKey(paperId), chapterIndex.coerceAtLeast(0))
            .apply()
    }

    private fun chapterKey(paperId: String) = "chapter_$paperId"

    private companion object {
        const val PREFS = "aios_course_progress"
        const val KEY_LAST_COURSE = "last_course_v1"
    }
}
