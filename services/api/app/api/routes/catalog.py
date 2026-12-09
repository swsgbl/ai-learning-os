"""M18-001 课程目录 API（审计升级包 Prompt 1 / Phase 1）。

端点（审计包 03 §4 API outline 的 catalog 子集）：
- POST /api/v1/catalog/sync-runs —— 管理员触发目录同步（Mode A：元数据
  与外链，绝不下载 blob）；幂等（同 commit 重跑全 unchanged）；
- GET  /api/v1/catalog/search —— 目录搜索（q/学段/学科/年级过滤）；
- GET  /api/v1/catalog/resources/{id} —— 条目详情（含许可状态与外链）。

安全边界：
- 同步与整批预取走 require_admin（目录事实源是管理操作——普通用户只读）；
- tree 抓取经 httpx（可注入 transport 打桩；GitHub API 域名 allowlist
  固定 api.github.com——SSRF 面收敛为常量，不接受任意 URL 注入）；
- 未知许可条目 permission=metadata_only（审计 02 §3）——响应不含
  任何内容承诺，仅外链。
"""
from __future__ import annotations

import contextlib
import uuid
from datetime import UTC, datetime, timedelta

import httpx
from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from app.api.routes.auth import require_admin, require_user
from app.db.orm import (
    CatalogSyncRunRow,
    ContentPermissionRow,
    ResourceProviderRow,
    ResourceRecordRow,
)
from app.domain.catalog import SYNC_COUNTERS, CatalogSyncError, summarize_sync
from app.domain.textbook_mirror import prefetch_sort_key
from app.parsing.textbook_mirror import MirrorTarget, PrefetchBusyError, TextbookMirror

router = APIRouter(prefix="/api/v1/catalog", tags=["catalog"])

#: GitHub API 域（SSRF allowlist——不接受调用方传入的任意 base）
_GITHUB_API = "https://api.github.com"
_CHINATEXTBOOK_REPO = "TapXWorld/ChinaTextbook"
_RAW_BASE = "https://raw.githubusercontent.com/TapXWorld/ChinaTextbook"

_PROVIDER_ID = "rp_chinatextbook"
_PROVIDER_NAME = "ChinaTextbook"


def _now() -> datetime:
    return datetime.now(tz=UTC)


def _sized(base: dict, key: str, value: int | None) -> dict:
    """大小只在 tree 给了的时候记——没给不虚构 0（导入进度条靠它算「共多少」）。"""
    return {**base, key: value} if value is not None else base


# ---------------------------------------------------------------- 同步（管理员）


class SyncRunRequest(BaseModel):
    provider: str = Field(default=_PROVIDER_NAME, max_length=64)


class SyncRunOut(BaseModel):
    id: str
    provider: str
    commit_sha: str
    status: str
    counters: dict[str, int]
    error: str = ""


def _fetch_tree(
    branch: str = "main", *, transport: httpx.BaseTransport | None = None, timeout: float = 60.0
) -> tuple[str, list[tuple[str, str, int | None]]]:
    """GitHub branch HEAD SHA + 递归 tree（blob 清单）。

    返回 (commit_sha, [(path, blob_id, size)])。HTTPS-only 固定域；
    失败抛 httpx.HTTPError（调用方转 502 如实，不虚构目录）。
    """
    with httpx.Client(
        transport=transport,
        timeout=timeout,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "aios-catalog-sync"},
        trust_env=True,
    ) as client:
        # 默认分支动态解析（live 实测：ChinaTextbook 是 master——不硬编码）
        repo_resp = client.get(f"{_GITHUB_API}/repos/{_CHINATEXTBOOK_REPO}")
        repo_resp.raise_for_status()
        effective_branch = branch if branch != "main" else repo_resp.json()["default_branch"]
        branch_resp = client.get(f"{_GITHUB_API}/repos/{_CHINATEXTBOOK_REPO}/branches/{effective_branch}")
        branch_resp.raise_for_status()
        commit_sha = branch_resp.json()["commit"]["sha"]
        tree_resp = client.get(
            f"{_GITHUB_API}/repos/{_CHINATEXTBOOK_REPO}/git/trees/{commit_sha}",
            params={"recursive": "1"},
        )
        tree_resp.raise_for_status()
        tree = tree_resp.json()
        if tree.get("truncated"):
            raise httpx.HTTPError("tree truncated（仓库过大——需分页策略，拒绝部分目录）")
        blobs = [
            (node["path"], node["sha"], node.get("size"))
            for node in tree.get("tree", [])
            if node.get("type") == "blob"
        ]
        return commit_sha, blobs


