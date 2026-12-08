package com.ailearningos.app.ui.learning

import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.Button
import androidx.compose.material3.Icon
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.ailearningos.app.data.remote.CatalogResourceDto
import com.ailearningos.app.data.remote.ImportJobDto
import com.ailearningos.app.ui.common.ErrorView
import com.ailearningos.app.ui.common.LoadingView
import com.ailearningos.app.ui.components.AiosTopBar
import com.ailearningos.app.ui.components.PaperCard
import com.ailearningos.app.ui.components.PillChip
import com.ailearningos.app.ui.components.SectionHeader
import com.ailearningos.app.ui.icons.AiosIcons
import com.ailearningos.app.ui.theme.AiosColors

/**
 * 教材工作台（App/Web 同步）：目录搜索 → 导入 → 我的书架（分态操作：解析/OCR/
 * 概念/一键开冲刺）。服务端权威——本屏只投影。
 *
 * 2026-12：导入后自动把书取回本机（断点续传、校验 sha256），书架上「打开教材」
 * 离线也能用；服务器入库的进度逐片可见，不再是一个卡住的「导入中…」。
 */
@Composable
fun TextbookWorkbenchScreen(viewModel: TextbookViewModel, onBack: () -> Unit) {
    val state by viewModel.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    LaunchedEffect(Unit) { viewModel.refreshShelf() }

    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 4.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        item(key = "topbar") { AiosTopBar(title = "教材工作台", onBack = onBack) }
        item(key = "intro") {
            Text(
                "搜教材目录 → 导入：服务器先把书存进自己的库，再自动存到这台手机，" +
                    "之后离线也能打开；解析后可以一键开学习冲刺。",
                style = MaterialTheme.typography.bodyMedium,
                color = AiosColors.muted,
                modifier = Modifier.padding(horizontal = 6.dp),
            )
        }
        state.error?.let { message ->
            item(key = "error") { MessageLine(message, warning = true, onClick = viewModel::dismissMessages) }
        }
        state.notice?.let { message ->
            item(key = "notice") { MessageLine(message, warning = false, onClick = viewModel::dismissMessages) }
        }

        // ---------- 目录搜索 ----------
        item(key = "search") {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                OutlinedTextField(
                    value = state.query,
                    onValueChange = viewModel::setQuery,
                    placeholder = { Text("搜书名，如：一年级数学") },
                    modifier = Modifier.weight(1f),
                    singleLine = true,
                )
                Button(
                    onClick = viewModel::search,
                    enabled = !state.searching && state.query.isNotBlank(),
                ) { Text(if (state.searching) "…" else "搜索") }
            }
        }
        val results = state.searchResults
        if (results != null) {
            item(key = "results-header") {
                SectionHeader(
                    title = "目录命中 ${results.size} 条",
                    caption = "点「导入」即表示你确认对内容有合法使用权",
                )
            }
            items(results, key = { "result-" + it.id }) { resource ->
                ResultRow(resource = resource, state = state, viewModel = viewModel)
            }
        }

        // ---------- 我的教材 ----------
        item(key = "shelf-header") {
            SectionHeader(title = "我的教材", caption = "存到本机的书离线也能打开")
        }
        val shelf = state.imports
        when {
            shelf == null && state.loadingShelf -> item(key = "shelf-loading") { LoadingView("正在加载我的教材…") }
            shelf == null -> item(key = "shelf-error") {
                ErrorView("我的教材暂时拿不到", onRetry = viewModel::refreshShelf)
            }
            shelf.isEmpty() -> item(key = "shelf-empty") {
                Text(
                    "还没有导入的教材——搜到书后点「导入」（你需确认对内容有合法使用权）",
                    style = MaterialTheme.typography.bodyMedium,
                    color = AiosColors.muted,
                    modifier = Modifier.padding(horizontal = 6.dp, vertical = 12.dp),
                )
            }
            else -> items(shelf, key = { "shelf-" + it.id }) { job ->
                ShelfItem(
                    job = job,
                    state = state,
                    viewModel = viewModel,
                    onOpen = { local ->
                        if (!TextbookPdfOpener.open(context, local.file)) viewModel.noPdfReader()
                    },
                )
            }
        }
    }
}

@Composable
private fun MessageLine(message: String, warning: Boolean, onClick: () -> Unit) {
    // 提示/错误点了就收起（不占着屏幕，也不用另放一个关闭按钮）
    Text(
        message,
        style = MaterialTheme.typography.bodySmall,
        color = if (warning) AiosColors.bad else AiosColors.accentStrong,
        modifier = Modifier
            .fillMaxWidth()
            .clickable(onClick = onClick, onClickLabel = "收起提示")
            .padding(horizontal = 6.dp, vertical = 2.dp),
    )
}

