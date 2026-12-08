"""M18-003 用户私有导入 API（审计升级包 Prompt 3 / Phase 2）。

端点：
- POST /api/v1/library/imports —— 从目录条目发起私有导入（Mode B）：
  用户显式声明使用权限（permission_statement 必填 true——审计 02
  §3「用户确认其具有相应使用权限」）；服务端按目录条目的 pin-commit
  拉取分片（**不接受用户传 URL**——SSRF 面收敛到目录事实源），数值序
  逐片限大小，拼接校验 PDF 魔数与 sha256，落对象存储；同 (owner,
  resource) 重复导入幂等返回既有 job，失败态再点一次即重新排队。
- GET  /api/v1/library/imports/{job_id} —— 任务状态（进度与失败原因如实）。
- GET  /api/v1/library/imports/{job_id}/file —— 取回 PDF（客户端缓存到
  本机离线打开；支持 Range 断点续传）。

下载怎么跑（2026-12 真机反馈「手机端下载不了」之后重做）：
- 目录教材的字节对所有用户相同 → 服务端共享镜像缓存，整站一本书只下
  一次（domain/textbook_mirror.py），管理员可整批预取；
- 下载在后台任务里进行、逐块回传字节进度（响应里的 bytes_fetched /
  bytes_total）。请求内最多等 IMPORT_WAIT_SECONDS 秒：绝大多数书
  （< 50 MB）当场 ready；大书带着进度返回，客户端轮询；
- 停在 queued/downloading 的任务在轮询时重新排队——进程重启后没有内存态
  可恢复，这是恢复入口（缓存已完整则立即就绪，不重下）。

安全边界：
- 每次读取校验 owner（blob 私有——key 命名空间不是授权依据）；
- 下载串行 + 大小上限（DEFAULT_MAX_TOTAL_BYTES，env 可收紧）；
- 失败态如实（incomplete_parts/failed 不折算成功）。
"""
from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime
from urllib.parse import quote

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import Response, StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from app.api.routes.auth import current_owner_id, require_user
from app.api.routes.learning import (
    BlueprintBuildRequest,
    ContractCreateRequest,
    GenerateItemsRequest,
    LearningContractRow,
    LearningSprintRow,
    TargetOutcome,
    TextbookSourceRequest,
    build_contract_blueprint,
    confirm_contract,
    create_contract,
    create_sprint,
    generate_items_for_contract,
    import_source_refs_from_textbook,
    publish_question,
)
from app.db.orm import IngestJobRow, ResourceRecordRow
from app.domain.textbook_mirror import RangeNotSatisfiable, parse_byte_range
from app.llm.gateway import ChatMessage, LlmGateway, LlmUnavailable
from app.parsing.chunking import chunk_blocks
from app.parsing.ocr import DEFAULT_MAX_OCR_PAGES
from app.parsing.textbook_mirror import LiveProgress, MirrorTarget, TextbookMirror
from app.repositories.ingest_jobs import WAITING_STATUSES, IngestJobRepository

router = APIRouter(prefix="/api/v1/library", tags=["library"])

#: 请求内等待下载完成的上限（秒）。不贴近网关读超时；超出的书带着进度返回
IMPORT_WAIT_SECONDS = 20.0
#: 状态轮询最多等多久（秒）：等价于长轮询——缓存已完整时一次轮询就看到就绪，
#: 下载中则到点带着最新进度返回
POLL_WAIT_SECONDS = 2.0
_FILE_CHUNK_BYTES = 1024 * 1024


def _now() -> datetime:
    return datetime.now(tz=UTC)


class ImportRequest(BaseModel):
    resource_id: str = Field(min_length=1, max_length=64)
    #: Mode B 权利声明（审计 02 §3）：用户确认对所选内容有合法使用权
    permission_statement: bool


class ImportJobOut(BaseModel):
    id: str
    resource_id: str
    status: str
    parts_total: int
    parts_fetched: int
    sha256: str
    size_bytes: int
    error: str
    #: 书架 UI（M19-004）：教材标题与解析/概念进度态
    title: str = ""
    parse_status: str = ""
    concept_counts: str = ""
    #: 服务器入库中的字节级进度（只在等待下载时有值）：已下载多少、共多少
    #: （共多少 = 目录记的大小，或上游已声明的部分——后面的片没开始就还不全）
    bytes_fetched: int | None = None
    bytes_total: int | None = None


def _job_out(row: IngestJobRow) -> ImportJobOut:
    live: LiveProgress | None = getattr(row, "_live_cache", None)
    return ImportJobOut(
        id=row.id,
        resource_id=row.resource_id,
        status=row.status,
        parts_total=row.parts_total,
        parts_fetched=live.parts_fetched if live is not None else row.parts_fetched,
        sha256=row.sha256,
        size_bytes=row.size_bytes,
        error=row.error,
        title=getattr(row, "_title_cache", "") or getattr(row, "_catalog_title_cache", ""),
        parse_status=getattr(row, "_parse_cache", ""),
        concept_counts=getattr(row, "_concepts_cache", ""),
        bytes_fetched=live.bytes_fetched if live is not None else None,
        bytes_total=live.total_or_known if live is not None else None,
    )


def _track_live(row: IngestJobRow, mirror: TextbookMirror | None) -> IngestJobRow:
    """等待下载的任务带上内存里的实时进度（分片没下完也看得见字节在涨）。"""
    row._live_cache = (  # type: ignore[attr-defined]
        mirror.progress_of(row.resource_id)
        if mirror is not None and row.status in WAITING_STATUSES
        else None
    )
    return row


def _mirror(request: Request) -> TextbookMirror:
    mirror = getattr(request.app.state, "textbook_mirror", None)
    if mirror is None:
        raise HTTPException(status_code=503, detail="对象存储未配置（本部署无私有导入）")
    return mirror


