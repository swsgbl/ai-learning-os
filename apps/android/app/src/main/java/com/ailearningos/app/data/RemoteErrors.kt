package com.ailearningos.app.data

import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.local.TokenStorageException
import kotlinx.coroutines.CancellationException
import kotlinx.serialization.SerializationException
import retrofit2.HttpException
import java.io.IOException

/**
 * 远端/存储失败 → 面向用户的 [AppError]（脱敏文案 + 服务端 detail 透出）。
 *
 * M15-019：HTTP 错误响应体形如 {"detail": "友好中文文案"}（服务端有意
 * 给出，如「当前已发布概念图支持的主题：…」）——detail 为纯字符串时
 * 作为 userMessage 透出（与 Web 端 request() 的 detail 提取同口径）；
 * 其余形态（Fastapi 422 校验数组等）仍走固定脱敏文案，绝不携带
 * URL/header/底层异常文本。
 */
fun Throwable.asAppError(): AppError = when (this) {
    is CancellationException -> throw this
    is AppError -> this
    is HttpException -> when (code()) {
        401 -> AppError(AppErrorKind.UNAUTHORIZED, this, serverDetailOrNull())
        403 -> AppError(AppErrorKind.FORBIDDEN, this, serverDetailOrNull())
        404 -> AppError(AppErrorKind.NOT_FOUND, this, serverDetailOrNull())
        409 -> AppError(AppErrorKind.CONFLICT, this, serverDetailOrNull())
        in 500..599 -> AppError(AppErrorKind.SERVER, this, serverDetailOrNull())
        else -> AppError(AppErrorKind.BAD_RESPONSE, this, serverDetailOrNull())
    }
    is IOException -> AppError(AppErrorKind.NETWORK, this)
    is SerializationException -> AppError(AppErrorKind.BAD_RESPONSE, this)
    is TokenStorageException -> AppError(AppErrorKind.STORAGE, this)
    else -> AppError(AppErrorKind.UNEXPECTED, this)
}

/**
 * detail 为「有意写给人看的中文文案」时返回；其余（数组、空、框架自带的英文技术报错）返回 null 走固定文案。
 *
 * FastAPI / 安全层的默认 detail 是英文技术信息（`Missing bearer token`、`Not authenticated`、
 * `Course generation requires a database`）——不是写给用户看的，曾在「未登录」状态下原样露出。
 * 约定：只有含汉字的 detail 才算服务端有意给出的友好文案。
 */
internal fun Throwable.serverDetailOrNull(): String? = try {
    @Suppress("SwallowedException")
    runCatching {
        val body = (this as? HttpException)?.response()?.errorBody()?.string()
        if (body.isNullOrBlank()) return null
        val element = com.ailearningos.app.data.remote.AiosJson.parseToJsonElement(body)
        val detail = (element as? kotlinx.serialization.json.JsonObject)?.get("detail")
        (detail as? kotlinx.serialization.json.JsonPrimitive)?.takeIf { it.isString }?.content
            ?.take(300)
            ?.takeIf(::isFriendlyDetail)
    }.getOrNull()
} catch (_: Exception) {
    null
}

private val CJK = Regex("[\\u3400-\\u9FFF]")

private fun isFriendlyDetail(detail: String): Boolean = detail.isNotBlank() && CJK.containsMatchIn(detail)

/** 统一包装：块内抛出的任何异常都被折叠为 [AppError]（取消除外） */
inline fun <T> withRemoteError(block: () -> T): T = try {
    block()
} catch (cancellation: CancellationException) {
    throw cancellation
} catch (cause: Throwable) {
    throw cause.asAppError()
}