async def _ensure_provider(session) -> ResourceProviderRow:
    row = (
        await session.execute(
            select(ResourceProviderRow).where(ResourceProviderRow.name == _PROVIDER_NAME)
        )
    ).scalar_one_or_none()
    if row is not None:
        return row
    row = ResourceProviderRow(
        id=_PROVIDER_ID,
        name=_PROVIDER_NAME,
        base_url=f"https://github.com/{_CHINATEXTBOOK_REPO}",
        provider_type="git_tree",
        sync_adapter="github_tree",
        policy_default="metadata_only",
        enabled=True,
        created_at=_now(),
    )
    session.add(row)
    await session.flush()
    return row


#: 同步本身只要几秒；running 超过这么久的记录，是进程重启或异常退出留下的。
_ABANDONED_AFTER = timedelta(hours=1)
_ABANDONED_ERROR = "同步没有走到头（进程中断），记录在此收尾"


async def _close_abandoned_runs(session) -> None:
    """把先前留在 running 的记录标成 failed；刚开始的（一小时内）不动。"""
    abandoned = (
        await session.execute(
            select(CatalogSyncRunRow).where(
                CatalogSyncRunRow.status == "running",
                CatalogSyncRunRow.started_at < _now() - _ABANDONED_AFTER,
            )
        )
    ).scalars().all()
    for run in abandoned:
        run.status = "failed"
        run.error = _ABANDONED_ERROR
        run.finished_at = _now()


async def _mark_failed(sessionmaker, run_id: str, detail: str) -> None:
    """把同步记录标成 failed；记录本身写不下去（库不可用）时以原始失败为准，不盖掉它。"""
    with contextlib.suppress(Exception):
        async with sessionmaker() as session:
            run = await session.get(CatalogSyncRunRow, run_id)
            if run is None or run.status != "running":
                return
            run.status = "failed"
            run.error = detail[:500]
            run.finished_at = _now()
            await session.commit()


def _failure_detail(cause: Exception) -> str:
    """写进记录的原因：接口错误用它给用户看的说明；其它异常只记类型名（不把内部信息写进库）。"""
    detail = getattr(cause, "detail", None)
    return (str(detail) if isinstance(detail, str) else type(cause).__name__)[:500]


@router.post("/sync-runs", response_model=SyncRunOut, status_code=201)
async def create_sync_run(payload: SyncRunRequest, request: Request) -> SyncRunOut:
    """目录同步（Mode A）：pin 快照 → tree 归一化 → 幂等 upsert。"""
    await require_admin(request)
    if payload.provider != _PROVIDER_NAME:
        raise HTTPException(status_code=422, detail=f"未知 provider（本期仅 {_PROVIDER_NAME}）")
    run_id = f"csr_{uuid.uuid4().hex[:22]}"
    sessionmaker = request.app.state.sessionmaker
    async with sessionmaker() as session:
        provider = await _ensure_provider(session)
        await _close_abandoned_runs(session)
        session.add(
            CatalogSyncRunRow(
                id=run_id,
                provider_id=provider.id,
                commit_sha="",
                status="running",
                counters_json={},
                started_at=_now(),
            )
        )
        await session.commit()
    # 记录已经以 running 落库：之后任何一步失败都要把它标成 failed。以前只有「抓取失败」一条路会标，
    # 校验失败、落库失败、意料之外的异常都会留下永远的 running（生产上留过一条 2026-10-23 的）。
    try:
        return await _sync(sessionmaker, run_id)
    except Exception as cause:
        await _mark_failed(sessionmaker, run_id, _failure_detail(cause))
        raise