async def _settle(
    mirror: TextbookMirror,
    jobs: IngestJobRepository,
    target: MirrorTarget,
    job_id: str,
    owner: str | None,
    *,
    wait: float,
) -> IngestJobRow | None:
    """保证镜像任务在跑并（至多 wait 秒）等它，返回任务行的最新状态。

    任务已结束而任务行还在等（搭车太晚，错过了就绪回写）就再排一次——
    此时缓存已完整，第二次立即就绪。
    """
    for _ in range(2):
        task = mirror.ensure(target, urgent=True)
        await asyncio.wait({task}, timeout=wait)
        if not task.done():
            break
        if task.cancelled():
            raise HTTPException(status_code=503, detail="导入被中断（服务重启）——请重试")
        cause = task.exception()
        if cause is not None:
            detail = str(cause) or type(cause).__name__
            raise HTTPException(status_code=502, detail=f"导入失败：{detail[:200]}") from cause
        row = await jobs.get_owned(job_id, owner)
        if row is None or row.status not in WAITING_STATUSES:
            break
    return await jobs.get_owned(job_id, owner)


@router.post("/imports", response_model=ImportJobOut, status_code=201)
async def create_import(payload: ImportRequest, request: Request) -> ImportJobOut:
    await require_user(request)
    owner = current_owner_id(request)
    if not payload.permission_statement:
        raise HTTPException(
            status_code=422,
            detail="私有导入需先确认你对所选内容具有合法使用权（permission_statement=true）",
        )
    mirror = _mirror(request)
    if owner is None:
        # 私有导入按用户归属（ingest_jobs.owner_id 非空）——免登录的本地模式做不了
        raise HTTPException(status_code=422, detail="私有导入需要登录后进行（当前部署未开启登录）")
    jobs = IngestJobRepository(request.app.state.sessionmaker)
    async with request.app.state.sessionmaker() as session:
        resource = await session.get(ResourceRecordRow, payload.resource_id)
        if resource is None:
            raise HTTPException(status_code=404, detail="目录条目不存在")
        target = MirrorTarget.from_catalog(resource)
        catalog_title = resource.title

    try:
        target.manifest.validate_continuity()
    except ValueError as cause:
        # 目录层缺口（缺片/重复片）：如实落失败态后拒绝——不虚构完整
        job = await jobs.find(owner, payload.resource_id)
        if job is None:
            job = await jobs.create(
                owner_id=owner, resource_id=payload.resource_id, parts_total=len(target.parts)
            )
        await jobs.mark_failed(job.id, "incomplete_parts", str(cause))
        raise HTTPException(status_code=409, detail=str(cause)) from cause

    # 幂等：同 (owner, resource) 已有 job → 沿用；失败态再点一次 = 重新排队
    job = await jobs.find(owner, payload.resource_id)
    if job is None:
        job = await jobs.create(
            owner_id=owner, resource_id=payload.resource_id, parts_total=len(target.parts)
        )
    elif job.status not in WAITING_STATUSES:
        job = await jobs.reset_for_retry(job.id)  # 已就绪的原样返回
    if job.status == "ready":
        row: IngestJobRow | None = job
    else:
        row = await _settle(mirror, jobs, target, job.id, owner, wait=IMPORT_WAIT_SECONDS)
    if row is None:
        raise HTTPException(status_code=404, detail="导入任务不存在")
    row._catalog_title_cache = catalog_title
    return _job_out(_track_live(row, mirror))


@router.get("/imports", response_model=list[ImportJobOut])
async def list_my_imports(request: Request) -> list[ImportJobOut]:
    """我的教材导入列表（M19-004 书架数据源——最新在前）。

    等待下载的任务顺手重新排队（进程重启后停在那里的任务由此恢复）。
    """
    await require_user(request)
    owner = current_owner_id(request)
    sessionmaker = request.app.state.sessionmaker
    if sessionmaker is None:
        return []
    async with sessionmaker() as session:
        rows = (
            await session.execute(
                select(IngestJobRow)
                .where(IngestJobRow.owner_id == owner)
                .order_by(IngestJobRow.created_at.desc())
            )
        ).scalars().all()
        if not rows:
            return []
        from app.db.orm import ConceptCandidateRow, ResourceRow

        hashes = [row.sha256 for row in rows if row.sha256]
        records: dict[str, ResourceRow] = {}
        counts: dict[str, list[tuple[str, int]]] = {}
        if hashes:
            records = {
                record.content_hash: record
                for record in (
                    await session.execute(
                        select(ResourceRow).where(
                            (ResourceRow.owner_id == owner)
                            & (ResourceRow.content_hash.in_(hashes))
                        )
                    )
                ).scalars()
            }
            if records:
                grouped = (
                    await session.execute(
                        select(
                            ConceptCandidateRow.resource_id,
                            ConceptCandidateRow.status,
                            func.count(),
                        )
                        .where(
                            ConceptCandidateRow.resource_id.in_([r.id for r in records.values()])
                        )
                        .group_by(ConceptCandidateRow.resource_id, ConceptCandidateRow.status)
                    )
                ).all()
                for resource_id, status, count in grouped:
                    counts.setdefault(resource_id, []).append((status, count))
        for row in rows:
            record = records.get(row.sha256)
            if record is not None:
                row._title_cache = record.title
                row._parse_cache = record.parse_status
                row._concepts_cache = " · ".join(f"{s} {c}" for s, c in counts.get(record.id, []))
        # 等待下载的（重新排队要用）+ 还没有书名的（失败/进行中的任务没有 resources 记录，
        # 书名回目录条目拿——不能把内部 id 当书名给人看）
        catalog_ids = {row.resource_id for row in rows if row.status in WAITING_STATUSES}
        catalog_ids |= {row.resource_id for row in rows if not getattr(row, "_title_cache", "")}
        resources = (
            (
                await session.execute(
                    select(ResourceRecordRow).where(ResourceRecordRow.id.in_(catalog_ids))
                )
            )
            .scalars()
            .all()
            if catalog_ids
            else []
        )
        titles = {record.id: record.title for record in resources}
        for row in rows:
            row._catalog_title_cache = titles.get(row.resource_id, "")
    mirror = getattr(request.app.state, "textbook_mirror", None)
    if mirror is not None:
        for resource in resources:
            mirror.ensure(MirrorTarget.from_catalog(resource), urgent=True)
    return [_job_out(_track_live(row, mirror)) for row in rows]


