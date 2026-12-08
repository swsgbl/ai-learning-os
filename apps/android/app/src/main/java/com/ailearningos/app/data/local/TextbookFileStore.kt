package com.ailearningos.app.data.local

import java.io.File
import java.io.IOException
import java.util.Properties

/** 已缓存到本机的一本教材（`files/textbooks/<书名>.pdf`）。 */
data class LocalTextbook(
    val jobId: String,
    val sha256: String,
    val sizeBytes: Long,
    val title: String,
    val file: File,
)

/**
 * 教材在本机的缓存（纯文件操作，不依赖 Android API）。
 *
 * 布局：按书名命名的 `.pdf` 是下完的正式文件（阅读器标题栏显示的就是它）；
 * `<任务 id>.pdf.part` 是没下完的半成品，留着给下次续传；`<任务 id>.properties`
 * 记 sha256/大小/标题/文件名。认一本缓存要三样都对得上（记录、文件在、
 * 大小一致、sha256 与服务端一致）——服务端内容变了或文件被截断，就当没有，
 * 重新取回。
 */
class TextbookFileStore(private val directory: File) {

    init {
        directory.mkdirs()
    }

    fun find(jobId: String, sha256: String): LocalTextbook? {
        val meta = readMeta(jobId) ?: return null
        if (meta.sha256 != sha256 || !meta.file.isFile || meta.file.length() != meta.sizeBytes) {
            return null
        }
        return meta
    }

    fun stagingFile(jobId: String): File = File(directory, "${safe(jobId)}.pdf.part")

    /** 把下完的半成品转正（调用方先校验过 sha256）。 */
    @Throws(IOException::class)
    fun complete(jobId: String, sha256: String, title: String): LocalTextbook {
        val part = stagingFile(jobId)
        val target = bookFile(title, sha256)
        if (target.exists() && !target.delete()) {
            throw IOException("旧缓存删不掉")
        }
        if (!part.renameTo(target)) {
            throw IOException("教材落盘失败")
        }
        val local = LocalTextbook(jobId, sha256, target.length(), title, target)
        val props = Properties().apply {
            setProperty("sha256", sha256)
            setProperty("size", local.sizeBytes.toString())
            setProperty("title", title)
            setProperty("file", target.name)
        }
        metaFile(jobId).outputStream().use { props.store(it, null) }
        return local
    }

    /** 丢掉半成品（校验不过/服务器说内容变了）。 */
    fun discard(jobId: String) {
        stagingFile(jobId).delete()
    }

    fun remove(jobId: String) {
        discard(jobId)
        readMeta(jobId)?.file?.delete()
        metaFile(jobId).delete()
    }

    private fun readMeta(jobId: String): LocalTextbook? {
        val meta = metaFile(jobId)
        if (!meta.isFile) return null
        val props = Properties()
        meta.inputStream().use { props.load(it) }
        val sha256 = props.getProperty("sha256").orEmpty()
        val size = props.getProperty("size")?.toLongOrNull() ?: return null
        val name = props.getProperty("file") ?: return null
        return LocalTextbook(jobId, sha256, size, props.getProperty("title").orEmpty(), File(directory, name))
    }

    /**
     * 正式文件按书名命名；同名文件已经被另一本书（内容不同）占用时，
     * 带上内容摘要前缀区分——不覆盖别人的缓存。
     */
    private fun bookFile(title: String, sha256: String): File {
        val base = bookFileName(title)
        val plain = File(directory, "$base.pdf")
        return if (plain.exists()) File(directory, "$base.${sha256.take(8)}.pdf") else plain
    }

    internal fun metaFile(jobId: String): File = File(directory, "${safe(jobId)}.properties")

    /** 任务 id 直接当文件名用——只认服务端生成的形态，杜绝路径穿越。 */
    private fun safe(jobId: String): String {
        require(SAFE_ID.matches(jobId)) { "非法的教材任务 id" }
        return jobId
    }

    private companion object {
        val SAFE_ID = Regex("[A-Za-z0-9_-]{1,64}")
    }
}

private val UNSAFE_NAME = Regex("[\\\\/:*?\"<>|\\u0000-\\u001f]")
private val PDF_SUFFIX = Regex("\\.pdf$", RegexOption.IGNORE_CASE)

/** 书名 → 文件名主干：去掉路径分隔符、引号与控制字符和重复的 .pdf；空书名退回「教材」。 */
internal fun bookFileName(title: String): String =
    title.replace(UNSAFE_NAME, "").trim().replace(PDF_SUFFIX, "").trim().take(80).trim().ifEmpty { "教材" }