async def _sync(sessionmaker, run_id: str) -> SyncRunOut:
    """抓目录 → 归一化 → 幂等 upsert；失败原样上抛（调用方负责把记录标成 failed）。"""
    try:
        commit_sha, blobs = _fetch_tree()
    except (httpx.HTTPError, KeyError) as cause:
        raise HTTPException(status_code=502, detail=f"目录抓取失败：{type(cause).__name__}") from cause

    try:
        outcome = summarize_sync(_PROVIDER_NAME, commit_sha, blobs)
    except CatalogSyncError as cause:
        raise HTTPException(status_code=422, detail=str(cause)) from cause

    counters = dict(outcome.counters)
    async with sessionmaker() as session:
        provider = await _ensure_provider(session)
        existing = {
            row.source_path: row
            for row in (
                await session.execute(
                    select(ResourceRecordRow).where(ResourceRecordRow.provider_id == provider.id)
                )
            ).scalars()
        }
        seen_paths: set[str] = set()
        now = _now()
        # 两阶段：records 全部落库（flush 拿到 FK 依赖行）再挂 permissions
        # ——单阶段混插会因 autoflush 时序触发 FK violation（生产实测）
        pending_permissions: list[tuple[str, dict]] = []
        for entry in outcome.entries:
            seen_paths.add(entry.source_path)
            raw_url = f"{_RAW_BASE}/{commit_sha}/{entry.source_path}"
            parts_manifest = [
                _sized({"part_index": p.part_index, "source_path": p.source_path}, "size", p.size_bytes)
                for p in entry.parts
            ]
            metadata = _sized({"source_blob_count": len(entry.parts)}, "size_bytes", entry.size_bytes)
            prior = existing.get(entry.source_path)
            if prior is None:
                record_id = f"rr_{uuid.uuid4().hex[:22]}"
                session.add(
                    ResourceRecordRow(
                        id=record_id,
                        provider_id=provider.id,
                        source_path=entry.source_path,
                        source_url=raw_url,
                        title=entry.title,
                        title_normalized=entry.title.lower(),
                        education_stage=entry.education_stage,
                        subject=entry.subject,
                        grade=entry.grade,
                        semester=entry.semester,
                        volume=entry.volume,
                        edition_hint=entry.edition_hint,
                        mime_type=entry.mime_type,
                        source_commit_sha=commit_sha,
                        parts_json=parts_manifest,
                        metadata_json=metadata,
                        created_at=now,
                        updated_at=now,
                    )
                )
                pending_permissions.append(
                    (record_id, {"status": provider.policy_default})
                )
                counters["created"] = counters.get("created", 0) + 1
            elif prior.source_commit_sha != commit_sha or (
                entry.size_bytes is not None and "size_bytes" not in (prior.metadata_json or {})
            ):
                # commit 变了，或者同一 commit 但旧目录没记大小（书架进度条要有「共多少」）
                prior.source_commit_sha = commit_sha
                prior.source_url = raw_url
                prior.parts_json = parts_manifest
                prior.metadata_json = metadata
                prior.updated_at = now
                counters["updated"] = counters.get("updated", 0) + 1
            else:
                counters["unchanged"] = counters.get("unchanged", 0) + 1
        await session.flush()  # records 先落库（FK 依赖就绪）
        for record_id, permission_kwargs in pending_permissions:
            session.add(
                ContentPermissionRow(
                    id=f"cp_{uuid.uuid4().hex[:22]}",
                    resource_id=record_id,
                    updated_at=now,
                    notes="目录模式默认（来源无逐资源授权清单——审计 02 §2/§3）",
                    **permission_kwargs,
                )
            )
        # 源侧消失的条目（树里已删）：unavailable 如实（不删本地记录——历史引用）
        counters["unavailable"] = counters.get("unavailable", 0) + len(
            set(existing.keys()) - seen_paths
        )
        run = await session.get(CatalogSyncRunRow, run_id)
        assert run is not None
        run.commit_sha = commit_sha
        run.status = "succeeded"
        run.counters_json = {k: counters.get(k, 0) for k in SYNC_COUNTERS}
        run.finished_at = now
        provider_row = await session.get(ResourceProviderRow, provider.id)
        assert provider_row is not None
        provider_row.last_checked_at = now
        await session.commit()
    return SyncRunOut(
        id=run_id,
        provider=_PROVIDER_NAME,
        commit_sha=commit_sha,
        status="succeeded",
        counters=run.counters_json,
    )


# ---------------------------------------------------------------- 检索（登录用户）


class ResourceOut(BaseModel):
    id: str
    provider: str
    source_path: str
    source_url: str
    title: str
    education_stage: str
    subject: str
    grade: str
    semester: str
    volume: str
    edition_hint: str
    mime_type: str
    parts_count: int
    source_commit_sha: str
    permission_status: str
    license_spdx: str
    attribution_text: str


async def _resource_out(session, row: ResourceRecordRow) -> ResourceOut:
    permission = (
        await session.execute(
            select(ContentPermissionRow).where(ContentPermissionRow.resource_id == row.id)
        )
    ).scalar_one_or_none()
    provider = await session.get(ResourceProviderRow, row.provider_id)
    return ResourceOut(
        id=row.id,
        provider=provider.name if provider else "",
        source_path=row.source_path,
        source_url=row.source_url,
        title=row.title,
        education_stage=row.education_stage,
        subject=row.subject,
        grade=row.grade,
        semester=row.semester,
        volume=row.volume,
        edition_hint=row.edition_hint,
        mime_type=row.mime_type,
        parts_count=len(row.parts_json or []),
        source_commit_sha=row.source_commit_sha,
        permission_status=permission.status if permission else "unknown",
        license_spdx=permission.license_spdx if permission else "",
        attribution_text=permission.attribution_text if permission else "",
    )


