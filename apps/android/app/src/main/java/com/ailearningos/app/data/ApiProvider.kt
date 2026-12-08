package com.ailearningos.app.data

import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.core.BaseUrlPolicy
import com.ailearningos.app.core.BaseUrlValidation
import com.ailearningos.app.data.local.SettingsStore
import com.ailearningos.app.data.remote.AiosApi
import com.ailearningos.app.data.remote.ApiClientFactory
import okhttp3.OkHttpClient

/**
 * API 地址解析（M12-01）：
 *
 * - 未配置时 debug 构建回落默认 `http://10.0.2.2:8000/`，release 构建回落官方公共服务器
 *   （`BaseUrlPolicy.DEFAULT_RELEASE_BASE_URL`；以前 release 也会落到调试地址，新用户必须先手填地址）；
 * - 已配置但不符合当前构建安全策略（如 release 下的 http）→ [AppError]（BAD_CONFIG），
 *   错误态可在设置页修正后恢复，不做静默改写；
 * - 解析出的地址已经过规范化（恰好一个尾部斜杠）。
 */
class ApiConfigProvider(
    private val settingsStore: SettingsStore,
    private val allowInsecureHttp: Boolean,
) {
    suspend fun resolve(): String {
        // 存储层不做静默修复：读到的原始值（含首尾/内部空白）直接交给策略 fail-closed。
        // 首尾空白只允许发生在 UI 输入层（设置页保存前 trim），不在这里补救。
        val stored = settingsStore.loadBaseUrl().orEmpty()
        val raw = stored.ifEmpty { BaseUrlPolicy.defaultBaseUrl(allowInsecureHttp) }
        return when (val validation = BaseUrlPolicy.validate(raw, allowInsecureHttp)) {
            is BaseUrlValidation.Valid -> validation.normalized
            is BaseUrlValidation.Invalid -> throw AppError(AppErrorKind.BAD_CONFIG)
        }
    }
}

/** 按 base URL 缓存 Retrofit 实例（地址变更时重建；token 经内存缓存注入） */
class ApiProvider(
    private val config: ApiConfigProvider,
    private val tokenCache: SessionTokenCache,
    /** 装配点（测试可注入带观测的 OkHttp 客户端；生产用 [ApiClientFactory]） */
    private val apiFactory: (baseUrl: String, tokenProvider: () -> String?) -> AiosApi = ApiClientFactory::create,
    /** 下载客户端装配点（测试可注入；生产用 [ApiClientFactory.createDownloadClient]） */
    private val downloadClientFactory: (tokenProvider: () -> String?) -> OkHttpClient =
        ApiClientFactory::createDownloadClient,
) {
    @Volatile
    private var cached: Pair<String, AiosApi>? = null
    private var cachedDownload: Pair<String, OkHttpClient>? = null

    suspend fun get(): AiosApi {
        // 请求头的 token 是同步读的（peek，未加载时为 null）：发任何请求前先把本机 token 读进内存。
        // 冷启动时首页同时发「探测登录」和「拉课程」两个请求，后者曾经抢在前者把 token 读出来之前
        // 就发了出去——不带 token → 401 → 页面显示「登录状态已失效」，而顶栏却还 greeting 着用户名。
        tokenCache.ensureLoaded()
        val baseUrl = config.resolve()
        cached?.let { (url, api) -> if (url == baseUrl) return api }
        val api = apiFactory(baseUrl) { tokenCache.peek() }
        cached = baseUrl to api
        return api
    }

    /** 非 JSON 的大文件下载（教材取回本机）：与 API 同一个 base URL、同一套鉴权头。 */
    suspend fun downloadClient(): Pair<String, OkHttpClient> {
        tokenCache.ensureLoaded()
        val baseUrl = config.resolve()
        cachedDownload?.let { (url, client) -> if (url == baseUrl) return url to client }
        val client = downloadClientFactory { tokenCache.peek() }
        cachedDownload = baseUrl to client
        return baseUrl to client
    }
}
