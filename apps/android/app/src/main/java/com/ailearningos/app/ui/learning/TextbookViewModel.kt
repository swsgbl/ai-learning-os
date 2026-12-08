package com.ailearningos.app.ui.learning

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.TextbookGateway
import com.ailearningos.app.data.local.LocalTextbook
import com.ailearningos.app.data.remote.CatalogResourceDto
import com.ailearningos.app.data.remote.ImportJobDto
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.Locale

/** 服务器入库一本书的实时进度：分片数 + 字节数（字节是服务端逐块回传的）。 */
data class MirrorProgress(
    val partsFetched: Int,
    val partsTotal: Int,
    val bytesFetched: Long? = null,
    val bytesTotal: Long? = null,
) {
    /**
     * 进度条比例：有字节进度按字节算，否则按片。总数未知记 0（不下结论）；
     * 入库中最多走到 95%——「共多少」可能还没算全，就绪了才算下完。
     */
    val fraction: Float
        get() = when {
            bytesFetched != null && bytesTotal != null && bytesTotal > 0 ->
                (bytesFetched.toDouble() / bytesTotal).toFloat().coerceIn(0f, MAX_SHOWN)
            partsTotal > 0 -> (partsFetched.toDouble() / partsTotal).toFloat().coerceIn(0f, MAX_SHOWN)
            else -> 0f
        }

    private companion object {
        const val MAX_SHOWN = 0.95f
    }
}

internal fun ImportJobDto.mirrorProgress(): MirrorProgress =
    MirrorProgress(partsFetched, partsTotal, bytesFetched, bytesTotal)

/** 教材工作台状态（M20-001）：目录搜索 + 我的书架 + 分态操作 + 取回本机。 */
data class TextbookState(
    val query: String = "",
    val searching: Boolean = false,
    val searchResults: List<CatalogResourceDto>? = null,
    val imports: List<ImportJobDto>? = null,
    val loadingShelf: Boolean = true,
    val busyJobId: String? = null,
    val importingId: String? = null,
    /** 服务端入库进度：任务 id → 实时进度 */
    val downloadProgress: Map<String, MirrorProgress> = emptyMap(),
    /** 取回本机的进度：任务 id → (已取回字节, 总字节) */
    val localProgress: Map<String, Pair<Long, Long>> = emptyMap(),
    /** 已缓存到本机的教材：任务 id → 文件 */
    val localFiles: Map<String, LocalTextbook> = emptyMap(),
    val notice: String? = null,
    val error: String? = null,
)

/**
 * 教材→学习链路（M20-001）：搜索目录 → 导入 → 解析/OCR → 概念提取 →
 * 一键开冲刺（向导端点一次完成后六步）。
 *
 * 2026-12：导入不再卡着一个请求等整本书。[importResource] 让服务端把书
 * 放进共享缓存（后台进行，这里轮询进度），就绪后自动取回本机——之后离线
 * 也能打开。
 */