@router.get("/search", response_model=list[ResourceOut])
async def search_catalog(
    request: Request,
    q: str = Query(default="", max_length=120),
    stage: str = Query(default="", max_length=32),
    subject: str = Query(default="", max_length=64),
    grade: str = Query(default="", max_length=32),
    limit: int = Query(default=50, ge=1, le=200),
) -> list[ResourceOut]:
    """目录搜索（结构化抽词 + 剩余文本 LIKE + 相关度排序）。

    中文查询没有空格（用户实测：真机搜「一年级数学」返回空）——按
    空格分词拆不开。利用目录归一化词表（学科/学段/年级）从查询中
    抽取结构词转元数据过滤，剩余文本做 title/path LIKE：
    - 「一年级数学」→ grade=一年级 + subject=数学 + 无剩余 → 精确命中
    - 「线性代数」→ 无结构词 → 整串 LIKE（既有行为）
    - 「人教版数学」→ subject=数学 + 剩余「人教版」LIKE
    排序：title 命中多的在前。
    """
    await require_user(request)
    import re as _re

    from app.domain.catalog import SUBJECT_HINTS

    remainder = q.strip()
    subject_filter = ""
    grade_filter = ""
    # 最长优先抽取（「高等数学」先于「数学」）
    for word in sorted(SUBJECT_HINTS, key=len, reverse=True):
        if word in remainder:
            subject_filter = word
            remainder = remainder.replace(word, " ").strip()
            break
    grade_match = _re.search(
        r"[一二三四五六七八九]年级|初三|高三|必修[一二三\d]+|选择性必修", remainder
    )
    if grade_match:
        grade_filter = grade_match.group(0)
        remainder = remainder.replace(grade_filter, " ").strip()
    tokens = [tok.lower() for tok in _re.split(r"\s+", remainder) if tok]

    async with request.app.state.sessionmaker() as session:
        query = select(ResourceRecordRow)
        for tok in tokens:
            query = query.where(
                func.lower(ResourceRecordRow.title).contains(tok)
                | func.lower(ResourceRecordRow.source_path).contains(tok)
            )
        if subject_filter:
            query = query.where(ResourceRecordRow.subject == subject_filter)
        if grade_filter:
            # grade 归一化来自目录段——「七年级」常只在文件名（grade 字段空），
            # 抽词过滤须回退 path 命中（用户实测：搜「七年级」0 条）
            query = query.where(
                ResourceRecordRow.grade.contains(grade_filter)
                | ResourceRecordRow.source_path.contains(grade_filter)
            )
        if stage:
            query = query.where(ResourceRecordRow.education_stage == stage)
        if subject:
            query = query.where(ResourceRecordRow.subject == subject)
        if grade:
            query = query.where(ResourceRecordRow.grade.contains(grade))
        rows = (
            (
                await session.execute(
                    query.order_by(ResourceRecordRow.source_path).limit(min(limit * 3, 400))
                )
            )
            .scalars()
            .all()
        )

        def relevance(row: ResourceRecordRow) -> tuple[int, int]:
            title_lower = row.title.lower()
            title_hits = sum(1 for tok in tokens if tok in title_lower)
            path_hits = sum(1 for tok in tokens if tok in row.source_path.lower())
            return (-title_hits, -path_hits)

        ranked = sorted(rows, key=relevance)[:limit] if (tokens or not q.strip()) else rows[:limit]
        return [await _resource_out(session, row) for row in ranked]


@router.get("/resources/{resource_id}", response_model=ResourceOut)
async def get_resource(resource_id: str, request: Request) -> ResourceOut:
    await require_user(request)
    async with request.app.state.sessionmaker() as session:
        row = await session.get(ResourceRecordRow, resource_id)
        if row is None:
            raise HTTPException(status_code=404, detail="目录条目不存在")
        return await _resource_out(session, row)


# ---------------------------------------------------------------- 整批预取（管理员）


class PrefetchRequest(BaseModel):
    #: 空 = 全部学段 / 全部学科
    stage: str = Field(default="", max_length=32)
    subject: str = Field(default="", max_length=64)
    #: 0 = 不限
    limit: int = Field(default=0, ge=0, le=5000)


