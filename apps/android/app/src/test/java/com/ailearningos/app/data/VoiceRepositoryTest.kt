package com.ailearningos.app.data

import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.remote.AiosApi
import com.ailearningos.app.data.remote.AiosJson
import com.ailearningos.app.testutil.FakeSettingsStore
import com.ailearningos.app.testutil.FakeTokenStore
import com.ailearningos.app.voice.StreamNotStartedException
import com.ailearningos.app.voice.TTS_STREAM_END_MARKER
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicInteger
import kotlinx.coroutines.CoroutineStart
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.async
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.asCoroutineDispatcher
import kotlinx.coroutines.test.runTest
import okhttp3.Call
import okhttp3.EventListener
import okhttp3.Interceptor
import okhttp3.MediaType
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Response
import okhttp3.ResponseBody
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.SocketPolicy
import okio.Buffer
import okio.BufferedSource
import okio.ForwardingSource
import okio.buffer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import retrofit2.Retrofit
import retrofit2.converter.kotlinx.serialization.asConverterFactory

/**
 * M12-03 语音仓储：端点契约（方法/路径/查询参数/请求体/multipart/二进制响应）
 * 与错误映射（401/404/409/422/5xx/网络）。全部走 MockWebServer fixture
 * （显式绑 loopback）；fixture 值为显式假值，不触网。
 *
 * 流式合成（渐进播放）另有一组线程契约用例：停止路径从主线程调 `close()`，而 OkHttp
 * 关闭未读完的响应体会先在调用线程读 socket——真机实测即 NetworkOnMainThreadException
 * 闪退。fixture 里的 [BodyThreadGuard] 记录响应体被哪个线程读/关，充当这层守卫。
 */
class VoiceRepositoryTest {

    private lateinit var server: MockWebServer
    private lateinit var repository: VoiceRepository
    private lateinit var guard: BodyThreadGuard
    private lateinit var cancels: CancelRecorder
    private lateinit var worker: java.util.concurrent.ExecutorService

    @Before
    fun setUp() {
        server = MockWebServer()
        server.start(java.net.InetAddress.getLoopbackAddress(), 0)
        val tokenCache = SessionTokenCache(FakeTokenStore())
        guard = BodyThreadGuard()
        cancels = CancelRecorder()
        // 仓储的 IO 落在一条专用工作线程上：调用方线程（测试线程）≠ 读/关响应体的线程
        worker = Executors.newSingleThreadExecutor { Thread(it, "voice-io-worker") }
        val apiProvider = ApiProvider(
            config = ApiConfigProvider(
                settingsStore = FakeSettingsStore("http://127.0.0.1:${server.port}/"),
                allowInsecureHttp = true,
            ),
            tokenCache = tokenCache,
            apiFactory = { baseUrl, _ ->
                Retrofit.Builder()
                    .baseUrl(baseUrl)
                    .client(
                        OkHttpClient.Builder()
                            .addInterceptor(guard)
                            .eventListener(cancels)
                            .build(),
                    )
                    .addConverterFactory(AiosJson.asConverterFactory("application/json".toMediaType()))
                    .build()
                    .create(AiosApi::class.java)
            },
        )
        repository = VoiceRepository(apiProvider, ioDispatcher = worker.asCoroutineDispatcher())
    }

    @After
    fun tearDown() {
        server.shutdown()
        worker.shutdownNow()
    }

    private fun jsonResponse(body: String, code: Int = 200) = MockResponse()
        .setResponseCode(code)
        .setHeader("Content-Type", "application/json")
        .setBody(body)

    private val sessionBody = """
        {"session_id":"vs_1","exam_id":"exam_abc","status":"SESSION_READY",
         "question_index":0,"revision":1,
         "created_at":"2026-09-06T12:00:00+00:00","updated_at":"2026-09-06T12:00:00+00:00"}
    """.trimIndent()

    // ---------- providers ----------

