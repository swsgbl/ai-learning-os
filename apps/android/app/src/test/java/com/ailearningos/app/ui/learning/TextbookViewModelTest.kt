package com.ailearningos.app.ui.learning

import androidx.lifecycle.viewModelScope
import com.ailearningos.app.core.AppError
import com.ailearningos.app.core.AppErrorKind
import com.ailearningos.app.data.TextbookGateway
import com.ailearningos.app.data.local.LocalTextbook
import com.ailearningos.app.data.remote.CatalogResourceDto
import com.ailearningos.app.data.remote.ConceptExtractionDto
import com.ailearningos.app.data.remote.ImportJobDto
import com.ailearningos.app.data.remote.ParseResultDto
import com.ailearningos.app.data.remote.TextbookSprintDto
import com.ailearningos.app.testutil.MainDispatcherRule
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.cancel
import kotlinx.coroutines.test.TestScope
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.runCurrent
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import java.io.File

/**
 * 教材导入：服务端后台入库（轮询进度）→ 就绪后取回本机。
 * 失败如实报，不往手机里存东西；本机已有的不重复取。
 */
class TextbookViewModelTest {

    @get:Rule
    val mainDispatcherRule = MainDispatcherRule()

    private val sha = "a".repeat(64)

    private fun job(id: String, status: String, fetched: Int = 0, total: Int = 2) =
        ImportJobDto(id = id, resourceId = "rr_1", status = status, partsTotal = total, partsFetched = fetched)

    private fun ready() = job("ij_1", "ready", fetched = 2)
        .copy(sha256 = sha, sizeBytes = 2048, title = "大书")

    private fun runVm(
        gateway: FakeTextbookGateway,
        block: suspend TestScope.(TextbookViewModel) -> Unit,
    ) = runTest(mainDispatcherRule.testDispatcher.scheduler) {
        val vm = TextbookViewModel(gateway)
        try {
            advanceUntilIdle() // init 里的书架刷新
            block(vm)
        } finally {
            vm.viewModelScope.cancel()
        }
    }

    @Test
    fun `a big book is polled with visible progress and saved to the phone once the server has it`() {
        val gateway = FakeTextbookGateway().apply {
            createResult = job("ij_1", "downloading")
            replies += Result.success(
                job("ij_1", "downloading", fetched = 1).copy(bytesFetched = 3_000_000, bytesTotal = 9_000_000)
            )
            replies += Result.success(ready())
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            // 发起后立刻能看到「服务器入库中 0/2 片」，而不是一个卡住的导入中
            assertEquals(
                "ij_1" to MirrorProgress(partsFetched = 0, partsTotal = 2),
                vm.state.value.downloadProgress.entries.single().toPair(),
            )

            testScheduler.advanceTimeBy(1_000)
            runCurrent()
            assertEquals(
                "ij_1" to MirrorProgress(partsFetched = 1, partsTotal = 2, bytesFetched = 3_000_000, bytesTotal = 9_000_000),
                vm.state.value.downloadProgress.entries.single().toPair(),
            )
            assertTrue(gateway.fetched.isEmpty())

            advanceUntilIdle()
            val state = vm.state.value
            assertEquals(listOf("rr_1"), gateway.created)
            assertEquals(2, gateway.polls)
            assertEquals(listOf("ij_1"), gateway.fetched)
            assertEquals("大书", state.localFiles["ij_1"]?.title)
            assertTrue(state.downloadProgress.isEmpty())
            assertTrue(state.localProgress.isEmpty())
            assertNull(state.error)
            assertTrue(state.notice.orEmpty().contains("已存到本机"))
        }
    }

    @Test
    fun `server progress shows while the import request itself is still waiting`() {
        // 服务端在请求里最多等 20 秒：这期间就从书架上看到字节进度，而不是只停在「导入中…」
        val gate = CompletableDeferred<Unit>()
        val downloading = job("ij_1", "downloading").copy(bytesFetched = 4_000_000, bytesTotal = 9_000_000)
        val gateway = FakeTextbookGateway().apply {
            createResult = ready()
            createGate = gate
            shelfOnCreate += downloading
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            runCurrent()
            assertTrue(vm.state.value.downloadProgress.isEmpty()) // 刚发出：还没到看书架的时候

            testScheduler.advanceTimeBy(1_600)
            runCurrent()
            assertEquals(
                "ij_1" to MirrorProgress(0, 2, bytesFetched = 4_000_000, bytesTotal = 9_000_000),
                vm.state.value.downloadProgress.entries.single().toPair(),
            )
            assertEquals("ij_1", vm.state.value.imports?.single()?.id) // 书架上也出现了这本书

            gate.complete(Unit)
            advanceUntilIdle()
            assertTrue(vm.state.value.downloadProgress.isEmpty())
            assertNotNull(vm.state.value.localFiles["ij_1"])
            assertNull(vm.state.value.error)
        }
    }