@router.get("/imports/{job_id}", response_model=ImportJobOut)
async def get_import(job_id: str, request: Request) -> ImportJobOut:
    """任务状态（进度如实）。停在等待态的任务在这里重新排队——重启后的恢复入口。"""
    await require_user(request)
    owner = current_owner_id(request)
    jobs = IngestJobRepository(request.app.state.sessionmaker)
    row = await jobs.get_owned(job_id, owner)
    if row is None:
        raise HTTPException(status_code=404, detail="导入任务不存在")
    mirror = getattr(request.app.state, "textbook_mirror", None)
    async with request.app.state.sessionmaker() as session:
        resource = await session.get(ResourceRecordRow, row.resource_id)
    if row.status in WAITING_STATUSES and mirror is not None and resource is not None:
        row = await _settle(
            mirror, jobs, MirrorTarget.from_catalog(resource), job_id, owner, wait=POLL_WAIT_SECONDS
        ) or row
    # 书名始终带上：轮询拿到「已就绪」时 App 直接拿它拼提示（模拟器实测曾显示内部 id）
    row._catalog_title_cache = resource.title if resource is not None else ""
    return _job_out(_track_live(row, mirror))


def _download_name(title: str) -> str:
    """Content-Disposition 文件名：去掉路径分隔符与引号/控制字符，统一以 .pdf 结尾。

    目录标题两种形态都有（单片书带 .pdf、分片组不带）——不带重复后缀。
    """
    cleaned = "".join(
        ch for ch in title if ch not in '\\"/:*?"<>|\r\n\x00' and ord(ch) >= 0x20
    ).strip()
    if cleaned.lower().endswith(".pdf"):
        cleaned = cleaned[:-4].strip()
    return (cleaned[:80] or "textbook") + ".pdf"


def _chunks(data: bytes):
    for offset in range(0, len(data), _FILE_CHUNK_BYTES):
        yield data[offset : offset + _FILE_CHUNK_BYTES]


# HEAD 单独登记并给自己的 operation_id：合成一条 api_route(methods=[GET, HEAD]) 会让
# OpenAPI 里两个方法共用同一个操作 ID（每次生成 schema 都告警）
@router.get("/imports/{job_id}/file")
@router.head("/imports/{job_id}/file", operation_id="head_import_file")
async def download_import_file(job_id: str, request: Request) -> Response:
    """取回已就绪教材的 PDF（App 缓存到本机离线打开）。

    - 逐请求校验 owner；未就绪 409、内容对象已不存在 410；
    - ETag = 内容 sha256（不可变内容，可长缓存）；支持单区间 Range（206/416）。
    """
    await require_user(request)
    owner = current_owner_id(request)
    sessionmaker = request.app.state.sessionmaker
    jobs = IngestJobRepository(sessionmaker)
    job = await jobs.get_owned(job_id, owner)
    if job is None:
        raise HTTPException(status_code=404, detail="导入任务不存在")
    if job.status != "ready" or not job.assembled_object_key:
        raise HTTPException(status_code=409, detail=f"导入未就绪（{job.status}）——文件还不能取回")
    store = getattr(request.app.state, "objects", None)
    if store is None:
        raise HTTPException(status_code=503, detail="对象存储未配置")
    async with sessionmaker() as session:
        catalog = await session.get(ResourceRecordRow, job.resource_id)
    title = catalog.title if catalog is not None else job.resource_id
    try:
        data = await asyncio.to_thread(store.get, job.assembled_object_key)
    except KeyError as cause:
        raise HTTPException(status_code=410, detail="内容对象不存在（可能已删除）——请重新导入") from cause

    etag = f'"{job.sha256}"'
    filename = _download_name(title)
    headers = {
        "Accept-Ranges": "bytes",
        "ETag": etag,
        "Cache-Control": "private, max-age=31536000, immutable",
        "Content-Disposition": f"inline; filename=\"textbook.pdf\"; filename*=UTF-8''{quote(filename)}",
        "X-Content-Type-Options": "nosniff",
    }
    if request.headers.get("if-none-match") == etag:
        return Response(status_code=304, headers=headers)
    try:
        byte_range = parse_byte_range(request.headers.get("range"), len(data))
    except RangeNotSatisfiable as cause:
        raise HTTPException(
            status_code=416,
            detail=str(cause),
            headers={"Content-Range": f"bytes */{len(data)}"},
        ) from cause
    if byte_range is None:
        status_code, body = 200, data
    else:
        status_code = 206
        headers["Content-Range"] = f"bytes {byte_range.start}-{byte_range.end}/{len(data)}"
        body = data[byte_range.start : byte_range.end + 1]
    headers["Content-Length"] = str(len(body))
    if request.method == "HEAD":
        return Response(status_code=status_code, headers=headers)
    return StreamingResponse(
        _chunks(body), status_code=status_code, headers=headers, media_type="application/pdf"
    )


# ---------------------------------------------------------------- 教材解析（M18-004）


class ParseResultOut(BaseModel):
    job_id: str
    status: str  # parsed / needs_ocr / failed
    parser_name: str
    page_count: int
    chunk_count: int
    low_text_pages: int
    #: PDF outline（章节树候选——Prompt 5 course_unit 输入；空 = 无书签）
    toc: list[dict] = []
    #: M19-001 OCR 补文本统计（无 OCR 路径缺省 0）
    ocr_pages_done: int = 0
    ocr_mean_confidence: float = 0.0