    @Test
    fun `providers hits endpoint and parses fallback flags`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"voice_mode":"hybrid",
                    "asr":{"requested":null,"provider":"fake","fallback":false},
                    "tts":{"requested":"cloud-openai-tts","provider":"tone","fallback":true},
                    "privacy_store_audio":false,"privacy_send_context_to_cloud":true}""",
            ),
        )
        val providers = repository.providers()
        assertEquals("hybrid", providers.voiceMode)
        assertTrue(providers.tts.fallback)
        assertEquals("/api/v1/voice/providers", server.takeRequest().path)
    }

    @Test
    fun `providers unavailable maps to SERVER`() = runTest {
        server.enqueue(MockResponse().setResponseCode(503))
        val error = runCatching { repository.providers() }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.SERVER)
    }

    // ---------- 创建/列出/读取会话 ----------

    @Test
    fun `createSession posts exam id and adopts session`() = runTest {
        server.enqueue(jsonResponse(sessionBody, code = 201))
        val session = repository.createSession("exam_abc")
        assertEquals("vs_1", session.sessionId)
        val request = server.takeRequest()
        assertEquals("POST", request.method)
        assertEquals("/api/v1/voice/sessions", request.path)
        assertEquals("""{"exam_id":"exam_abc"}""", request.body.readUtf8())
    }

    @Test
    fun `createSession submitted exam maps to CONFLICT`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"考试状态 submitted 不允许语音作答"}""", code = 409))
        val error = runCatching { repository.createSession("exam_x") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.CONFLICT)
    }

    @Test
    fun `createSession unknown exam maps to NOT_FOUND`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"考试不存在"}""", code = 404))
        val error = runCatching { repository.createSession("ghost") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.NOT_FOUND)
    }

    @Test
    fun `sessions lists by exam query param`() = runTest {
        server.enqueue(jsonResponse("""{"items":[$sessionBody]}"""))
        val sessions = repository.sessions("exam_abc")
        assertEquals(1, sessions.size)
        assertEquals("vs_1", sessions[0].sessionId)
        assertEquals("/api/v1/voice/sessions?exam_id=exam_abc", server.takeRequest().path)
    }

    @Test
    fun `session gets by id`() = runTest {
        server.enqueue(jsonResponse(sessionBody))
        assertEquals("SESSION_READY", repository.session("vs_1").status)
        assertEquals("/api/v1/voice/sessions/vs_1", server.takeRequest().path)
    }

    // ---------- resume ----------

    @Test
    fun `resume returns question projection and committed answer`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"session":{"session_id":"vs_1","exam_id":"e","status":"ANSWER_COMMITTED",
                    "question_index":0,"revision":3,"created_at":"t","updated_at":"t"},
                    "question":{"id":"q1","type":"mcq","stem":"题干",
                    "options":[{"key":"A","text":"甲"},{"key":"B","text":"乙"}]},
                    "committed_answer":"B","question_total":5}""",
            ),
        )
        val resumed = repository.resume("vs_1")
        assertEquals("q1", resumed.question?.id)
        assertEquals("B", resumed.committedAnswer)
        assertEquals(5, resumed.questionTotal)
        assertEquals("/api/v1/voice/sessions/vs_1/resume", server.takeRequest().path)
    }

    @Test
    fun `resume terminal session maps to CONFLICT`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"会话已结束，无可恢复状态"}""", code = 409))
        val error = runCatching { repository.resume("vs_done") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.CONFLICT)
    }

    // ---------- commands ----------

    @Test
    fun `command posts type only for control commands`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"applied_event":"start_reading","from_status":"SESSION_READY",
                    "session":{"session_id":"vs_1","exam_id":"e","status":"READING_QUESTION",
                    "question_index":0,"revision":2,"created_at":"t","updated_at":"t"}}""",
            ),
        )
        val out = repository.command("vs_1", "start_reading")
        assertEquals("READING_QUESTION", out.session.status)
        val request = server.takeRequest()
        assertEquals("/api/v1/voice/sessions/vs_1/commands", request.path)
        assertEquals("""{"type":"start_reading","ambiguous":false}""", request.body.readUtf8())
    }

    @Test
    fun `command carries question id and answer for propose`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"applied_event":"answer_proposed","from_status":"WAITING_ANSWER",
                    "session":{"session_id":"vs_1","exam_id":"e","status":"ANSWER_COMMITTED",
                    "question_index":0,"revision":3,"created_at":"t","updated_at":"t"}}""",
            ),
        )
        val out = repository.command("vs_1", "answer_proposed", questionId = "q1", answer = "B")
        assertEquals("ANSWER_COMMITTED", out.session.status)
        val request = server.takeRequest()
        assertEquals("/api/v1/voice/sessions/vs_1/commands", request.path)
        assertEquals(
            """{"type":"answer_proposed","question_id":"q1","answer":"B","ambiguous":false}""",
            request.body.readUtf8(),
        )
    }

    @Test
    fun `command illegal transition maps to CONFLICT`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"语音会话状态 REPORT_READY 不接受事件 skip"}""", code = 409))
        val error = runCatching { repository.command("vs_1", "skip") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.CONFLICT)
    }

    @Test
    fun `command unknown type maps to BAD_RESPONSE`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"未知语音命令: dance"}""", code = 422))
        val error = runCatching { repository.command("vs_1", "dance") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.BAD_RESPONSE)
    }

    // ---------- intents / answers ----------

    @Test
    fun `intent posts transcript and parses applied session`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"transcript":"选 B","intent":"choose","letter":"B","ordinal":null,
                    "ambiguous":false,"fsm_command":"answer_proposed","fsm_applied":true,
                    "applied_event":"answer_proposed",
                    "session":{"session_id":"vs_1","exam_id":"e","status":"ANSWER_COMMITTED",
                    "question_index":0,"revision":2,"created_at":"t","updated_at":"t"}}""",
            ),
        )
        val out = repository.intent("vs_1", "选 B")
        assertTrue(out.fsmApplied)
        val request = server.takeRequest()
        assertEquals("/api/v1/voice/sessions/vs_1/intents", request.path)
        assertEquals("""{"transcript":"选 B"}""", request.body.readUtf8())
    }

    @Test
    fun `submitAnswer posts event id and parses idempotent replay`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"event_id":"evt-1","idempotent":true,"accepted":true,
                    "normalized_answer":"B","intent":"choose","question_id":"q1",
                    "session":{"session_id":"vs_1","exam_id":"e","status":"ANSWER_COMMITTED",
                    "question_index":0,"revision":3,"created_at":"t","updated_at":"t"}}""",
            ),
        )
        val out = repository.submitAnswer("vs_1", "选 B", eventId = "evt-1")
        assertTrue(out.idempotent)
        val request = server.takeRequest()
        assertEquals("/api/v1/voice/sessions/vs_1/answers", request.path)
        assertEquals("""{"transcript":"选 B","event_id":"evt-1","confidence":0.0}""", request.body.readUtf8())
    }

    // ---------- report ----------

    @Test
    fun `report parses projection`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"session_id":"vs_1","exam_id":"e","spoken_text":"考试完成！",
                    "mistake_summary":[],"remediation_summary":[],
                    "written_report_url":"/api/v1/exams/e/report"}""",
            ),
        )
        val report = repository.report("vs_1")
        assertEquals("考试完成！", report.spokenText)
        assertEquals("/api/v1/voice/sessions/vs_1/report", server.takeRequest().path)
    }

    @Test
    fun `report without grading maps to CONFLICT`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"考试尚未提交判分，先提交后获取报告"}""", code = 409))
        val error = runCatching { repository.report("vs_1") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.CONFLICT)
    }

    // ---------- transcribe（multipart） ----------

    @Test
    fun `transcribe uploads wav as multipart and parses text`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"id":7,"text":"[fake] 选 B","confidence":0.9,"provider":"fake",
                    "latency_ms":5,"audio_bytes":44,"audio_stored":false,
                    "audio_object_key":null}""",
            ),
        )
        val transcription = repository.transcribe(byteArrayOf(1, 2, 3))
        assertEquals("[fake] 选 B", transcription.text)
        val request = server.takeRequest()
        assertEquals("POST", request.method)
        assertEquals("/api/v1/voice/transcribe", request.path)
        val contentType = request.getHeader("Content-Type").orEmpty()
        assertTrue("应为 multipart：$contentType", contentType.startsWith("multipart/"))
        val body = request.body.readUtf8()
        assertTrue("应含音频文件名", body.contains("clip.wav"))
        assertTrue("应含 wav 媒体类型", body.contains("audio/wav"))
    }

    @Test
    fun `transcribe oversized audio maps to BAD_RESPONSE`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"音频超过 20MB 上限"}""", code = 413))
        val error = runCatching { repository.transcribe(ByteArray(10)) }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.BAD_RESPONSE)
    }

    // ---------- synthesize（WAV 二进制） ----------

    @Test
    fun `synthesize posts text and returns raw wav bytes`() = runTest {
        val wav = byteArrayOf(0x52, 0x49, 0x46, 0x46, 1, 2, 3, 4) // RIFF...
        server.enqueue(
            MockResponse()
                .setResponseCode(200)
                .setHeader("Content-Type", "audio/wav")
                .setHeader("X-Voice-Provider", "tone")
                .setBody(Buffer().write(wav)),
        )
        val bytes = repository.synthesize("读题")
        assertTrue(bytes.contentEquals(wav))
        val request = server.takeRequest()
        assertEquals("/api/v1/voice/synthesize", request.path)
        assertEquals("""{"text":"读题"}""", request.body.readUtf8())
    }

    @Test
    fun `synthesize provider failure maps to SERVER`() = runTest {
        server.enqueue(jsonResponse("""{"detail":"cloud TTS 端点返回 HTTP 503"}""", code = 502))
        val error = runCatching { repository.synthesize("读题") }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.SERVER)
    }

    // ---------- openSpeechStream（流式渐进播放）：读得对、停得下、停在线程契约内 ----------

    /** 服务端 synthesize_stream 的线格式：chunked PCM16LE/mono + 尾部结束标记，形态经 X-Audio-* 头透出 */
    private fun streamResponse(body: ByteArray, code: Int = 200, audioHeaders: Boolean = true) = MockResponse()
        .setResponseCode(code)
        .apply {
            if (audioHeaders) {
                setHeader("X-Audio-Format", "pcm_s16le")
                setHeader("X-Audio-Channels", "1")
                setHeader("X-Audio-Sample-Rate", "24000")
            }
        }
        .setChunkedBody(Buffer().write(body), STREAM_CHUNK_BYTES)

    @Test
    fun `openSpeechStream posts text and reads chunked pcm through the end marker`() = runTest {
        val payload = ByteArray(48_000) { (it % 251).toByte() } + TTS_STREAM_END_MARKER
        server.enqueue(streamResponse(payload))
        val source = repository.openSpeechStream("读题")
        assertEquals(24_000, source.sampleRate)
        val received = mutableListOf<ByteArray>()
        while (true) {
            val chunk = source.read() ?: break
            received.add(chunk)
        }
        assertTrue(received.fold(ByteArray(0)) { acc, chunk -> acc + chunk }.contentEquals(payload))
        val request = server.takeRequest()
        assertEquals("POST", request.method)
        assertEquals("/api/v1/voice/synthesize/stream", request.path)
        assertEquals("""{"text":"读题"}""", request.body.readUtf8())
        source.close()
    }

    @Test
    fun `openSpeechStream close on the calling thread cancels the call and never touches the body there`() = runTest {
        val caller = Thread.currentThread()
        server.enqueue(streamResponse(ByteArray(256_000))) // 远未读完的流
        val source = repository.openSpeechStream("读题")
        assertNotNull(source.read())

        source.close() // 主线程的停止路径：打断 / 暂停 / 重听 / 离开页面

        assertEquals("停止 = 取消调用（断开连接，阻塞中的读立即失败）", 1, cancels.count.get())
        guard.bodyClosed.await()
        assertNotEquals("响应体只能在 IO 线程上关：close() 会先读 socket 丢弃残余数据", caller, guard.closedOn)
        val afterClose = runCatching { source.read() }
        assertTrue("关闭后不再有音频：读要么结束要么失败", afterClose.getOrNull() == null || afterClose.isFailure)
    }

    @Test
    fun `openSpeechStream close before any read also cancels the call`() = runTest {
        val caller = Thread.currentThread()
        server.enqueue(streamResponse(ByteArray(256_000)))
        val source = repository.openSpeechStream("读题")

        source.close() // 流刚打开就被顶替/停止：还没起播、没读过

        assertEquals(1, cancels.count.get())
        guard.bodyClosed.await()
        assertNotEquals(caller, guard.closedOn)
    }

    @Test
    fun `openSpeechStream close is idempotent across stop and finally`() = runTest {
        server.enqueue(streamResponse(ByteArray(256_000)))
        val source = repository.openSpeechStream("读题")
        source.close()
        source.close() // 停止路径之后，播放编排的 finally 会再关一次
        guard.bodyClosed.await()
        assertEquals(1, cancels.count.get())
    }

    @Test
    fun `openSpeechStream non-2xx is not started and never touches the error body on the caller thread`() = runTest {
        val caller = Thread.currentThread()
        server.enqueue(streamResponse("""{"detail":"no stream"}""".toByteArray(), code = 404))
        val error = runCatching { repository.openSpeechStream("读题") }.exceptionOrNull()
        assertTrue(error is StreamNotStartedException)
        assertEquals("错误响应同样取消调用：不留半开连接", 1, cancels.count.get())
        // 非 2xx 的响应体由 Retrofit 在 OkHttp 调度线程上缓冲并关闭（parseResponse），
        // 调用线程只拿到内存里的副本——这条路径天然安全，断言它保持如此
        assertTrue("错误体不该在调用线程上读/关", guard.closedOn == null || guard.closedOn !== caller)
    }

    @Test
    fun `openSpeechStream unknown audio headers is not started and cancels the call`() = runTest {
        server.enqueue(streamResponse(ByteArray(256_000), audioHeaders = false))
        val error = runCatching { repository.openSpeechStream("读题") }.exceptionOrNull()
        assertTrue(error is StreamNotStartedException)
        assertEquals(1, cancels.count.get())
        assertNull(guard.closedOn)
    }

    @Test
    fun `openSpeechStream cancelled while waiting for headers cancels the call`() = runTest {
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.NO_RESPONSE))
        val pending = async(start = CoroutineStart.UNDISPATCHED) { repository.openSpeechStream("读题") }

        pending.cancelAndJoin()

        assertTrue(pending.isCancelled)
        assertEquals("协程取消 = 立即 cancel 调用，不留半开连接", 1, cancels.count.get())
    }

    /** 记录响应体在哪个线程被关闭——OkHttp 的 `ResponseBody.close()` 在这个线程上读 socket */
    private class BodyThreadGuard : Interceptor {

        val bodyClosed = CompletableDeferred<Unit>()

        @Volatile
        var closedOn: Thread? = null
            private set

        override fun intercept(chain: Interceptor.Chain): Response {
            val response = chain.proceed(chain.request())
            val body = response.body ?: return response
            val guarded = object : ForwardingSource(body.source()) {
                override fun close() {
                    closedOn = Thread.currentThread()
                    bodyClosed.complete(Unit)
                    super.close()
                }
            }.buffer()
            return response.newBuilder()
                .body(object : ResponseBody() {
                    override fun contentType(): MediaType? = body.contentType()

                    override fun contentLength(): Long = body.contentLength()

                    override fun source(): BufferedSource = guarded
                })
                .build()
        }
    }

    /** OkHttp 的 `EventListener.canceled`：`Call.cancel()` 的权威计数 */
    private class CancelRecorder : EventListener() {

        val count = AtomicInteger()

        override fun canceled(call: Call) {
            count.incrementAndGet()
        }
    }

    private companion object {
        const val STREAM_CHUNK_BYTES = 8 * 1024
    }

    // ---------- trace ----------

    @Test
    fun `trace posts stage duration and ids`() = runTest {
        server.enqueue(
            jsonResponse(
                """{"id":9,"stage":"vad","duration_ms":80,"source":"client",
                    "session_id":"vs_1","exam_id":"e","question_id":"q1",
                    "created_at":"2026-09-06T12:00:00+00:00"}""",
            ),
        )
        repository.reportTrace(stage = "vad", durationMillis = 80L, sessionId = "vs_1", examId = "e", questionId = "q1")
        val request = server.takeRequest()
        assertEquals("/api/v1/voice/trace", request.path)
        assertEquals(
            """{"stage":"vad","duration_ms":80,"session_id":"vs_1","exam_id":"e","question_id":"q1"}""",
            request.body.readUtf8(),
        )
    }

    @Test
    fun `trace network failure maps to NETWORK`() = runTest {
        server.shutdown()
        val error = runCatching {
            repository.reportTrace(stage = "vad", durationMillis = 80L)
        }.exceptionOrNull()
        assertTrue(error is AppError && error.kind == AppErrorKind.NETWORK)
    }
}