class TextbookViewModel(
    private val textbook: TextbookGateway,
) : ViewModel() {

    private val _state = MutableStateFlow(TextbookState())
    val state: StateFlow<TextbookState> = _state.asStateFlow()

    private var searchJob: Job? = null

    init {
        refreshShelf()
    }

    fun setQuery(value: String) {
        _state.value = _state.value.copy(query = value)
    }

    fun dismissMessages() {
        _state.value = _state.value.copy(error = null, notice = null)
    }

    fun search() {
        val query = _state.value.query.trim()
        if (query.isEmpty()) return
        searchJob?.cancel()
        searchJob = viewModelScope.launch {
            _state.value = _state.value.copy(searching = true, error = null)
            try {
                val results = textbook.catalogSearch(query)
                _state.value = _state.value.copy(searching = false, searchResults = results)
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AppError) {
                _state.value = _state.value.copy(searching = false, error = cause.userMessage)
            } catch (_: Throwable) {
                _state.value = _state.value.copy(
                    searching = false,
                    error = AppError(AppErrorKind.UNEXPECTED).userMessage,
                )
            }
        }
    }

    fun refreshShelf() {
        viewModelScope.launch {
            _state.update { it.copy(loadingShelf = true) }
            val imports = try {
                textbook.myImports()
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (_: Throwable) {
                null
            }
            // 书架列表拿不到时保留已知的本机缓存——不能因为一次刷新失败就把
            // 「已存到本机」的书说成没有
            _state.update { state ->
                state.copy(
                    loadingShelf = false,
                    imports = imports,
                    localFiles = if (imports != null) localFilesOf(imports) else state.localFiles,
                )
            }
        }
    }

    /**
     * 点「导入」（也是失败后的重试）：服务端把书下载进共享缓存——小书当场
     * 就绪，大书轮询进度；就绪后取回本机。
     */
    fun importResource(resourceId: String) = launchAction(busyKey = resourceId, importingId = resourceId) {
        val job = coroutineScope {
            // 发起导入的请求里服务端最多等 20 秒。这期间从书架列表里找这本书的
            // 等待任务，照常显示服务器入库进度——不能只让按钮停在「导入中…」
            val early = launch { watchShelf(resourceId) }
            try {
                textbook.createImport(resourceId)
            } finally {
                early.cancel()
            }
        }
        _state.update { it.copy(busyJobId = job.id) }
        mergeIntoShelf(job)
        val ready = when (job.status) {
            "ready" -> job
            "queued", "downloading" -> awaitMirror(job)
            else -> {
                reportImportFailure(job)
                null
            }
        }
        ready?.let { cacheLocally(it) }
    }

    /** 发起导入的请求还没回来时：从书架列表里找到这本书的等待任务，把它的进度显示出来。 */
    private suspend fun watchShelf(resourceId: String) {
        var tracked: String? = null
        try {
            delay(EARLY_POLL_DELAY_MS)
            while (true) {
                val shelf = try {
                    textbook.myImports()
                } catch (cancellation: CancellationException) {
                    throw cancellation
                } catch (_: Throwable) {
                    null // 这一路只是提前看进度：拿不到不影响导入本身
                }
                val waiting = shelf?.firstOrNull { it.resourceId == resourceId && it.status in MIRROR_WAITING }
                if (shelf != null) {
                    // 书架也跟着刷新：新任务要出现在「我的教材」里，进度才有地方显示
                    if (waiting != null) tracked = waiting.id
                    _state.update {
                        it.copy(
                            imports = shelf,
                            localFiles = localFilesOf(shelf),
                            downloadProgress = when {
                                waiting != null -> it.downloadProgress + (waiting.id to waiting.mirrorProgress())
                                // 已经不在等待态（比如服务端下完了）：进度行先收掉
                                tracked != null -> it.downloadProgress - tracked
                                else -> it.downloadProgress
                            },
                        )
                    }
                }
                delay(POLL_INTERVAL_MS)
            }
        } finally {
            // 请求回来了（成功或失败）：这条提前看到的进度交给后面的流程——不留残行
            tracked?.let { id -> _state.update { it.copy(downloadProgress = it.downloadProgress - id) } }
        }
    }

    /** 已就绪但本机还没有（上次没取回就退出了页面）：现在取回。 */
    fun cacheToPhone(jobId: String) = launchAction(busyKey = jobId) {
        val job = textbook.importJob(jobId)
        mergeIntoShelf(job)
        if (job.status == "ready") {
            cacheLocally(job)
        } else {
            reportImportFailure(job)
        }
    }

    /** 打开本机缓存的教材：文件交给系统阅读器（页面层做）。 */
    fun openLocal(jobId: String): LocalTextbook? = _state.value.localFiles[jobId]

    /** 手机上没有能打开 PDF 的应用：如实提示（教材已在本机，装了阅读器随时能开）。 */
    fun noPdfReader() {
        _state.update {
            it.copy(error = "这台手机上没有能打开 PDF 的应用——装一个 PDF 阅读器就能打开（教材已经存到本机）")
        }
    }

    fun parseJob(jobId: String, ocr: Boolean) = launchAction(busyKey = jobId) {
        val result = textbook.parseImport(jobId, if (ocr) 15 else null)
        _state.update {
            it.copy(
                notice = when {
                    result.status == "parsed" -> "解析完成：${result.chunkCount} 个文本块 / ${result.pageCount} 页"
                    result.status == "needs_ocr" && result.ocrPagesDone > 0 ->
                        "OCR ${result.ocrPagesDone} 页（置信 ${result.ocrMeanConfidence}）——扫描书分批解析中"
                    else -> "扫描书（${result.lowTextPages} 低文本页）——点 OCR 解析分批处理"
                },
            )
        }
    }

    fun extractConcepts(jobId: String) = launchAction(busyKey = jobId) {
        val result = textbook.extractConcepts(jobId)
        _state.update {
            it.copy(notice = "提取 ${result.conceptCount} 个概念候选——请在 Web 端确认后一键开冲刺（或直接尝试一键开冲刺）")
        }
    }

    fun createSprint(jobId: String) = launchAction(busyKey = jobId) {
        val result = textbook.createSprintFromTextbook(jobId)
        _state.update {
            it.copy(
                notice = "冲刺已创建：${result.generated} 题已生成发布，蓝图" +
                    (if (result.blueprintComplete) "完整" else "部分") +
                    "——到「学习冲刺」开始前测",
            )
        }
    }

    /** 轮询服务端入库进度直到就绪/失败；失败或等太久如实报错并返回 null。 */
    private suspend fun awaitMirror(first: ImportJobDto): ImportJobDto? {
        var job = first
        var polls = 0
        var stumbles = 0
        // 进度行只在真正等待服务端下载期间存在——就绪或失败都会在下面收掉
        _state.update {
            it.copy(downloadProgress = it.downloadProgress + (job.id to job.mirrorProgress()))
        }
        while (job.status == "queued" || job.status == "downloading") {
            if (++polls > MAX_POLLS) {
                val progress = job.mirrorProgress()
                _state.update {
                    it.copy(
                        downloadProgress = it.downloadProgress - job.id,
                        error = "服务器还在入库这本大书（${progress.partsFetched}/${progress.partsTotal} 片）——" +
                            "稍后到「我的教材」点「存到本机」继续",
                    )
                }
                return null
            }
            delay(POLL_INTERVAL_MS)
            val fresh = try {
                textbook.importJob(job.id)
            } catch (cancellation: CancellationException) {
                throw cancellation
            } catch (cause: AppError) {
                // 偶发抖动不算失败：拿着上一次的进度接着轮询
                if (++stumbles >= MAX_STUMBLES) {
                    _state.update {
                        it.copy(downloadProgress = it.downloadProgress - job.id, error = cause.userMessage)
                    }
                    return null
                }
                null
            }
            if (fresh != null) {
                stumbles = 0
                job = fresh
                mergeIntoShelf(job)
            }
            _state.update {
                it.copy(downloadProgress = it.downloadProgress + (job.id to job.mirrorProgress()))
            }
        }
        _state.update { it.copy(downloadProgress = it.downloadProgress - job.id) }
        if (job.status != "ready") {
            mergeIntoShelf(job)
            reportImportFailure(job)
            return null
        }
        mergeIntoShelf(job)
        return job
    }

    /**
     * 把任务的最新状态并进书架。搜索结果那一行是从书架上找这本书的：
     * 书在请求里当场就绪时，不等书架刷新就得让它知道「已入库、正在往这台手机上存」——
     * 否则取回的整段时间里那一行停在「服务器入库中」（公网上 20 MB 要走一分钟）。
     */
    private fun mergeIntoShelf(job: ImportJobDto) {
        _state.update { state ->
            val shelf = state.imports ?: return@update state
            val known = shelf.any { it.id == job.id }
            state.copy(imports = if (known) shelf.map { if (it.id == job.id) job else it } else shelf + job)
        }
    }

    private fun reportImportFailure(job: ImportJobDto) {
        _state.update {
            it.copy(
                downloadProgress = it.downloadProgress - job.id,
                error = "导入没有成功（${importStatusLabel(job.status)}）：" +
                    job.error.take(120).ifBlank { "可以再点一次「导入」重试" },
            )
        }
    }

    private suspend fun cacheLocally(job: ImportJobDto) {
        val title = job.title.ifBlank { job.resourceId }
        textbook.localFile(job.id, job.sha256)?.let { local ->
            _state.update { it.copy(localFiles = it.localFiles + (job.id to local)) }
            return
        }
        val total = job.sizeBytes
        _state.update { it.copy(localProgress = it.localProgress + (job.id to (0L to total))) }
        val local = try {
            textbook.fetchToLocal(job.id, job.sha256, total, title) { done, _ ->
                _state.update { it.copy(localProgress = it.localProgress + (job.id to (done to total))) }
            }
        } catch (cause: Throwable) {
            // 没取回来就把进度收掉——不能留着一个其实没在走的「正在存到本机 0%」
            _state.update { it.copy(localProgress = it.localProgress - job.id) }
            throw cause
        }
        _state.update {
            it.copy(
                localFiles = it.localFiles + (job.id to local),
                localProgress = it.localProgress - job.id,
                notice = "「${title}」已存到本机（${formatMegabytes(local.sizeBytes)} MB），可离线打开",
            )
        }
    }

    /** 书架上哪些任务在本机已有校验过的缓存（纯读盘，顺手在刷新书架时算）。 */
    private fun localFilesOf(imports: List<ImportJobDto>?): Map<String, LocalTextbook> =
        imports.orEmpty()
            .filter { it.status == "ready" }
            .associate { it.id to textbook.localFile(it.id, it.sha256) }
            .mapNotNull { (id, local) -> local?.let { id to it } }
            .toMap()

    private fun launchAction(
        busyKey: String? = null,
        importingId: String? = null,
        block: suspend () -> Unit,
    ): Job = viewModelScope.launch {
        _state.update { it.copy(busyJobId = busyKey, importingId = importingId, error = null, notice = null) }
        try {
            block()
        } catch (cancellation: CancellationException) {
            throw cancellation
        } catch (cause: AppError) {
            _state.update { it.copy(error = cause.userMessage) }
        } catch (_: Throwable) {
            _state.update { it.copy(error = AppError(AppErrorKind.UNEXPECTED).userMessage) }
        } finally {
            _state.update { it.copy(busyJobId = null, importingId = null) }
            refreshShelf()
        }
    }

    private companion object {
        const val POLL_INTERVAL_MS = 1_000L

        /** 发起导入后过一会儿再看书架：给服务端一点时间把任务建出来 */
        const val EARLY_POLL_DELAY_MS = 1_500L

        /** 服务端还在把书下载进缓存的状态 */
        val MIRROR_WAITING = setOf("queued", "downloading")

        /** 最多轮询这么多次（约 10 分钟）：更大的书让用户稍后从书架继续 */
        const val MAX_POLLS = 600

        /** 连续这么多次拿不到状态才算失败（偶发网络抖动不中断） */
        const val MAX_STUMBLES = 3
    }
}

/** 导入任务状态的中文说法（书架/搜索结果共用） */
internal fun importStatusLabel(status: String): String = when (status) {
    "queued" -> "排队中"
    "downloading" -> "服务器入库中"
    "assembled" -> "已拼接"
    "ready" -> "已入库"
    "incomplete_parts" -> "源文件缺片"
    "failed" -> "失败"
    else -> status
}

internal fun formatMegabytes(bytes: Long): String =
    String.format(Locale.US, "%.1f", bytes / 1_048_576.0)