@router.post("/imports/{job_id}/parse", response_model=ParseResultOut)
async def parse_import(
    job_id: str, request: Request, ocr_max_pages: int = Query(default=DEFAULT_MAX_OCR_PAGES, ge=1, le=50)
) -> ParseResultOut:
    """解析私有导入的教材（文本型 PDF 首选 PyMuPDF；重跑=整资源幂等替换）。

    扫描页（低文本）如实计入 low_text_pages——占比过半标 needs_ocr
    （OCR 属后续基建，不虚构文本）；outline 透出章节树候选。
    """
    await require_user(request)
    owner = current_owner_id(request)
    async with request.app.state.sessionmaker() as session:
        job = await session.get(IngestJobRow, job_id)
        if job is None or job.owner_id != owner:
            raise HTTPException(status_code=404, detail="导入任务不存在")
        if job.status != "ready" or not job.assembled_object_key:
            raise HTTPException(status_code=409, detail=f"导入未就绪（{job.status}）——无法解析")
        digest = job.sha256
        object_key = job.assembled_object_key

    store = getattr(request.app.state, "objects", None)
    if store is None:
        raise HTTPException(status_code=503, detail="对象存储未配置（本部署无 DATABASE_URL 语义）")
    try:
        data = store.get(object_key)
    except KeyError as cause:
        raise HTTPException(status_code=410, detail="内容对象不存在（可能已删除）") from cause

    registry = getattr(request.app.state, "parsers", None)
    if registry is None:
        raise HTTPException(status_code=503, detail="解析器注册表未配置")
    try:
        parser = registry.select("pdf", prefer="pymupdf")
    except Exception as cause:
        raise HTTPException(status_code=503, detail=f"解析器不可用：{cause}") from cause
    try:
        parsed = await asyncio.to_thread(parser.parse, data, "pdf")
    except Exception as cause:  # ParserError/ParserUnavailable 如实透出
        raise HTTPException(status_code=422, detail=f"解析失败：{type(cause).__name__}: {cause}") from cause

    chunks = chunk_blocks(parsed.blocks)
    from app.domain.license import LicenseState
    from app.domain.resource import ResourceRecord
    from app.repositories.chunks import ChunkRepository
    from app.repositories.resources import ResourceRepository

    resources = ResourceRepository(request.app.state.sessionmaker)
    record = await resources.get_by_hash(digest, owner_id=owner, scoped=True)
    if record is None:
        # 兜底：历史 job（资源登记逻辑上线前导入）即时补登（幂等 by hash）
        record, _dedup = await resources.create(
            ResourceRecord(
                id=f"res_{uuid.uuid4().hex[:20]}",
                media_type="pdf",
                title=job.resource_id,
                content_hash=digest,
                storage_key=object_key,
                size_bytes=job.size_bytes,
                fetched_at=_now(),
                access_state="private_import",
                license_state=LicenseState.UNKNOWN,
                content_type="application/pdf",
            ),
            owner_id=owner,
        )
    repo = ChunkRepository(request.app.state.sessionmaker)
    await repo.replace_chunks(
        record.id,
        chunks,
        parser_name=parsed.parser_name,
        license_state="UNKNOWN",
        url=record.url,
    )
    low_text = int(parsed.metrics.get("low_text_pages", 0))
    needs_ocr = low_text * 2 > max(1, parsed.page_count)
    ocr_metrics: dict = {}
    if needs_ocr:
        # M19-001：低文本页 OCR 补文本（扫描书文本化）——页均置信低于
        # 阈值标 low_ocr_confidence（人工复核信号——不自动驱动题目生成）
        from app.parsing.ocr import OCR_CONFIDENCE_THRESHOLD, OcrUnavailable, ocr_pages

        low_pages = [b.page for b in parsed.blocks if b.type == "page_marker"]
        try:
            ocr_results = await asyncio.to_thread(
                ocr_pages, data, low_pages, max_pages=ocr_max_pages
            )
        except OcrUnavailable as cause:
            raise HTTPException(status_code=503, detail=f"OCR 不可用：{cause}") from cause
        low_conf_pages = [r.page for r in ocr_results if r.mean_confidence < OCR_CONFIDENCE_THRESHOLD]
        ocr_metrics = {
            "ocr_pages_done": len(ocr_results),
            "ocr_pages_requested": len(low_pages),
            "ocr_low_confidence_pages": low_conf_pages,
            "ocr_mean_confidence": round(
                sum(r.mean_confidence for r in ocr_results) / max(1, len(ocr_results)), 3
            ),
        }
        # OCR 文本补进 blocks（页锚点保留）——重判解析态
        ocr_texts = sum(len(r.text) for r in ocr_results)
        effective_low = low_text - sum(1 for r in ocr_results if len(r.text) >= 24)
        needs_ocr = effective_low * 2 > max(1, parsed.page_count)
        parsed.blocks.extend(
            __import__("app.parsing.base", fromlist=["ParsedBlock"]).ParsedBlock(
                type="paragraph", text=r.text, page=r.page
            )
            for r in ocr_results
            if r.text
        )
        chunks = chunk_blocks(parsed.blocks)
        _ = ocr_texts
    status = "needs_ocr" if needs_ocr else "parsed"
    final_metrics = dict(parsed.metrics)
    final_metrics.update(ocr_metrics)
    await resources.set_parse_status(
        record.id, status, parser_name=parsed.parser_name, metrics=final_metrics
    )
    return ParseResultOut(
        job_id=job_id,
        status=status,
        parser_name=parsed.parser_name,
        page_count=parsed.page_count,
        chunk_count=len(chunks),
        low_text_pages=low_text,
        toc=list(parsed.metrics.get("toc", [])),
        ocr_pages_done=ocr_metrics.get("ocr_pages_done", 0),
        ocr_mean_confidence=ocr_metrics.get("ocr_mean_confidence", 0.0),
    )


# ---------------------------------------------------------------- 课程结构（M18-005）


class CourseUnitOut(BaseModel):
    id: str
    sequence: int
    title: str
    unit_type: str
    level: int
    status: str
    page: int
    parent_id: str | None


class StructureOut(BaseModel):
    job_id: str
    resource_id: str
    unit_count: int
    confirmed_count: int
    units: list[CourseUnitOut]


def _unit_out(row) -> CourseUnitOut:
    return CourseUnitOut(
        id=row.id,
        sequence=row.sequence,
        title=row.title,
        unit_type=row.unit_type,
        level=row.level,
        status=row.status,
        page=int((row.anchor or {}).get("page", 0)),
        parent_id=row.parent_id,
    )