    @Test
    fun `an import request that fails leaves no stale progress from the early shelf watch`() {
        val gate = CompletableDeferred<Unit>()
        val gateway = FakeTextbookGateway().apply {
            createResult = ready()
            createGate = gate
            shelfOnCreate += job("ij_1", "downloading")
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            testScheduler.advanceTimeBy(1_600)
            runCurrent()
            assertEquals(1, vm.state.value.downloadProgress.size)

            gate.completeExceptionally(AppError(AppErrorKind.SERVER))
            advanceUntilIdle()
            assertTrue(vm.state.value.downloadProgress.isEmpty())
            assertEquals(AppError(AppErrorKind.SERVER).userMessage, vm.state.value.error)
            assertTrue(gateway.fetched.isEmpty())
        }
    }

    @Test
    fun `a failed download is reported honestly and nothing is saved to the phone`() {
        val gateway = FakeTextbookGateway().apply {
            createResult = job("ij_1", "downloading")
            replies += Result.success(job("ij_1", "failed").copy(error = "分片 b.pdf.1 下载失败（3 轮 × 2 条线路）"))
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            advanceUntilIdle()

            val state = vm.state.value
            assertTrue(gateway.fetched.isEmpty())
            assertEquals("导入没有成功（失败）：分片 b.pdf.1 下载失败（3 轮 × 2 条线路）", state.error)
            assertTrue(state.downloadProgress.isEmpty())
            assertNull(state.busyJobId)
        }
    }

    @Test
    fun `a book already on the phone is not downloaded again`() {
        val gateway = FakeTextbookGateway().apply {
            createResult = ready()
            seedLocal(LocalTextbook("ij_1", sha, 2048, "大书", File("build/ij_1.pdf")))
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            advanceUntilIdle()

            assertTrue(gateway.fetched.isEmpty())
            assertEquals(0, gateway.polls)
            assertEquals("大书", vm.state.value.localFiles["ij_1"]?.title)
        }
    }

    @Test
    fun `a transient poll error does not abort the download`() {
        val gateway = FakeTextbookGateway().apply {
            createResult = job("ij_1", "downloading")
            replies += Result.failure(AppError(AppErrorKind.NETWORK))
            replies += Result.failure(AppError(AppErrorKind.NETWORK))
            replies += Result.success(ready())
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            advanceUntilIdle()

            assertEquals(3, gateway.polls)
            assertEquals(listOf("ij_1"), gateway.fetched)
            assertNull(vm.state.value.error)
        }
    }

    @Test
    fun `repeated poll errors stop waiting and say so`() {
        val gateway = FakeTextbookGateway().apply {
            createResult = job("ij_1", "downloading")
            repeat(3) { replies += Result.failure(AppError(AppErrorKind.NETWORK)) }
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            advanceUntilIdle()

            assertEquals(AppError(AppErrorKind.NETWORK).userMessage, vm.state.value.error)
            assertTrue(gateway.fetched.isEmpty())
            assertTrue(vm.state.value.downloadProgress.isEmpty())
        }
    }

