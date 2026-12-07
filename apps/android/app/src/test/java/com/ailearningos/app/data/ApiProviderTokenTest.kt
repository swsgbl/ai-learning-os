package com.ailearningos.app.data

import com.ailearningos.app.testutil.FakeSettingsStore
import com.ailearningos.app.testutil.FakeTokenStore
import kotlinx.coroutines.test.runTest
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test

/**
 * 冷启动的竞态：首页同时发「探测登录」和「拉课程」。token 只在探测登录时才从本机读进内存，
 * 拉课程的那个请求曾经抢在前面、不带 token 就发了出去——已登录的用户看到「登录状态已失效」。
 */
class ApiProviderTokenTest {

    private lateinit var server: MockWebServer
    private lateinit var store: FakeTokenStore

    @Before
    fun setUp() {
        server = MockWebServer()
        server.start(java.net.InetAddress.getLoopbackAddress(), 0)
        store = FakeTokenStore()
    }

    @After
    fun tearDown() {
        server.shutdown()
    }

    private fun repository(): ExamRepository {
        val tokenCache = SessionTokenCache(store) // 尚未 ensureLoaded：模拟刚冷启动
        return ExamRepository(
            ApiProvider(
                config = ApiConfigProvider(
                    settingsStore = FakeSettingsStore("http://127.0.0.1:${server.port}/"),
                    allowInsecureHttp = true,
                ),
                tokenCache = tokenCache,
            ),
        )
    }

    private fun papersResponse() = MockResponse()
        .setResponseCode(200)
        .setHeader("Content-Type", "application/json")
        .setBody("[]")

    @Test
    fun `the first request after a cold start already carries the stored token`() = runTest {
        store.seed("stored-token") // 上次登录留下的 token，还没有任何代码把它读进内存
        server.enqueue(papersResponse())

        repository().papers()

        val recorded = server.takeRequest()
        assertEquals("GET /api/v1/papers HTTP/1.1", recorded.requestLine)
        assertEquals("Bearer stored-token", recorded.getHeader("Authorization"))
    }

    @Test
    fun `with no stored token the request simply goes out without one`() = runTest {
        server.enqueue(papersResponse())

        repository().papers()

        val recorded = server.takeRequest()
        assertNull(recorded.getHeader("Authorization"))
    }

    @Test
    fun `a token saved later (login) is used by the next request`() = runTest {
        val tokenCache = SessionTokenCache(store)
        val provider = ApiProvider(
            config = ApiConfigProvider(
                settingsStore = FakeSettingsStore("http://127.0.0.1:${server.port}/"),
                allowInsecureHttp = true,
            ),
            tokenCache = tokenCache,
        )
        val repository = ExamRepository(provider)
        server.enqueue(papersResponse())
        server.enqueue(papersResponse())

        repository.papers()
        tokenCache.save("fresh-token")
        repository.papers()

        server.takeRequest()
        assertEquals("Bearer fresh-token", server.takeRequest().getHeader("Authorization"))
    }
}