@Composable
private fun ResultRow(resource: CatalogResourceDto, state: TextbookState, viewModel: TextbookViewModel) {
    val existing = state.imports?.firstOrNull { it.resourceId == resource.id }
    // 服务端正在把这本书存进库：进度就地显示——用户点的就是这一行，不用去书架上找
    val mirror = existing?.let { state.downloadProgress[it.id] }
    // 已入库、正在往这台手机上存：同理就地显示（公网上 20 MB 要走一分钟，
    // 不能停在一句「服务器入库中」——真机对生产实测抓到的）
    val fetching = existing?.let { state.localProgress[it.id] }
    val local = existing?.let { state.localFiles[it.id] }
    val busy = state.importingId != null || state.busyJobId != null
    PaperCard(contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp)) {
        Text(
            resource.title,
            style = MaterialTheme.typography.bodyMedium,
            fontWeight = FontWeight.Medium,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
        )
        // 同名的教材有七八个版本：版本-出版社单独一行、加重——用户靠它挑出自己学校用的那本
        catalogEdition(resource.sourcePath)?.let { edition ->
            Text(
                edition,
                style = MaterialTheme.typography.labelSmall,
                fontWeight = FontWeight.Medium,
                color = AiosColors.ink,
            )
        }
        Text(
            listOf(resource.educationStage, resource.subject, resource.grade)
                .filter { it.isNotBlank() }
                .joinToString(" · ")
                .ifEmpty { "未分类" },
            style = MaterialTheme.typography.labelSmall,
            color = AiosColors.muted,
        )
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Text(
                text = resultStatusText(
                    status = existing?.status,
                    mirror = mirror,
                    fetching = fetching,
                    onPhone = local != null,
                    notImported = if (resource.partsCount > 1) "分 ${resource.partsCount} 片下载" else "",
                ),
                style = MaterialTheme.typography.labelSmall,
                color = if (local != null) AiosColors.good else AiosColors.muted,
                modifier = Modifier.weight(1f),
            )
            when (existing?.status) {
                "ready" -> if (fetching == null && local == null) {
                    // 在别的设备上导入过（或上次没取回）：不用翻到书架，这里就能存到本机
                    OutlinedButton(
                        onClick = { viewModel.cacheToPhone(existing.id) },
                        enabled = !busy,
                    ) { Text("存到本机") }
                }
                "queued", "downloading" -> OutlinedButton(onClick = {}, enabled = false) {
                    Text(importStatusLabel(existing.status))
                }
                else -> Button(
                    onClick = { viewModel.importResource(resource.id) },
                    enabled = !busy,
                ) {
                    val importing = state.importingId == resource.id
                    Text(
                        when {
                            importing -> "导入中…"
                            existing != null -> "重试导入"
                            else -> "导入"
                        },
                    )
                }
            }
        }
        val bar = resultProgressFraction(mirror, fetching)
        if (bar != null) {
            LinearProgressIndicator(
                progress = { bar },
                modifier = Modifier.fillMaxWidth().padding(top = 6.dp),
            )
        }
    }
}

/**
 * 搜索结果行上这本书的一句话：没导入过 → 服务器入库中（带进度）→ 正在存到本机 → 已存到本机。
 * [notImported] 是还没导入时给的一句提示（多片的书说明是分片下载），没有就留空。
 */
internal fun resultStatusText(
    status: String?,
    mirror: MirrorProgress?,
    fetching: Pair<Long, Long>?,
    onPhone: Boolean,
    notImported: String = "",
): String = when (status) {
    null -> notImported
    "ready" -> when {
        fetching != null -> localProgressText(fetching.first, fetching.second)
        onPhone -> "已存到本机" // 大小在书架卡片上写着
        else -> "已在我的教材"
    }
    "queued", "downloading" -> mirror?.let { mirrorProgressText(it) } ?: importStatusLabel(status)
    "failed", "incomplete_parts" -> "上次导入没有成功"
    else -> ""
}

/** 这一行进度条的比例：服务器入库中按入库算，取回本机按取回算，都不在进行就没有条。 */
internal fun resultProgressFraction(mirror: MirrorProgress?, fetching: Pair<Long, Long>?): Float? = when {
    mirror != null -> mirror.fraction
    fetching != null -> fraction(fetching.first, fetching.second)
    else -> null
}