async def _owned_ready_job(request: Request, job_id: str, owner):
    from app.db.orm import IngestJobRow as _Job

    async with request.app.state.sessionmaker() as session:
        job = await session.get(_Job, job_id)
        if job is None or job.owner_id != owner:
            raise HTTPException(status_code=404, detail="导入任务不存在")
        if job.status != "ready":
            raise HTTPException(status_code=409, detail=f"导入未就绪（{job.status}）")
        return job


@router.post("/imports/{job_id}/structure", response_model=StructureOut, status_code=201)
async def build_course_structure(job_id: str, request: Request) -> StructureOut:
    """从已解析教材的 outline 生成章节树候选（重跑=整树替换幂等）。

    候选全部 status=candidate——人工确认（confirm 端点）后才成为正式
    结构（审计 Prompt 5：候选不经校验不进入正式路径）。
    """
    await require_user(request)
    owner = current_owner_id(request)
    job = await _owned_ready_job(request, job_id, owner)
    from app.db.orm import CourseUnitRow, ResourceRow
    from app.domain.course_structure import CourseStructureError, toc_to_candidates

    async with request.app.state.sessionmaker() as session:
        record = (
            await session.execute(
                select(ResourceRow).where(
                    (ResourceRow.content_hash == job.sha256)
                    & (ResourceRow.owner_id == owner)
                )
            )
        ).scalar_one_or_none()
        if record is None or record.parse_status not in {"parsed", "needs_ocr"}:
            raise HTTPException(status_code=409, detail="先解析（/parse）再提取结构")
        toc = list((record.parse_metrics or {}).get("toc", []))
        resource_id = record.id
    if not toc:
        raise HTTPException(status_code=409, detail="该教材无 outline（扫描书或无书签）——结构提取需要文本型解析产出")
    try:
        candidates = toc_to_candidates(toc)
    except CourseStructureError as cause:
        raise HTTPException(status_code=422, detail=str(cause)) from cause

    now = _now()
    async with request.app.state.sessionmaker() as session:
        # 整树替换（重提取幂等——旧 confirmed 状态如实丢失，重提取=重建候选）
        olds = (
            await session.execute(select(CourseUnitRow).where(CourseUnitRow.resource_id == resource_id))
        ).scalars().all()
        for row in olds:
            await session.delete(row)
        await session.flush()
        id_by_seq: dict[int, str] = {}
        rows = []
        for cand in candidates:
            unit_id = f"cu_{uuid.uuid4().hex[:22]}"
            id_by_seq[cand.sequence] = unit_id
            rows.append(
                CourseUnitRow(
                    id=unit_id,
                    resource_id=resource_id,
                    parent_id=id_by_seq.get(cand.parent_sequence) if cand.parent_sequence else None,
                    sequence=cand.sequence,
                    title=cand.title[:255],
                    unit_type=cand.unit_type,
                    level=cand.level,
                    status="candidate",
                    anchor=dict(cand.anchor),
                    created_at=now,
                )
            )
        for row in rows:
            session.add(row)
        await session.commit()
        for row in rows:
            await session.refresh(row)
    return StructureOut(
        job_id=job_id,
        resource_id=resource_id,
        unit_count=len(rows),
        confirmed_count=0,
        units=[_unit_out(row) for row in rows],
    )


@router.get("/imports/{job_id}/structure", response_model=StructureOut)
async def get_course_structure(job_id: str, request: Request) -> StructureOut:
    await require_user(request)
    owner = current_owner_id(request)
    job = await _owned_ready_job(request, job_id, owner)
    from app.db.orm import CourseUnitRow, ResourceRow

    async with request.app.state.sessionmaker() as session:
        record = (
            await session.execute(
                select(ResourceRow).where(
                    (ResourceRow.content_hash == job.sha256)
                    & (ResourceRow.owner_id == owner)
                )
            )
        ).scalar_one_or_none()
        if record is None:
            raise HTTPException(status_code=404, detail="结构未提取——先 POST structure")
        rows = (
            await session.execute(
                select(CourseUnitRow)
                .where(CourseUnitRow.resource_id == record.id)
                .order_by(CourseUnitRow.sequence)
            )
        ).scalars().all()
        return StructureOut(
            job_id=job_id,
            resource_id=record.id,
            unit_count=len(rows),
            confirmed_count=sum(1 for r in rows if r.status == "confirmed"),
            units=[_unit_out(r) for r in rows],
        )


@router.post("/imports/{job_id}/structure/{unit_id}/confirm", response_model=CourseUnitOut)
async def confirm_course_unit(job_id: str, unit_id: str, request: Request) -> CourseUnitOut:
    """人工确认候选单元（candidate→confirmed——校验路径）。"""
    await require_user(request)
    owner = current_owner_id(request)
    await _owned_ready_job(request, job_id, owner)
    from app.db.orm import CourseUnitRow

    async with request.app.state.sessionmaker() as session:
        row = await session.get(CourseUnitRow, unit_id)
        if row is None:
            raise HTTPException(status_code=404, detail="单元不存在")
        row.status = "confirmed"
        await session.commit()
        await session.refresh(row)
        return _unit_out(row)


# ---------------------------------------------------------------- 概念候选（M18-006）


class ConceptCandidateOut(BaseModel):
    id: str
    concept_id: str
    canonical_name: str
    subject: str
    description: str
    difficulty: int
    confidence: float
    status: str
    page: int | None


class EdgeCandidateOut(BaseModel):
    id: str
    from_concept: str
    to_concept: str
    relation: str
    confidence: float
    status: str


class ConceptExtractionOut(BaseModel):
    job_id: str
    concept_count: int
    edge_count: int
    dropped: int


_CONCEPT_SYSTEM_PROMPT = (
    "你是课程设计师。根据教材章节树与章节文本样本，提取这本书教授的核心知识概念。"
    "概念是可测试的知识单元（如：一元二次方程、集合的交集）。"
    '输出 JSON：{"concepts": [{"id": "学科:主题", "canonical_name": "中文名", "subject": "学科", '
    '"description": "一句话定义", "difficulty": 1, "confidence": 0.8, "page": 12}], '
    '"edges": [{"from": "概念id", "to": "概念id", "relation": "prerequisite_of", "confidence": 0.7}]}。'
    "id 规则：全小写，学科与主题用冒号分隔，多词连字符（math:quadratic-equation）。"
    "relation 只能是 prerequisite_of/part_of/similar_to/often_confused_with/applies_to；"
    "prerequisite_of 表示 from 是 to 的先修概念。最多 15 个概念。只输出 JSON。"
)


