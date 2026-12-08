"""目录教材共享镜像的后台下载器。

lifespan 拥有恰一个实例（挂 app.state.textbook_mirror——与 ParseWorker 同款
单进程部署假设，零模块级单例）。职责：
- 同一 (目录条目, commit) 同时只下载一份：后来的请求搭同一个任务；
- 进度逐片写回所有等待它的 ingest_jobs（App 轮询 GET /imports/{id} 即见）；
- 完成后 PDF 写共享缓存（先 PDF 后元数据），再把等待的任务逐个置就绪；
- 进程重启后停在 queued/downloading 的任务没有内存态可恢复——轮询方调
  ensure() 重新排队（缓存已完整则直接就绪，不重下）；
- 管理员整批预取（PrefetchRun）：逐本顺序入库，状态持久化在对象存储，
  单本失败不中断整批；用户点播优先于预取。
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import tempfile
import threading
import uuid
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.domain.ingest import PartManifest
from app.domain.resource import ResourceRecord
from app.domain.textbook_mirror import (
    CACHE_ROOT,
    CacheMeta,
    MirrorError,
    PartFetcher,
    PartFetchError,
    cache_keys,
    outbound_routes,
    read_cache_meta,
    write_cache,
)
from app.repositories.ingest_jobs import IngestJobRepository
from app.repositories.resources import ResourceRepository
from app.storage.objectstore import ObjectStore

logger = logging.getLogger(__name__)

_PREFETCH_ROOT = f"{CACHE_ROOT}/_prefetch"
_LATEST_KEY = f"{_PREFETCH_ROOT}/latest.json"
#: 每 processed 这么多本落一次盘（重启后进度不丢太多）
_SAVE_EVERY = 5
_MAX_RECORDED_ERRORS = 50


class PrefetchBusyError(RuntimeError):
    """已有整批预取在运行（同一时间只跑一批）。"""


def _catalog_size(value: Any) -> int | None:
    """目录里记下的字节数（同步时来自 git tree）；没有或不像数字就是 None。"""
    try:
        size = int(value)
    except (TypeError, ValueError):
        return None
    return size if size > 0 else None


@dataclass(frozen=True, slots=True)
class MirrorTarget:
    """一次镜像下载的输入快照（目录条目的不可变部分——下载线程不持有 ORM 行）。"""

    resource_id: str
    commit_sha: str
    title: str
    source_url: str
    parts: tuple[tuple[int, str], ...]
    #: 整本书的字节数（目录同步记下的；旧目录条目没有就是 None）
    size_bytes: int | None = None

    @classmethod
    def from_catalog(cls, row: Any) -> MirrorTarget:
        parts = row.parts_json or [{"part_index": 1, "source_path": row.source_path}]
        sizes = [_catalog_size(part.get("size")) for part in parts]
        total = _catalog_size((row.metadata_json or {}).get("size_bytes"))
        if total is None and sizes and all(size is not None for size in sizes):
            total = sum(sizes)  # type: ignore[arg-type]
        return cls(
            resource_id=row.id,
            commit_sha=row.source_commit_sha,
            title=row.title,
            source_url=row.source_url or "",
            parts=tuple((int(p["part_index"]), p["source_path"]) for p in parts),
            size_bytes=total,
        )

    @property
    def manifest(self) -> PartManifest:
        return PartManifest(entries=self.parts)


@dataclass(frozen=True, slots=True)
class LiveProgress:
    """正在入库的那本书的实时进度（只在内存里——下载线程写、请求协程读整个对象）。"""

    parts_fetched: int
    parts_total: int
    bytes_fetched: int
    #: 目录记下的整本书大小（有就是定值）
    bytes_total: int | None = None
    #: 上游逐片声明的大小累加（目录没记大小时，后面的片开始了才知道）
    bytes_known: int = 0

    @property
    def total_or_known(self) -> int | None:
        """给用户看的「共多少」：目录的定值优先，其次上游已声明的部分。"""
        return self.bytes_total if self.bytes_total is not None else (self.bytes_known or None)


@dataclass
class PrefetchRun:
    """整批预取的运行状态（落对象存储 {CACHE_ROOT}/_prefetch/{id}.json）。"""

    id: str
    status: str  # running / done / cancelled / interrupted
    stage: str
    subject: str
    total: int = 0
    #: 已处理的本数（命中缓存 + 失败都算）
    done: int = 0
    cached: int = 0
    failed: int = 0
    bytes_done: int = 0
    current: dict | None = None
    errors: list[dict] = field(default_factory=list)
    started_at: str = ""
    finished_at: str = ""


def _now_iso() -> str:
    return datetime.now(tz=UTC).isoformat(timespec="seconds")


def default_fetcher_factory() -> Callable[[], PartFetcher]:
    """生产装配：每次下载新建 PartFetcher（线路粘性不跨书共享）。

    出网代理 LIBRARY_OUTBOUND_PROXY 显式优先，回落 LLM_OUTBOUND_PROXY
    （同一部署隧道）。代理不通时 PartFetcher 自动换直连重试——2026-12 现网
    实测该代理上游断开时，容器直连 raw.githubusercontent.com 是通的。
    """

    def build() -> PartFetcher:
        proxy = os.environ.get("LIBRARY_OUTBOUND_PROXY") or os.environ.get("LLM_OUTBOUND_PROXY")
        return PartFetcher(routes=outbound_routes(proxy or None))

    return build


class TextbookMirror:
    def __init__(
        self,
        jobs: IngestJobRepository,
        resources: ResourceRepository,
        store: ObjectStore,
        fetcher_factory: Callable[[], PartFetcher],
        *,
        tmp_dir: Path | None = None,
        max_concurrent: int = 3,
    ) -> None:
        self._jobs = jobs
        self._resources = resources
        self._store = store
        self._fetcher_factory = fetcher_factory
        self._tmp_dir = tmp_dir
        self._slots = asyncio.Semaphore(max_concurrent)
        self._tasks: dict[str, asyncio.Task[CacheMeta]] = {}
        #: 在下条目的实时进度（下载线程写、请求读——读方拿整个不可变对象，赋值原子）
        self._progress: dict[str, LiveProgress] = {}
        #: 用户点播触发的任务（或搭了预取班车的）——预取循环给它们让路
        self._urgent: set[asyncio.Task[CacheMeta]] = set()
        self._prefetch: asyncio.Task[None] | None = None
        self._prefetch_run: PrefetchRun | None = None

    # ------------------------------------------------------------ 下载

    def ensure(self, target: MirrorTarget, *, urgent: bool = False) -> asyncio.Task[CacheMeta]:
        """保证 target 的镜像任务在跑，返回可 await 的任务。

        缓存已完整时任务立即以 CacheMeta 结束，并顺带把该条目全部等待中的
        导入任务置就绪。同 (条目, commit) 的并发请求拿到的是同一个任务。
        """
        pdf_key, _ = cache_keys(target.resource_id, target.commit_sha)
        task = self._tasks.get(pdf_key)
        if task is None or task.done():
            if task is not None and not task.cancelled() and task.exception() is not None:
                logger.warning("教材镜像任务上次失败，重新排队：%s", task.exception())
            task = asyncio.get_running_loop().create_task(self._run(target))
            task.add_done_callback(self._log_failure)
            self._tasks[pdf_key] = task
        if urgent:
            self._urgent.add(task)
        return task

    def is_active(self, target: MirrorTarget) -> bool:
        task = self._tasks.get(cache_keys(target.resource_id, target.commit_sha)[0])
        return task is not None and not task.done()

    async def _run(self, target: MirrorTarget) -> CacheMeta:
        meta = await self.cached(target)
        if meta is not None:
            await self._finish_waiting(target, meta)
            return meta
        await self._jobs.set_progress(target.resource_id, parts_fetched=0)
        # 协作式取消：下载线程在下完当前这一片时看到 stop 就收手（线程杀不掉）
        stop = threading.Event()
        loop = asyncio.get_running_loop()
        async with self._slots:
            fd, name = tempfile.mkstemp(prefix="textbook-", suffix=".pdf", dir=self._tmp_dir)
            path = Path(name)
            pdf_key = cache_keys(target.resource_id, target.commit_sha)[0]
            try:
                os.close(fd)
                self._progress[pdf_key] = LiveProgress(
                    parts_fetched=0, parts_total=len(target.parts), bytes_fetched=0,
                    bytes_total=target.size_bytes,
                )
                await asyncio.to_thread(self._fetch_into, target, path, loop, stop)
                meta = await asyncio.to_thread(self._store_cached, target, path)
            except PartFetchError as cause:
                status = "incomplete_parts" if cause.missing_part else "failed"
                await self._jobs.fail_waiting(target.resource_id, status, str(cause))
                raise
            except (MirrorError, OSError, ValueError) as cause:
                await self._jobs.fail_waiting(target.resource_id, "failed", f"镜像入库失败：{cause}")
                raise
            except asyncio.CancelledError:
                stop.set()
                await self._jobs.fail_waiting(
                    target.resource_id, "failed", "下载被中断（服务重启）——请重试"
                )
                raise
            finally:
                self._progress.pop(pdf_key, None)
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    logger.warning("临时文件清理失败：%s", path.name)
        await self._finish_waiting(target, meta)
        return meta

    async def cached(self, target: MirrorTarget) -> CacheMeta | None:
        return await asyncio.to_thread(
            read_cache_meta, self._store, target.resource_id, target.commit_sha
        )

    def _fetch_into(self, target: MirrorTarget, path: Path, loop, stop: threading.Event) -> None:
        """下载线程体：分片流式写盘；字节进度留在内存，分片进度回传事件循环写库。"""
        pending: list[asyncio.Future] = []
        pdf_key = cache_keys(target.resource_id, target.commit_sha)[0]

        def on_progress(done: int, _total: int) -> None:
            current = self._progress.get(pdf_key)
            if current is not None:
                self._progress[pdf_key] = replace(current, parts_fetched=done)
            future = asyncio.run_coroutine_threadsafe(
                self._jobs.set_progress(target.resource_id, parts_fetched=done), loop
            )
            pending.append(future)

        def on_bytes(position: int, known: int | None) -> None:
            current = self._progress.get(pdf_key)
            if current is not None:
                self._progress[pdf_key] = replace(
                    current,
                    bytes_fetched=position,
                    bytes_known=known or 0,
                    # 目录记的大小与实际对不上（不该发生）：不硬报百分比，改用上游声明的
                    bytes_total=(
                        None
                        if current.bytes_total is not None and position > current.bytes_total
                        else current.bytes_total
                    ),
                )

        with path.open("wb") as dest:
            self._fetcher_factory().fetch(
                commit_sha=target.commit_sha, manifest=target.manifest, dest=dest,
                on_progress=on_progress, on_bytes=on_bytes, should_stop=stop.is_set,
            )
        for future in pending:
            future.result(timeout=30)  # 进度全部落库再继续（异常在这里浮出）

    def _store_cached(self, target: MirrorTarget, path: Path) -> CacheMeta:
        return write_cache(
            self._store, target.resource_id, target.commit_sha, path.read_bytes(),
            title=target.title, parts_total=len(target.parts), fetched_at=_now_iso(),
        )

    async def _finish_waiting(self, target: MirrorTarget, meta: CacheMeta) -> None:
        """镜像就绪 → 该条目全部等待中的导入任务置就绪并登记 resources。"""
        pdf_key, _ = cache_keys(target.resource_id, target.commit_sha)
        for job in await self._jobs.waiting(target.resource_id):
            row = await self._jobs.finalize(
                job.id, sha256=meta.sha256, size_bytes=meta.size_bytes, object_key=pdf_key,
                owner_scope="catalog_shared",
            )
            if row is None:
                continue
            from app.domain.license import LicenseState

            await self._resources.create(
                ResourceRecord(
                    id=f"res_{uuid.uuid4().hex[:20]}",
                    media_type="pdf",
                    title=meta.title or target.resource_id,
                    content_hash=meta.sha256,
                    storage_key=pdf_key,
                    size_bytes=meta.size_bytes,
                    fetched_at=datetime.now(tz=UTC),
                    url=target.source_url,
                    access_state="private_import",
                    # 用户在点「导入」时声明了使用权——许可状态仍未知，如实
                    license_state=LicenseState.UNKNOWN,
                    content_type="application/pdf",
                ),
                owner_id=row.owner_id,
            )

    @staticmethod
    def _log_failure(task: asyncio.Task[CacheMeta]) -> None:
        if task.cancelled():
            return
        cause = task.exception()
        if cause is not None:
            logger.warning("教材镜像任务失败：%s", cause)
    # ------------------------------------------------------------ 整批预取

    @property
    def prefetch_active(self) -> bool:
        return self._prefetch is not None and not self._prefetch.done()

    async def start_prefetch(
        self, targets: Sequence[MirrorTarget], *, stage: str = "", subject: str = ""
    ) -> PrefetchRun:
        if self.prefetch_active:
            raise PrefetchBusyError("已有整批预取在运行——先取消或等它结束")
        run = PrefetchRun(
            id=f"pfr_{uuid.uuid4().hex[:18]}",
            status="running",
            stage=stage,
            subject=subject,
            total=len(targets),
            started_at=_now_iso(),
        )
        self._prefetch_run = run
        await asyncio.to_thread(self._save_run, run)
        self._prefetch = asyncio.get_running_loop().create_task(
            self._prefetch_loop(run, targets)
        )
        return run

    async def cancel_prefetch(self) -> PrefetchRun | None:
        run = self._prefetch_run
        if run is None or run.status != "running":
            return run
        # 不打断正在下的那一本（可能有用户在搭车）——下完当前这本就停
        run.status = "cancelled"
        await asyncio.to_thread(self._save_run, run)
        return run

    async def latest_prefetch(self) -> PrefetchRun | None:
        return await self.load_prefetch("latest")

    async def load_prefetch(self, run_id: str) -> PrefetchRun | None:
        """读某次预取的状态（进程内没记录就从对象存储读回）。

        状态停在 running 而本进程没有对应的预取任务——上次进程把它带走了，
        如实改记 interrupted（已完成多少保留）。
        """
        if run_id == "latest":
            # 本进程正跑着的那一批就是「最新」——必须回内存里的同一个对象：
            # 从存储读出来的是副本，会被误判成没有对应任务
            run = self._prefetch_run or await asyncio.to_thread(self._load_run, "latest")
        else:
            run = self._prefetch_run
            if run is None or run.id != run_id:
                run = await asyncio.to_thread(self._load_run, run_id)
        alive = run is self._prefetch_run and self.prefetch_active
        if run is not None and run.status == "running" and not alive:
            run.status = "interrupted"
            run.finished_at = _now_iso()
            await asyncio.to_thread(self._save_run, run)
        return run

    async def join_prefetch(self) -> None:
        """等整批预取结束（测试与运维脚本用；调用方被取消不会连带取消预取）。"""
        if self._prefetch is not None:
            await asyncio.shield(self._prefetch)

    def progress_of(self, resource_id: str) -> LiveProgress | None:
        """该条目正在入库时的实时进度（没有在下的就是 None）。"""
        prefix = f"{CACHE_ROOT}/{resource_id}/"
        return next((live for key, live in self._progress.items() if key.startswith(prefix)), None)

    async def _prefetch_loop(self, run: PrefetchRun, targets: Sequence[MirrorTarget]) -> None:
        try:
            for target in targets:
                if run.status != "running":
                    break
                run.current = {
                    "resource_id": target.resource_id,
                    "title": target.title,
                    "parts_fetched": 0,
                    "parts_total": len(target.parts),
                }
                await self._yield_to_urgent()
                try:
                    meta = await self.ensure(target)
                except (PartFetchError, OSError, ValueError) as cause:
                    # 单本失败不中断整批——如实计数继续
                    run.failed += 1
                    if len(run.errors) < _MAX_RECORDED_ERRORS:
                        run.errors.append(
                            {"resource_id": target.resource_id, "title": target.title,
                             "error": str(cause)[:300]}
                        )
                else:
                    run.cached += 1
                    run.bytes_done += meta.size_bytes
                run.done += 1
                run.current = None
                if run.done % _SAVE_EVERY == 0:
                    await asyncio.to_thread(self._save_run, run)
        except asyncio.CancelledError:
            run.status = "interrupted"
            raise
        finally:
            if run.status == "running":
                run.status = "done"
            run.current = None
            run.finished_at = _now_iso()
            await asyncio.to_thread(self._save_run, run)

    async def _yield_to_urgent(self) -> None:
        """用户点播优先：有点播任务在下时，预取先不开新的。"""
        while any(not task.done() for task in self._urgent):
            await asyncio.sleep(0.5)
        self._urgent = {task for task in self._urgent if not task.done()}

    # ------------------------------------------------------------ 运行状态持久化

    @staticmethod
    def _run_key(run_id: str) -> str:
        return f"{_PREFETCH_ROOT}/{run_id}.json"

    def _save_run(self, run: PrefetchRun) -> None:
        payload = json.dumps(asdict(run), ensure_ascii=False).encode("utf-8")
        self._store.put(self._run_key(run.id), payload, content_type="application/json")
        # latest 只向前：改记一次旧运行的 interrupted 不能把指针拨回去
        try:
            newer = json.loads(self._store.get(_LATEST_KEY)).get("started_at", "") > run.started_at
        except (KeyError, ValueError, AttributeError):
            newer = False
        if not newer:
            self._store.put(_LATEST_KEY, payload, content_type="application/json")

    def _load_run(self, run_id: str) -> PrefetchRun | None:
        if run_id == "latest":
            source = _LATEST_KEY
        elif run_id.startswith("pfr_") and run_id.replace("_", "").isalnum():
            source = self._run_key(run_id)
        else:
            return None
        try:
            data = self._store.get(source)
        except KeyError:
            return None
        try:
            return PrefetchRun(**json.loads(data))
        except TypeError:
            return None

    async def shutdown(self) -> None:
        """关停：取消预取与全部下载任务（进行中的任务下次轮询时重新排队）。"""
        tasks = [task for task in self._tasks.values() if not task.done()]
        if self._prefetch is not None and not self._prefetch.done():
            tasks.append(self._prefetch)
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