@Composable
private fun ShelfItem(
    job: ImportJobDto,
    state: TextbookState,
    viewModel: TextbookViewModel,
    onOpen: (com.ailearningos.app.data.local.LocalTextbook) -> Unit,
) {
    val busy = state.busyJobId == job.id
    val local = state.localFiles[job.id]
    val mirror = state.downloadProgress[job.id]
    val fetching = state.localProgress[job.id]
    val parsed = job.parseStatus == "parsed"
    val needsOcr = job.parseStatus == "needs_ocr"
    PaperCard {
        Text(
            job.title.ifBlank { job.resourceId },
            style = MaterialTheme.typography.bodyLarge,
            fontWeight = FontWeight.Medium,
            maxLines = 2,
            overflow = TextOverflow.Ellipsis,
        )
        Row(horizontalArrangement = Arrangement.spacedBy(6.dp), verticalAlignment = Alignment.CenterVertically) {
            PillChip(
                importStatusLabel(job.status),
                color = if (job.status == "ready") AiosColors.accentSoft else AiosColors.surface2,
                contentColor = if (job.status == "ready") AiosColors.accentStrong else AiosColors.muted,
            )
            if (job.parseStatus.isNotBlank()) PillChip(parseLabel(job.parseStatus))
            if (job.sizeBytes > 0) {
                Text("${formatMegabytes(job.sizeBytes)} MB", style = MaterialTheme.typography.labelSmall, color = AiosColors.muted)
            }
        }
        if (job.conceptCounts.isNotBlank()) {
            Text("概念（${job.conceptCounts}）", style = MaterialTheme.typography.labelSmall)
        }
        when {
            mirror != null -> {
                Text(mirrorProgressText(mirror), style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
                LinearProgressIndicator(
                    progress = { mirror.fraction },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
            fetching != null -> {
                Text(localProgressText(fetching.first, fetching.second), style = MaterialTheme.typography.bodySmall, color = AiosColors.muted)
                LinearProgressIndicator(
                    progress = { fraction(fetching.first, fetching.second) },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
            local != null -> Text(
                localReadyText(local.sizeBytes),
                style = MaterialTheme.typography.bodySmall,
                color = AiosColors.good,
            )
            job.status == "ready" -> Text(
                "已在我方服务器入库，还没存到这台手机",
                style = MaterialTheme.typography.bodySmall,
                color = AiosColors.muted,
            )
            job.error.isNotBlank() -> Text(
                job.error.take(100),
                style = MaterialTheme.typography.labelSmall,
                color = AiosColors.bad,
            )
        }
        Row(
            modifier = Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            when {
                local != null -> Button(onClick = { onOpen(local) }) {
                    Icon(AiosIcons.BookOpen, contentDescription = null, modifier = Modifier.size(16.dp))
                    Spacer(Modifier.width(4.dp))
                    Text("打开教材")
                }
                job.status == "ready" && fetching == null -> OutlinedButton(
                    onClick = { viewModel.cacheToPhone(job.id) },
                    enabled = !busy,
                ) { Text("存到本机") }
                job.status == "failed" || job.status == "incomplete_parts" -> Button(
                    onClick = { viewModel.importResource(job.resourceId) },
                    enabled = !busy,
                ) { Text("重试导入") }
            }
            if (job.status == "ready" && job.parseStatus.isBlank()) {
                OutlinedButton(enabled = !busy, onClick = { viewModel.parseJob(job.id, ocr = false) }) { Text("解析") }
            }
            if (needsOcr) {
                OutlinedButton(enabled = !busy, onClick = { viewModel.parseJob(job.id, ocr = true) }) { Text("OCR 解析") }
            }
            if (parsed) {
                OutlinedButton(enabled = !busy, onClick = { viewModel.extractConcepts(job.id) }) { Text("提取概念") }
                Button(enabled = !busy, onClick = { viewModel.createSprint(job.id) }) { Text("一键开冲刺") }
            }
        }
    }
}

/** 进度条用的比例（总数未知时按 0 算——只转圈不下结论）。 */
internal fun fraction(done: Long, total: Long): Float =
    if (total <= 0) 0f else (done.toDouble() / total).toFloat().coerceIn(0f, 1f)

/**
 * 来源路径里「版本-出版社」那一段（目录形如 学段/学科/人教版-人民教育出版社/年级/书名）。
 * 同名的教材有七八个版本，书名和学段学科年级全都一样，只有这一段能告诉用户是哪一版。
 * 第三段里没有「版」就不猜（中考真题集那几条的第三段不是出版社）。
 */
internal fun catalogEdition(sourcePath: String): String? =
    sourcePath.split("/").getOrNull(2)?.trim()?.takeIf { it.contains("版") }

/** 服务器入库的进度文案：有字节进度就说「已下载 / 共多少」，没有就只报片数。 */
internal fun mirrorProgressText(progress: MirrorProgress): String {
    val parts = if (progress.partsTotal > 0) "${progress.partsFetched}/${progress.partsTotal} 片" else ""
    val suffix = if (parts.isEmpty()) "" else "（$parts）"
    val bytes = progress.bytesFetched
    val total = progress.bytesTotal
    return when {
        bytes == null -> if (parts.isEmpty()) "服务器入库中…" else "服务器入库中 $parts"
        total == null || total <= 0 -> "服务器入库中 已下载 ${formatMegabytes(bytes)} MB$suffix"
        else -> "服务器入库中 ${formatMegabytes(bytes)} / ${formatMegabytes(total)} MB$suffix"
    }
}

internal fun localProgressText(done: Long, total: Long): String =
    if (total > 0) "正在存到本机 ${(fraction(done, total) * 100).toInt()}%" else "正在存到本机…"

internal fun localReadyText(sizeBytes: Long): String =
    "已存到本机 · ${formatMegabytes(sizeBytes)} MB · 可离线打开"

private fun parseLabel(status: String): String = when (status) {
    "parsed" -> "已解析"
    "needs_ocr" -> "扫描书"
    "pending" -> "待解析"
    else -> status
}
