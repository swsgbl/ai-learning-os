package com.ailearningos.app.data

import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.local.TextbookFileStore
import com.ailearningos.app.data.remote.ApiClientFactory
import kotlinx.coroutines.runBlocking
import okhttp3.mockwebserver.Dispatcher
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.RecordedRequest
import okhttp3.mockwebserver.SocketPolicy
import okio.Buffer
import org.junit.After
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.io.File
import java.security.MessageDigest

/**
 * 教材取回本机：只跟我方服务器说话（带登录凭据），流式落盘、断点续传、
 * sha256 校验不过宁可重下也不缓存坏文件。
 */
class TextbookDownloaderTest {

    @get:Rule
    val folder = TemporaryFolder()

    private val server = MockWebServer()

    /** ~300 KB：跨过进度上报的步长，足够切出半截 */
    private val pdf = ByteArray(300_000) { (it % 251).toByte() }

    @Before
    fun setUp() {
        server.start()
    }

    @After
    fun tearDown() {
        server.shutdown()
    }

    private fun store() = TextbookFileStore(File(folder.root, "textbooks"))

    private fun downloader() = TextbookDownloader(
        baseUrl = server.url("/").toString(),
        client = ApiClientFactory.createDownloadClient { "tok" },
        store = store(),
    )

    private fun body(bytes: ByteArray) = Buffer().write(bytes)

    private fun shaOf(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }

    private suspend fun download() = downloader().download("ij_1", shaOf(pdf), pdf.size.toLong(), "书")

    @Test
    fun `a ready book is saved to the phone with the login header and progress`() = runBlocking {
        server.enqueue(MockResponse().setBody(body(pdf)).setHeader("Content-Type", "application/pdf"))
        val progress = mutableListOf<Long>()

        val local = downloader().download("ij_1", shaOf(pdf), pdf.size.toLong(), "书") { done, _ -> progress += done }

        assertArrayEquals(pdf, local.file.readBytes())
        assertEquals("书", local.title)
        assertEquals(local, store().find("ij_1", shaOf(pdf)))
        val recorded = server.takeRequest()
        assertEquals("/api/v1/library/imports/ij_1/file", recorded.path)
        assertEquals("Bearer tok", recorded.getHeader("Authorization"))
        assertNull(recorded.getHeader("Range"))
        assertTrue(progress.size > 1)
        assertEquals(pdf.size.toLong(), progress.last())
    }

    @Test
    fun `a half downloaded book continues where it stopped`() = runBlocking {
        val cut = 100_000
        store().stagingFile("ij_1").writeBytes(pdf.copyOfRange(0, cut))
        server.enqueue(
            MockResponse().setResponseCode(206)
                .setBody(body(pdf.copyOfRange(cut, pdf.size)))
                .setHeader("Content-Range", "bytes $cut-${pdf.size - 1}/${pdf.size}"),
        )

        val local = download()

        assertEquals("bytes=$cut-", server.takeRequest().getHeader("Range"))
        assertArrayEquals(pdf, local.file.readBytes())
    }

    @Test
    fun `a connection drop mid book is resumed instead of starting over`() = runBlocking {
        server.dispatcher = object : Dispatcher() {
            private var first = true

            override fun dispatch(request: RecordedRequest): MockResponse {
                if (first) {
                    // 第一次：传到一半断线
                    first = false
                    return MockResponse().setBody(body(pdf)).setSocketPolicy(SocketPolicy.DISCONNECT_DURING_RESPONSE_BODY)
                }
                val start = request.getHeader("Range").orEmpty().removePrefix("bytes=").removeSuffix("-").toInt()
                return MockResponse().setResponseCode(206)
                    .setBody(body(pdf.copyOfRange(start, pdf.size)))
                    .setHeader("Content-Range", "bytes $start-${pdf.size - 1}/${pdf.size}")
            }
        }

        val local = download()

        assertArrayEquals(pdf, local.file.readBytes())
        assertEquals(2, server.requestCount)
    }

    @Test
    fun `a server that ignores the range makes the download start over cleanly`() = runBlocking {
        store().stagingFile("ij_1").writeBytes(pdf.copyOfRange(0, 100_000))
        server.enqueue(MockResponse().setBody(body(pdf)))

        val local = download()

        assertArrayEquals(pdf, local.file.readBytes()) // 没有把半截接在整份前面
    }

    @Test
    fun `a partial larger than the book is thrown away before asking again`() = runBlocking {
        store().stagingFile("ij_1").writeBytes(ByteArray(pdf.size + 50))
        server.enqueue(MockResponse().setBody(body(pdf)))

        val local = download()

        assertNull(server.takeRequest().getHeader("Range"))
        assertArrayEquals(pdf, local.file.readBytes())
    }

    @Test
    fun `content that fails the sha256 check is downloaded again`() = runBlocking {
        val wrong = pdf.copyOf().also { it[0] = (it[0] + 1).toByte() }
        server.enqueue(MockResponse().setBody(body(wrong)))
        server.enqueue(MockResponse().setBody(body(pdf)))

        val local = download()

        assertArrayEquals(pdf, local.file.readBytes())
        assertEquals(2, server.requestCount)
    }

    @Test
    fun `content that never passes the check is an error and is never cached`() = runBlocking {
        val wrong = pdf.copyOf().also { it[0] = (it[0] + 1).toByte() }
        repeat(3) { server.enqueue(MockResponse().setBody(body(wrong))) }

        val error = runCatching { download() }.exceptionOrNull() as AppError

        assertEquals(AppErrorKind.BAD_RESPONSE, error.kind)
        assertEquals(3, server.requestCount)
        assertNull(store().find("ij_1", shaOf(pdf)))
        assertTrue(folder.root.walkTopDown().none { it.isFile }) // 坏文件没有留在本机
    }

    @Test
    fun `a book that is not ready is reported as it is and not retried`() = runBlocking {
        server.enqueue(
            MockResponse().setResponseCode(409)
                .setBody("""{"detail":"导入未就绪（downloading）——文件还不能取回"}"""),
        )

        val error = runCatching { download() }.exceptionOrNull() as AppError

        assertEquals(AppErrorKind.CONFLICT, error.kind)
        assertEquals("导入未就绪（downloading）——文件还不能取回", error.userMessage)
        assertEquals(1, server.requestCount)
    }
}
