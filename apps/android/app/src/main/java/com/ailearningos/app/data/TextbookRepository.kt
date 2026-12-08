package com.ailearningos.app.data

import com.ailearningos.app.data.local.LocalTextbook
import com.ailearningos.app.data.local.TextbookFileStore
import com.ailearningos.app.data.remote.CatalogResourceDto
import com.ailearningos.app.data.remote.ConceptExtractionDto
import com.ailearningos.app.data.remote.ImportJobDto
import com.ailearningos.app.data.remote.ImportRequestDto
import com.ailearningos.app.data.remote.ParseResultDto
import com.ailearningos.app.data.remote.TextbookSprintDto
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock

/**
 * M20-001 教材工作流业务面（目录/书架/一键冲刺）。UI/ViewModel 依赖此接口。
 * 服务端语义保持：导入需用户声明使用权（permission_statement 恒 true——
 * UI 在导入前显式确认）；失败如实抛（AppError 经 RemoteErrors 转换）。
 *
 * 2026-12 重做下载链路：导入只负责让服务端把书放进共享缓存（后台进行，
 * 轮询 [importJob] 看进度）；就绪后 [fetchToLocal] 从**我方服务器**取回
 * 本机并校验 sha256——之后离线也能打开，不再每次去内容源拉。
 */
interface TextbookGateway {
    suspend fun catalogSearch(query: String): List<CatalogResourceDto>
    suspend fun myImports(): List<ImportJobDto>
    suspend fun createImport(resourceId: String): ImportJobDto
    suspend fun importJob(jobId: String): ImportJobDto
    suspend fun parseImport(jobId: String, ocrMaxPages: Int? = null): ParseResultDto
    suspend fun extractConcepts(jobId: String): ConceptExtractionDto
    suspend fun createSprintFromTextbook(jobId: String): TextbookSprintDto

    /** 已经缓存在本机的教材（sha256 与服务端一致才算；不一致/没有 = null）。 */
    fun localFile(jobId: String, sha256: String): LocalTextbook?

    /** 把已就绪的教材取回本机（断点续传 + 校验 sha256）。同一个任务同时只取一次。 */
    suspend fun fetchToLocal(
        jobId: String,
        sha256: String,
        sizeBytes: Long,
        title: String,
        onProgress: (done: Long, total: Long) -> Unit = { _, _ -> },
    ): LocalTextbook
}

class TextbookRepository(
    private val apiProvider: ApiProvider,
    private val fileStore: TextbookFileStore,
) : TextbookGateway {
    /** 任务 id → 取回锁：同一本书别让两个入口同时往一个 .part 里写 */
    private val fetching = Mutex()

    override suspend fun catalogSearch(query: String): List<CatalogResourceDto> = withRemoteError {
        apiProvider.get().catalogSearch(query)
    }

    override suspend fun myImports(): List<ImportJobDto> = withRemoteError {
        apiProvider.get().myImports()
    }

    override suspend fun createImport(resourceId: String): ImportJobDto = withRemoteError {
        apiProvider.get().createImport(ImportRequestDto(resourceId, permissionStatement = true))
    }

    override suspend fun importJob(jobId: String): ImportJobDto = withRemoteError {
        apiProvider.get().importJob(jobId)
    }

    override fun localFile(jobId: String, sha256: String): LocalTextbook? =
        if (sha256.isBlank()) null else fileStore.find(jobId, sha256)

    override suspend fun fetchToLocal(
        jobId: String,
        sha256: String,
        sizeBytes: Long,
        title: String,
        onProgress: (done: Long, total: Long) -> Unit,
    ): LocalTextbook = fetching.withLock {
        localFile(jobId, sha256) ?: run {
            val (baseUrl, client) = apiProvider.downloadClient()
            TextbookDownloader(baseUrl, client, fileStore).download(jobId, sha256, sizeBytes, title, onProgress)
        }
    }

    override suspend fun parseImport(jobId: String, ocrMaxPages: Int?): ParseResultDto =
        withRemoteError {
            if (ocrMaxPages != null) {
                apiProvider.get().parseImportOcr(jobId, ocrMaxPages)
            } else {
                apiProvider.get().parseImport(jobId)
            }
        }

    override suspend fun extractConcepts(jobId: String): ConceptExtractionDto = withRemoteError {
        apiProvider.get().extractConcepts(jobId)
    }

    override suspend fun createSprintFromTextbook(jobId: String): TextbookSprintDto =
        withRemoteError {
            apiProvider.get().createSprintFromTextbook(jobId)
        }
}