@router.post("/imports/{job_id}/concepts", response_model=ConceptExtractionOut, status_code=201)
async def extract_concept_candidates(job_id: str, request: Request) -> ConceptExtractionOut:
    """LLM 从已解析教材提取概念/边候选（人工确认后经既有 DAG 管道进正式图）。

    幂等：重提取不覆盖已 confirmed/rejected 的候选（确认不被静默丢失）。
    """
    await require_user(request)
    owner = current_owner_id(request)
    job = await _owned_ready_job(request, job_id, owner)
    from app.db.orm import (
        ConceptCandidateRow,
        ConceptEdgeCandidateRow,
        CourseUnitRow,
        ResourceRow,
    )

    async with request.app.state.sessionmaker() as session:
        record = (
            await session.execute(
                select(ResourceRow).where(
                    (ResourceRow.content_hash == job.sha256) & (ResourceRow.owner_id == owner)
                )
            )
        ).scalar_one_or_none()
        if record is None or record.parse_status != "parsed":
            raise HTTPException(status_code=409, detail="先解析（parsed 状态）再提取概念")
        units = (
            await session.execute(
                select(CourseUnitRow)
                .where(CourseUnitRow.resource_id == record.id)
                .order_by(CourseUnitRow.sequence)
                .limit(40)
            )
        ).scalars().all()
        chunks_repo = getattr(request.app.state, "chunks", None)
        chunks = await chunks_repo.list_chunks(record.id) if chunks_repo else []
        resource_id = record.id
    if not chunks:
        raise HTTPException(status_code=409, detail="无解析文本（chunks 空）——概念提取需要文本型解析产出")

    section_lines = [
        f"- {u.title}（第{int((u.anchor or {}).get('page', 0))}页）" for u in units
    ] or ["（无章节树——按文本顺序）"]
    sample_chars = 0
    samples: list[str] = []
    for chunk in chunks[:40]:
        text = str(chunk.get("text", ""))[:400]
        if sample_chars + len(text) > 6000:
            break
        samples.append(text)
        sample_chars += len(text)
    prompt = "章节目录：\n" + "\n".join(section_lines) + "\n\n文本样本：\n" + "\n".join(samples)

    from app.api.routes.me_ai_keys import resolve_user_llm_config
    from app.core.config import get_settings

    settings = get_settings()
    endpoint, api_key, model = settings.llm_endpoint, settings.llm_api_key, settings.llm_model
    personal = await resolve_user_llm_config(request.app, owner)
    if personal:
        endpoint = personal["endpoint"] or endpoint
        api_key = personal["api_key"]
        model = personal["model"] or model
    if not (endpoint and api_key and model):
        raise HTTPException(status_code=422, detail="未配置 LLM——无法提取概念候选")
    gateway = LlmGateway(
        endpoint=endpoint, api_key=api_key, model=model,
        timeout_seconds=settings.llm_timeout_seconds or 30.0,
        ollama_native=settings.llm_provider == "ollama",
    )
    messages = (
        ChatMessage(role="system", content=_CONCEPT_SYSTEM_PROMPT),
        ChatMessage(role="user", content=prompt),
    )
    try:
        raw = await asyncio.to_thread(gateway.chat, messages, temperature=0.2, max_tokens=3000)
    except LlmUnavailable as cause:
        raise HTTPException(status_code=503, detail=f"LLM 调用失败：{cause}") from cause

    from app.domain.concept_candidates import (
        ConceptCandidateError,
        validate_concept_candidate,
        validate_edge_candidate,
    )
    from app.domain.concept_derivation import _parse_json

    parsed = _parse_json(raw)
    if not isinstance(parsed, dict):
        raise HTTPException(status_code=502, detail="LLM 输出不可解析（可重试）")
    dropped = 0
    valid_concepts = []
    for entry in parsed.get("concepts", [])[:30]:
        try:
            valid_concepts.append(validate_concept_candidate(entry))
        except ConceptCandidateError:
            dropped += 1
    known = {c.concept_id for c in valid_concepts}
    valid_edges = []
    for entry in parsed.get("edges", [])[:40]:
        try:
            valid_edges.append(validate_edge_candidate(entry, known))
        except ConceptCandidateError:
            dropped += 1
    if not valid_concepts:
        raise HTTPException(status_code=502, detail=f"概念候选全部未通过校验（丢弃 {dropped}）")

    now = _now()
    async with request.app.state.sessionmaker() as session:
        existing = {
            row.concept_id: row
            for row in (
                await session.execute(
                    select(ConceptCandidateRow).where(ConceptCandidateRow.resource_id == resource_id)
                )
            ).scalars()
        }
        for cand in valid_concepts:
            prior = existing.get(cand.concept_id)
            if prior is not None:
                if prior.status == "candidate":  # 确认/拒绝不被覆盖
                    prior.canonical_name = cand.canonical_name
                    prior.subject = cand.subject
                    prior.description = cand.description
                    prior.difficulty = cand.difficulty
                    prior.confidence = cand.confidence
                    prior.provenance = dict(cand.provenance)
                    prior.updated_at = now
                continue
            session.add(
                ConceptCandidateRow(
                    id=f"cc_{uuid.uuid4().hex[:22]}",
                    resource_id=resource_id,
                    owner_id=owner,
                    concept_id=cand.concept_id,
                    canonical_name=cand.canonical_name,
                    subject=cand.subject,
                    description=cand.description,
                    difficulty=cand.difficulty,
                    confidence=cand.confidence,
                    provenance=dict(cand.provenance),
                    status="candidate",
                    created_at=now,
                    updated_at=now,
                )
            )
        existing_edges = {
            (row.from_concept, row.to_concept, row.relation): row
            for row in (
                await session.execute(
                    select(ConceptEdgeCandidateRow).where(ConceptEdgeCandidateRow.resource_id == resource_id)
                )
            ).scalars()
        }
        for edge in valid_edges:
            key = (edge.from_concept, edge.to_concept, edge.relation)
            if key in existing_edges:
                continue
            session.add(
                ConceptEdgeCandidateRow(
                    id=f"ce_{uuid.uuid4().hex[:22]}",
                    resource_id=resource_id,
                    owner_id=owner,
                    from_concept=edge.from_concept,
                    to_concept=edge.to_concept,
                    relation=edge.relation,
                    confidence=edge.confidence,
                    provenance=dict(edge.provenance),
                    status="candidate",
                    created_at=now,
                    updated_at=now,
                )
            )
        await session.commit()
    return ConceptExtractionOut(
        job_id=job_id,
        concept_count=len(valid_concepts),
        edge_count=len(valid_edges),
        dropped=dropped,
    )


