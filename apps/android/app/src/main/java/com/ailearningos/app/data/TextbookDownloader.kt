package com.ailearningos.app.data

import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.local.LocalTextbook
import com.ailearningos.app.data.local.TextbookFileStore
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.ResponseBody
import okhttp3.ResponseBody.Companion.toResponseBody
import retrofit2.HttpException
import retrofit2.Response
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.security.MessageDigest

/**
 * 把已就绪的教材从我方服务器取回本机。
 *
 * 顾客手机只跟我们的服务器说话，不直连内容源（内容源时通时断——2026-12
 * 真机实测就卡在这一步）。要点：
 * - 流式写盘，不整本进内存；
 * - 断点续传：上次没下完的 `.part` 接着下（Range）；服务器回 200（不支持
 *   续传）或接不上头，就从头来；
 * - 下完按服务端给的 sha256 校验，对不上就丢掉重下，至多 [retries] 次
 *   ——宁可不缓存，也不缓存坏文件。
 */
class TextbookDownloader(
    private val baseUrl: String,
    private val client: OkHttpClient,
    private val store: TextbookFileStore,
    private val retries: Int = 3,
) {

    suspend fun download(
        jobId: String,
        sha256: String,
        sizeBytes: Long,
        title: String,
        onProgress: (done: Long, total: Long) -> Unit = { _, _ -> },
    ): LocalTextbook = withContext(Dispatchers.IO) {
        val part = store.stagingFile(jobId)
        var lastFailure: AppError? = null
        repeat(retries.coerceAtLeast(1)) {
            try {
                return@withContext transfer(jobId, sha256, sizeBytes, title, part, onProgress)
            } catch (cause: Throwable) {
                // 断线、读到一半对端关闭（IOException）都算网络问题——接着半成品续传；
                // 取消会在这里被原样抛出
                val error = cause.asAppError()
                // 登录失效、任务不是自己的、还没就绪——重试没有意义，直接如实报
                if (error.kind !in RETRYABLE) throw error
                lastFailure = error
            }
        }
        throw lastFailure ?: AppError(AppErrorKind.UNEXPECTED)
    }

    private fun transfer(
        jobId: String,
        sha256: String,
        sizeBytes: Long,
        title: String,
        part: File,
        onProgress: (Long, Long) -> Unit,
    ): LocalTextbook {
        var start = if (part.isFile) part.length() else 0L
        // 半成品比目标还大：内容变了，从头来
        if (sizeBytes > 0 && start > sizeBytes) start = 0L
        if (sizeBytes <= 0 || start < sizeBytes) {
            val request = Request.Builder()
                .url(fileUrl(jobId))
                .apply { if (start > 0) header("Range", "bytes=$start-") }
                .build()
            client.newCall(request).execute().use { response ->
                val complete = response.code == 416 && sizeBytes > 0 && start == sizeBytes
                when {
                    complete -> Unit // 半成品其实已经下完了，只差校验
                    response.code == 206 -> {
                        val servedFrom = response.header("Content-Range")
                            ?.removePrefix("bytes ")?.substringBefore('-')?.toLongOrNull()
                        // 服务器给的接不上我们手里的半成品：只能从头来
                        if (servedFrom != start) start = 0L
                        copy(response.body, part, append = start > 0, start, sizeBytes, onProgress)
                    }
                    response.code == 200 ->
                        copy(response.body, part, append = false, 0L, sizeBytes, onProgress)
                    else -> throw asAppError(response)
                }
            }
        }
        val length = part.length()
        if (sizeBytes > 0 && length != sizeBytes) {
            part.delete()
            throw AppError(AppErrorKind.BAD_RESPONSE, IOException("教材不完整：$length / $sizeBytes"))
        }
        val actual = sha256Of(part)
        if (!actual.equals(sha256, ignoreCase = true)) {
            part.delete()
            throw AppError(AppErrorKind.BAD_RESPONSE, IOException("sha256 不匹配"))
        }
        return store.complete(jobId, sha256, title)
    }

    private fun copy(
        body: ResponseBody?,
        part: File,
        append: Boolean,
        start: Long,
        total: Long,
        onProgress: (Long, Long) -> Unit,
    ) {
        val source = body?.byteStream() ?: throw IOException("空响应体")
        var done = start
        var reported = start
        FileOutputStream(part, append).use { sink ->
            source.use { input ->
                val buffer = ByteArray(CHUNK_BYTES)
                while (true) {
                    val read = input.read(buffer)
                    if (read == -1) break
                    sink.write(buffer, 0, read)
                    done += read
                    if (done - reported >= PROGRESS_STEP_BYTES) {
                        reported = done
                        onProgress(done, total)
                    }
                }
            }
            sink.flush()
        }
        onProgress(done, total)
    }

    private fun fileUrl(jobId: String): String = "$baseUrl${IMPORTS_PATH}/$jobId/file"

    private fun asAppError(response: okhttp3.Response): AppError {
        val raw = response.body?.string().orEmpty()
        val body = raw.toResponseBody(response.body?.contentType() ?: JSON)
        return HttpException(Response.error<Unit>(response.code, body)).asAppError()
    }

    private fun sha256Of(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(CHUNK_BYTES)
            while (true) {
                val read = input.read(buffer)
                if (read == -1) break
                digest.update(buffer, 0, read)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    private companion object {
        const val IMPORTS_PATH = "api/v1/library/imports"
        const val CHUNK_BYTES = 64 * 1024
        const val PROGRESS_STEP_BYTES = 256 * 1024L
        val JSON = "application/json".toMediaType()

        /** 网络抖动/服务端临时失败/内容校验不过——重试有意义 */
        val RETRYABLE = setOf(AppErrorKind.NETWORK, AppErrorKind.SERVER, AppErrorKind.BAD_RESPONSE)
    }
}
