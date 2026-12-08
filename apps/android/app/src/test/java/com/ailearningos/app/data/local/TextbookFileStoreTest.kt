package com.ailearningos.app.data.local

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File

/** 教材在本机的缓存：下完才转正、按书名命名，认缓存要 sha256 与大小都对得上 */
class TextbookFileStoreTest {

    @get:Rule
    val folder = TemporaryFolder()

    private fun store() = TextbookFileStore(File(folder.root, "textbooks"))

    private fun sha() = "a".repeat(64)

    private fun localFile(store: TextbookFileStore, jobId: String, sha256: String = sha()): File =
        store.find(jobId, sha256)!!.file

    @Test
    fun `a completed download is named after the book and found by matching sha256`() {
        val store = store()
        store.stagingFile("ij_1").writeBytes(byteArrayOf(1, 2, 3))

        val local = store.complete("ij_1", sha(), "数学 一年级")

        assertEquals(File(folder.root, "textbooks/数学 一年级.pdf"), local.file) // 阅读器标题栏显示书名
        assertArrayEquals(byteArrayOf(1, 2, 3), local.file.readBytes())
        assertEquals(3L, local.sizeBytes)
        assertEquals("数学 一年级", local.title)
        assertEquals(local, store.find("ij_1", sha()))
        assertNull(store.find("ij_1", "b".repeat(64))) // 服务端内容变了：不认
    }

    @Test
    fun `a truncated cache file is not trusted`() {
        val store = store()
        store.stagingFile("ij_1").writeBytes(byteArrayOf(1, 2, 3))
        store.complete("ij_1", sha(), "书")
        localFile(store, "ij_1").writeBytes(byteArrayOf(1))

        assertNull(store.find("ij_1", sha()))
    }

    @Test
    fun `a sidecar that does not record a file name is not trusted`() {
        val store = store()
        store.stagingFile("ij_1").writeBytes(byteArrayOf(1, 2, 3))
        store.complete("ij_1", sha(), "书")
        store.metaFile("ij_1").writeText("sha256=${sha()}\nsize=3\ntitle=书\n")

        assertNull(store.find("ij_1", sha()))
    }

    @Test
    fun `two different books with the same title keep separate files`() {
        val store = store()
        val other = "c".repeat(64)
        store.stagingFile("ij_1").writeBytes(byteArrayOf(1))
        store.stagingFile("ij_2").writeBytes(byteArrayOf(2))
        val first = store.complete("ij_1", sha(), "数学")
        val second = store.complete("ij_2", other, "数学")

        assertNotEquals(first.file, second.file)
        assertEquals("数学.pdf", first.file.name)
        assertEquals("数学.${other.take(8)}.pdf", second.file.name)
        assertArrayEquals(byteArrayOf(2), localFile(store, "ij_2", other).readBytes())
        store.remove("ij_1")
        assertArrayEquals(byteArrayOf(2), localFile(store, "ij_2", other).readBytes()) // 删一本不碰另一本
    }

    @Test
    fun `remove clears the book its sidecar and any leftover partial`() {
        val store = store()
        store.stagingFile("ij_1").writeBytes(byteArrayOf(1, 2, 3))
        store.complete("ij_1", sha(), "书")
        store.stagingFile("ij_1").writeBytes(byteArrayOf(9))

        store.remove("ij_1")

        assertTrue(folder.root.walkTopDown().none { it.isFile })
    }

    @Test
    fun `a job id that is not a plain id is rejected before it becomes a file name`() {
        val store = store()
        for (bad in listOf("../etc", "a/b", "ij 1", "")) {
            try {
                store.stagingFile(bad)
                throw AssertionError("应当拒绝：$bad")
            } catch (_: IllegalArgumentException) {
                // expected
            }
        }
    }

    @Test
    fun `book titles become safe file names`() {
        assertEquals("一年级数学上册", bookFileName("一年级数学上册.pdf"))
        assertEquals("高等数学", bookFileName(" 高等数学.PDF "))
        assertEquals("abc", bookFileName("a/b\\c:\"<>|?*"))
        assertEquals("教材", bookFileName("   "))
        assertEquals("教材", bookFileName(".pdf"))
        assertEquals(80, bookFileName("长".repeat(300)).length)
    }
}