@router.get("/imports/{job_id}/concepts")
async def list_concept_candidates(job_id: str, request: Request) -> dict:
    await require_user(request)
    owner = current_owner_id(request)
    job = await _owned_ready_job(request, job_id, owner)
    from app.db.orm import ConceptCandidateRow, ConceptEdgeCandidateRow, ResourceRow

    async with request.app.state.sessionmaker() as session:
        record = (
            await session.execute(
                select(ResourceRow).where(
                    (ResourceRow.content_hash == job.sha256) & (ResourceRow.owner_id == owner)
                )
            )
        ).scalar_one_or_none()
        if record is None:
            raise HTTPException(status_code=404, detail="候选未提取——先 POST concepts")
        concepts = (
            await session.execute(
                select(ConceptCandidateRow)
                .where(ConceptCandidateRow.resource_id == record.id)
                .order_by(ConceptCandidateRow.confidence.desc())
            )
        ).scalars().all()
        edges = (
            await session.execute(
                select(ConceptEdgeCandidateRow).where(ConceptEdgeCandidateRow.resource_id == record.id)
            )
        ).scalars().all()
        return {
            "concepts": [
                ConceptCandidateOut(
                    id=row.id, concept_id=row.concept_id, canonical_name=row.canonical_name,
                    subject=row.subject, description=row.description, difficulty=row.difficulty,
                    confidence=row.confidence, status=row.status,
                    page=(row.provenance or {}).get("page"),
                ).model_dump()
                for row in concepts
            ],
            "edges": [
                EdgeCandidateOut(
                    id=row.id, from_concept=row.from_concept, to_concept=row.to_concept,
                    relation=row.relation, confidence=row.confidence, status=row.status,
                ).model_dump()
                for row in edges
            ],
        }


async def _set_candidate_status(request: Request, job_id: str, table, row_id: str, owner, status: str):
    job = await _owned_ready_job(request, job_id, owner)
    from app.db.orm import ResourceRow

    async with request.app.state.sessionmaker() as session:
        record = (
            await session.execute(
                select(ResourceRow).where(
                    (ResourceRow.content_hash == job.sha256) & (ResourceRow.owner_id == owner)
                )
            )
        ).scalar_one_or_none()
        if record is None:
            raise HTTPException(status_code=404, detail="候选未提取")
        row = await session.get(table, row_id)
        if row is None or row.resource_id != record.id:
            raise HTTPException(status_code=404, detail="候选不存在")
        row.status = status
        row.updated_at = _now()
        await session.commit()
        await session.refresh(row)
        return row


@router.post("/imports/{job_id}/concepts/{candidate_id}/confirm")
async def confirm_concept_candidate(job_id: str, candidate_id: str, request: Request) -> dict:
    await require_user(request)
    from app.db.orm import ConceptCandidateRow

    row = await _set_candidate_status(
        request, job_id, ConceptCandidateRow, candidate_id, current_owner_id(request), "confirmed"
    )
    return {"id": row.id, "concept_id": row.concept_id, "status": row.status}


@router.post("/imports/{job_id}/concepts/{candidate_id}/reject")
async def reject_concept_candidate(job_id: str, candidate_id: str, request: Request) -> dict:
    await require_user(request)
    from app.db.orm import ConceptCandidateRow

    row = await _set_candidate_status(
        request, job_id, ConceptCandidateRow, candidate_id, current_owner_id(request), "rejected"
    )
    return {"id": row.id, "concept_id": row.concept_id, "status": row.status}


@router.get("/imports/{job_id}/concepts/dag-payload")
async def confirmed_candidates_as_dag_payload(job_id: str, request: Request) -> dict:
    """确认候选 → 既有 DAG 发布端点（admin 全量快照）的入参格式桥。

    返回 {nodes, edges, note}——可直接喂 POST /api/v1/concept-dag/publish；
    边只含 prerequisite_of（正式 DAG 本期唯一消费的类型——其余类型
    候选留待 DAG 模型扩展，如实不混入）。
    """
    await require_user(request)
    owner = current_owner_id(request)
    job = await _owned_ready_job(request, job_id, owner)
    from app.db.orm import ConceptCandidateRow, ConceptEdgeCandidateRow, ResourceRow

    async with request.app.state.sessionmaker() as session:
        record = (
            
                await session.execute(
                    select(ResourceRow).where(
                        (ResourceRow.content_hash == job.sha256) & (ResourceRow.owner_id == owner)
                    )
                )
            
        ).scalar_one_or_none()
        if record is None:
            raise HTTPException(status_code=404, detail="候选未提取")
        confirmed = (
            
                await session.execute(
                    select(ConceptCandidateRow).where(
                        (ConceptCandidateRow.resource_id == record.id)
                        & (ConceptCandidateRow.status == "confirmed")
                    )
                )
            
        ).scalars().all()
        confirmed_edges = (
            
                await session.execute(
                    select(ConceptEdgeCandidateRow).where(
                        (ConceptEdgeCandidateRow.resource_id == record.id)
                        & (ConceptEdgeCandidateRow.status == "confirmed")
                    )
                )
            
        ).scalars().all()
        if not confirmed:
            raise HTTPException(status_code=409, detail="无已确认候选——先 confirm 再构造 DAG 入参")
    confirmed_ids = {row.concept_id for row in confirmed}
    nodes = [
        {
            "id": row.concept_id,
            "canonical_name": row.canonical_name,
            "aliases": [],
            "subject": row.subject,
            "description": row.description,
            "difficulty": row.difficulty,
            "parent_id": None,
            "evidence_ids": [],
        }
        for row in confirmed
    ]
    edges = [
        {
            "prerequisite_id": row.from_concept,
            "concept_id": row.to_concept,
        }
        for row in confirmed_edges
        if row.relation == "prerequisite_of"
        and row.from_concept in confirmed_ids
        and row.to_concept in confirmed_ids
    ]
    return {
        "nodes": nodes,
        "edges": edges,
        "note": f"从教材候选确认生成（{len(nodes)} 概念 / {len(edges)} 先修边）",
    }