    @Test
    fun `a book the server has but the phone could not save can be saved later from the shelf`() {
        val gateway = FakeTextbookGateway().apply {
            createResult = ready()
            current = ready()
            fetchError = AppError(AppErrorKind.CONFLICT)
        }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            advanceUntilIdle()
            assertEquals(AppError(AppErrorKind.CONFLICT).userMessage, vm.state.value.error)
            assertTrue(vm.state.value.localProgress.isEmpty())
            assertNull(vm.state.value.localFiles["ij_1"])

            gateway.fetchError = null
            vm.cacheToPhone("ij_1")
            advanceUntilIdle()

            assertNotNull(vm.state.value.localFiles["ij_1"])
            assertNull(vm.state.value.error)
        }
    }

    @Test
    fun `a book the server already has shows no download progress line`() {
        val gateway = FakeTextbookGateway().apply { createResult = ready() }
        runVm(gateway) { vm ->
            vm.importResource("rr_1")
            advanceUntilIdle()

            // 服务器已有、当场就绪：不能留一行「服务器入库中 2/2 片」（模拟器实测残留过）
            assertTrue(vm.state.value.downloadProgress.isEmpty())
            assertNotNull(vm.state.value.localFiles["ij_1"])
        }
    }

    @Test
    fun `same-named textbooks are told apart by the edition in their source path`() {
        // 目录形如 学段/学科/人教版-人民教育出版社/年级/书名：同名的书有七八个版本，
        // 书名和学段学科年级全都一样——只有这一段能告诉用户是哪一版
        assertEquals("人教版-人民教育出版社", catalogEdition("初中/生物学/人教版-人民教育出版社/八年级/书.pdf"))
        assertEquals(
            "北师大版-北京师范大学出版社",
            catalogEdition("初中/生物学/北师大版-北京师范大学出版社/八年级/书.pdf_merge_folder/书.pdf.1"), // 分片书多一层目录
        )
        assertEquals("苏教版", catalogEdition("小学/数学/苏教版/一年级/书.pdf")) // 有的只有版本、没有出版社
        // 第三段不是出版社（中考真题集）或路径太短：不猜
        assertNull(catalogEdition("初中数学/中考真题/2018南京市中考数学试题及解析/卷子.pdf"))
        assertNull(catalogEdition("书.pdf"))
        assertNull(catalogEdition(""))
    }

    @Test
    fun `status labels and progress text are written for the reader`() {
        assertEquals("服务器入库中", importStatusLabel("downloading"))
        assertEquals("源文件缺片", importStatusLabel("incomplete_parts"))
        assertEquals("weird", importStatusLabel("weird"))
        assertEquals("服务器入库中 3/12 片", mirrorProgressText(MirrorProgress(3, 12)))
        assertEquals("服务器入库中…", mirrorProgressText(MirrorProgress(0, 0)))
        // 服务端给了字节进度：大书单片也看得见在涨，不会长时间停在「0/1 片」
        assertEquals(
            "服务器入库中 12.3 / 47.2 MB（1/2 片）",
            mirrorProgressText(MirrorProgress(1, 2, bytesFetched = 12_884_901, bytesTotal = 49_449_750)),
        )
        assertEquals(
            "服务器入库中 已下载 12.3 MB（1/2 片）",
            mirrorProgressText(MirrorProgress(1, 2, bytesFetched = 12_884_901)), // 共多少还不知道
        )
        assertEquals(0.26f, MirrorProgress(1, 2, bytesFetched = 12_884_901, bytesTotal = 49_449_750).fraction, 0.01f)
        assertEquals(0.95f, MirrorProgress(2, 2, bytesFetched = 49_449_750, bytesTotal = 49_449_750).fraction, 0.001f)
        assertEquals(0.5f, MirrorProgress(1, 2, bytesFetched = 12_884_901).fraction, 0.001f) // 总数未知：退回按片算
        assertEquals("正在存到本机 45%", localProgressText(45, 100))
        assertEquals("正在存到本机…", localProgressText(10, 0))
        assertEquals("已存到本机 · 12.3 MB · 可离线打开", localReadyText(12_884_901L))
        assertEquals(0.5f, fraction(1, 2))
        assertEquals(0f, fraction(5, 0))
    }
}

private class FakeTextbookGateway : TextbookGateway {
    var createResult: ImportJobDto = ImportJobDto(id = "ij_1", resourceId = "rr_1", status = "ready")
    var current: ImportJobDto = createResult
    val replies = ArrayDeque<Result<ImportJobDto>>()
    val created = mutableListOf<String>()
    val fetched = mutableListOf<String>()
    var polls = 0
    var fetchError: AppError? = null

    /** 发起导入的请求卡在这上面（模拟服务端在请求里等下载）；期间书架上已有这些任务 */
    var createGate: CompletableDeferred<Unit>? = null
    val shelfOnCreate = mutableListOf<ImportJobDto>()
    private val local = mutableMapOf<String, LocalTextbook>()

    /** 服务端书架：导入后这本书就在列表里，状态跟着轮询结果走 */
    private val shelf = mutableListOf<ImportJobDto>()

    fun seedLocal(file: LocalTextbook) {
        local[file.jobId] = file
    }

    private fun upsert(job: ImportJobDto) {
        shelf.replaceAll { if (it.id == job.id) job else it }
        if (shelf.none { it.id == job.id }) shelf += job
    }

    override suspend fun catalogSearch(query: String): List<CatalogResourceDto> = emptyList()

    override suspend fun myImports(): List<ImportJobDto> = shelf.toList()

    override suspend fun createImport(resourceId: String): ImportJobDto {
        created += resourceId
        shelf += shelfOnCreate
        createGate?.await()
        upsert(createResult)
        return createResult
    }

    override suspend fun importJob(jobId: String): ImportJobDto {
        polls += 1
        current = replies.removeFirstOrNull()?.getOrThrow() ?: current
        upsert(current)
        return current
    }

    override fun localFile(jobId: String, sha256: String): LocalTextbook? =
        local[jobId]?.takeIf { it.sha256 == sha256 }

    override suspend fun fetchToLocal(
        jobId: String,
        sha256: String,
        sizeBytes: Long,
        title: String,
        onProgress: (done: Long, total: Long) -> Unit,
    ): LocalTextbook {
        fetchError?.let { throw it }
        fetched += jobId
        onProgress(sizeBytes / 2, sizeBytes)
        onProgress(sizeBytes, sizeBytes)
        return LocalTextbook(jobId, sha256, sizeBytes, title, File("build/$jobId.pdf")).also { local[jobId] = it }
    }

    override suspend fun parseImport(jobId: String, ocrMaxPages: Int?): ParseResultDto =
        error("本测试不涉及解析")

    override suspend fun extractConcepts(jobId: String): ConceptExtractionDto = error("本测试不涉及概念")

    override suspend fun createSprintFromTextbook(jobId: String): TextbookSprintDto = error("本测试不涉及冲刺")
}