class PrefetchRunOut(BaseModel):
    id: str
    #: running / done / cancelled / interrupted（服务重启带走的是 interrupted）
    status: str
    stage: str
    subject: str
    total: int
    #: 已处理的本数（命中缓存与失败都算）
    done: int
    cached: int
    failed: int
    bytes_done: int
    current: dict | None = None
    errors: list[dict] = []
    started_at: str = ""
    finished_at: str = ""


def _prefetch_out(run, mirror: TextbookMirror) -> PrefetchRunOut:
    current = dict(run.current) if run.current else None
    if current is not None and run.status == "running":
        # 在下那一本的实时进度只在内存里（下载线程逐块上报）——展示时并进来
        live = mirror.progress_of(current["resource_id"])
        if live is not None:
            current["parts_fetched"] = live.parts_fetched
            current["bytes_fetched"] = live.bytes_fetched
            current["bytes_total"] = live.total_or_known
    return PrefetchRunOut(
        id=run.id,
        status=run.status,
        stage=run.stage,
        subject=run.subject,
        total=run.total,
        done=run.done,
        cached=run.cached,
        failed=run.failed,
        bytes_done=run.bytes_done,
        current=current,
        errors=list(run.errors),
        started_at=run.started_at,
        finished_at=run.finished_at,
    )


def _mirror(request: Request) -> TextbookMirror:
    mirror = getattr(request.app.state, "textbook_mirror", None)
    if mirror is None:
        raise HTTPException(status_code=503, detail="对象存储未配置（本部署无教材镜像）")
    return mirror


@router.post("/prefetch-runs", response_model=PrefetchRunOut, status_code=201)
async def create_prefetch_run(payload: PrefetchRequest, request: Request) -> PrefetchRunOut:
    """整批预取：把目录教材顺序下载进服务端共享缓存。

    之后的流程全是「我方服务器 → 顾客手机」：顾客搜索 → 取回 → 缓存到本机，
    不再依赖顾客导入时现去 GitHub 拉（现网实测代理上游断了就全体失败）。
    已入库的书瞬间跳过——同一批重跑即续传。
    """
    await require_admin(request)
    mirror = _mirror(request)
    async with request.app.state.sessionmaker() as session:
        query = select(ResourceRecordRow).where(ResourceRecordRow.provider_id == _PROVIDER_ID)
        if payload.stage:
            query = query.where(ResourceRecordRow.education_stage == payload.stage)
        if payload.subject:
            query = query.where(ResourceRecordRow.subject == payload.subject)
        rows = (await session.execute(query)).scalars().all()
    ordered = sorted(
        rows,
        key=lambda row: prefetch_sort_key(row.education_stage, row.subject, row.source_path),
    )
    if payload.limit:
        ordered = ordered[: payload.limit]
    targets = [MirrorTarget.from_catalog(row) for row in ordered]
    try:
        run = await mirror.start_prefetch(targets, stage=payload.stage, subject=payload.subject)
    except PrefetchBusyError as cause:
        raise HTTPException(status_code=409, detail=str(cause)) from cause
    return _prefetch_out(run, mirror)


@router.get("/prefetch-runs/latest", response_model=PrefetchRunOut)
async def get_latest_prefetch_run(request: Request) -> PrefetchRunOut:
    await require_admin(request)
    mirror = _mirror(request)
    run = await mirror.latest_prefetch()
    if run is None:
        raise HTTPException(status_code=404, detail="还没有跑过整批预取")
    return _prefetch_out(run, mirror)


@router.get("/prefetch-runs/{run_id}", response_model=PrefetchRunOut)
async def get_prefetch_run(run_id: str, request: Request) -> PrefetchRunOut:
    await require_admin(request)
    mirror = _mirror(request)
    run = await mirror.load_prefetch(run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="预取任务不存在")
    return _prefetch_out(run, mirror)


@router.post("/prefetch-runs/{run_id}/cancel", response_model=PrefetchRunOut)
async def cancel_prefetch_run(run_id: str, request: Request) -> PrefetchRunOut:
    """取消整批预取：正在下的那一本下完就停（可能有用户在搭车），已入库的不动。"""
    await require_admin(request)
    mirror = _mirror(request)
    current = await mirror.load_prefetch(run_id)
    if current is None:
        raise HTTPException(status_code=404, detail="预取任务不存在")
    return _prefetch_out(await mirror.cancel_prefetch() or current, mirror)