# ---------------------------------------------------------------- 教材→冲刺向导（M19-003）


class TextbookSprintOut(BaseModel):
    """从教材一键开冲刺的结果（各步产物——前端直接跳转用）。"""

    contract_id: str
    sprint_id: str
    concept_ids: list[str]
    generated: int
    published: int
    blueprint_complete: bool
    sprint_phase: str


@router.post("/imports/{job_id}/create-sprint", response_model=TextbookSprintOut, status_code=201)
async def create_sprint_from_textbook(job_id: str, request: Request) -> TextbookSprintOut:
    """教材→学习冲刺一键向导（垂直切片 M19-002 的用户面封装）。

    已确认概念 → 建合同+确认 → 来源桥（失败不阻断）→ 生成题（每概念
    4——蓝图 complete 需 4/概念）→ 全部发布 → 蓝图 → 开冲刺。
    幂等：同 (owner, 教材标题) 合同存在即复用；同合同最新冲刺复用。
    """
    await require_user(request)
    owner = current_owner_id(request)
    from app.db.orm import ConceptCandidateRow, IngestJobRow, ResourceRow

    async with request.app.state.sessionmaker() as session:
        job = await session.get(IngestJobRow, job_id)
        if job is None or job.owner_id != owner:
            raise HTTPException(status_code=404, detail="导入任务不存在")
        if job.status != "ready":
            raise HTTPException(status_code=409, detail=f"导入未就绪（{job.status}）")
        record = (
            
                await session.execute(
                    select(ResourceRow).where(
                        (ResourceRow.content_hash == job.sha256)
                        & (ResourceRow.owner_id == owner)
                    )
                )
            
        ).scalar_one_or_none()
        if record is None or record.parse_status != "parsed":
            raise HTTPException(status_code=409, detail="教材未解析（parsed）——先 /parse")
        concepts = (
            
                await session.execute(
                    select(ConceptCandidateRow).where(
                        (ConceptCandidateRow.resource_id == record.id)
                        & (ConceptCandidateRow.status == "confirmed")
                    )
                )
            
        ).scalars().all()
        book_title = record.title[:40]
    if not concepts:
        raise HTTPException(status_code=409, detail="无已确认概念——先 /concepts 提取并 confirm")
    concept_ids = sorted(c.concept_id for c in concepts)
    contract_title = f"教材冲刺 · {book_title}"

    # 合同（幂等：同名同主复用）
    async with request.app.state.sessionmaker() as session:
        existing_contract = (
            
                await session.execute(
                    select(LearningContractRow).where(
                        (LearningContractRow.title == contract_title)
                        & (LearningContractRow.owner_id == owner)
                    )
                )
            
        ).scalar_one_or_none()
    if existing_contract is not None:
        contract_id = existing_contract.id
        if existing_contract.confirmed_at is None:
            await confirm_contract(contract_id, request)
    else:
        created = await create_contract(
            ContractCreateRequest(
                title=contract_title,
                mode="exam_sprint",
                target_outcomes=[
                    TargetOutcome(
                        statement=f"掌握并应用《{book_title}》中的{c.canonical_name}",
                        criteria=f"教材《{book_title}》",
                    )
                    for c in concepts
                ],
                time_budget_hours=48.0,
                pass_criteria="等值后测 ≥ 80 分",
            ),
            request,
        )
        contract_id = created.id
        await confirm_contract(contract_id, request)

    # 来源桥（失败不阻断——题目可以无来源生成，如实）
    try:
        await import_source_refs_from_textbook(contract_id, TextbookSourceRequest(job_id=job_id), request)
    except HTTPException:
        pass

    # 生成 + 发布
    try:
        report = await generate_items_for_contract(
            contract_id, GenerateItemsRequest(concepts=concept_ids, per_concept=4), request
        )
    except HTTPException as cause:
        raise HTTPException(
            status_code=cause.status_code,
            detail=f"题目生成失败（向导中止）：{cause.detail}",
        ) from cause
    published = 0
    for item in report.items:
        try:
            await publish_question(item.item_id, request)
            published += 1
        except HTTPException:
            continue

    blueprint = await build_contract_blueprint(
        contract_id, BlueprintBuildRequest(concepts=concept_ids), request
    )

    # 冲刺（复用最新）
    async with request.app.state.sessionmaker() as session:
        latest_sprint = (
            
                await session.execute(
                    select(LearningSprintRow)
                    .where(LearningSprintRow.contract_id == contract_id)
                    .order_by(LearningSprintRow.created_at.desc())
                    .limit(1)
                )
            
        ).scalar_one_or_none()
    if latest_sprint is not None:
        sprint_id, sprint_phase = latest_sprint.id, latest_sprint.phase
    else:
        sprint = await create_sprint(contract_id, request)
        sprint_id, sprint_phase = sprint.id, sprint.phase
    return TextbookSprintOut(
        contract_id=contract_id,
        sprint_id=sprint_id,
        concept_ids=concept_ids,
        generated=report.generated,
        published=published,
        blueprint_complete=blueprint.complete,
        sprint_phase=sprint_phase,
    )
