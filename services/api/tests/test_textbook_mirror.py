"""教材共享镜像（2026-12 真机反馈「手机端下载不了」之后重做的下载链路）。

三层，全部打桩下载器、不触真网：
- 纯逻辑：线路容错（代理坏 → 直连）、断点区间解析、共享缓存读写、预取排序；
- 下载器：重启后的进程直接复用缓存（不重下）、并发请求搭同一班下载；
- API：一本书只下一次、大书带进度返回、文件取回（整份/Range/HEAD）、
  停在等待态的任务由轮询恢复、整批预取（管理员）与失败如实。
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from dataclasses import asdict, replace
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from app.domain.ingest import PartManifest
from app.domain.textbook_mirror import (
    MirrorError,
    OutboundRoute,
    PartFetcher,
    PartFetchError,
    RangeNotSatisfiable,
    cache_keys,
    outbound_routes,
    parse_byte_range,
    prefetch_sort_key,
    read_cache_meta,
    write_cache,
)
from app.main import create_app
from app.parsing.textbook_mirror import (
    MirrorTarget,
    PrefetchBusyError,
    PrefetchRun,
    TextbookMirror,
)
from app.storage.objectstore import MemoryObjectStore, MinioObjectStore, ObjectStore
from tests._fake_s3 import minio_store

_PDF = b"%PDF-1.7 " + bytes(range(256)) * 40  # 10 KiB 出头，便于切区间
_PARTS = [_PDF[:3000], _PDF[3000:]]
_ONE_PART = PartManifest(entries=((1, "b.pdf.1"),))
_TWO_PARTS = PartManifest(entries=((1, "b.pdf.1"), (2, "b.pdf.2")))


def _mock(handler) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


# ---------------------------------------------------------------- 线路容错


def test_proxy_down_falls_back_to_direct_and_sticks_to_it() -> None:
    """代理线路全挂 → 自动换直连；成功后粘住直连，不每片都先撞一次坏代理。"""
    calls: list[str] = []
    direct_parts = iter(_PARTS)

    def proxy_handler(request: httpx.Request) -> httpx.Response:
        calls.append("proxy")
        raise httpx.ConnectError("proxy upstream down", request=request)

    def direct_handler(request: httpx.Request) -> httpx.Response:
        calls.append("direct")
        return httpx.Response(200, content=next(direct_parts))

    fetcher = PartFetcher(
        routes=outbound_routes("http://proxy.invalid:9"),
        client_for=lambda route: _mock(proxy_handler if route.name == "proxy" else direct_handler),
        sleep=lambda _seconds: None,
    )
    dest = io.BytesIO()

    written = fetcher.fetch(commit_sha="c1", manifest=_TWO_PARTS, dest=dest)

    assert dest.getvalue() == b"".join(_PARTS)
    assert written == len(_PDF)
    assert calls == ["proxy", "direct", "direct"]


def test_all_routes_down_raises_after_bounded_attempts() -> None:
    """全线路都失败：attempts 轮 × 线路数之后如实抛错（不吞、不折算成功）。"""
    attempts = 0
    sleeps: list[float] = []

    def down(request: httpx.Request) -> httpx.Response:
        nonlocal attempts
        attempts += 1
        raise httpx.RemoteProtocolError("Server disconnected without sending a response.")

    fetcher = PartFetcher(
        routes=outbound_routes("http://proxy.invalid:9"),
        client_for=lambda _route: _mock(down),
        attempts=3,
        backoff_seconds=0.01,
        sleep=sleeps.append,
    )
    with pytest.raises(PartFetchError, match="下载失败") as failure:
        fetcher.fetch(commit_sha="c1", manifest=_ONE_PART, dest=io.BytesIO())

    assert attempts == 6  # 3 轮 × 2 条线路
    assert sleeps == [0.01, 0.02]  # 两轮之间各退避一次
    assert "线路 direct" in str(failure.value)


def test_missing_part_is_not_retried() -> None:
    """源仓库 404：换线路、重试都不会变好——立即如实报「目录与内容不一致」。"""
    calls = 0

    def missing(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(404, content=b"not found")

    fetcher = PartFetcher(
        routes=outbound_routes("http://proxy.invalid:9"), client_for=lambda _route: _mock(missing)
    )
    with pytest.raises(PartFetchError) as failure:
        fetcher.fetch(commit_sha="c1", manifest=_ONE_PART, dest=io.BytesIO())

    assert failure.value.missing_part is True
    assert calls == 1


def test_server_errors_are_retried_then_succeed() -> None:
    """5xx / 429 是临时的：退避重试后成功。"""
    statuses = iter([503, 429, 200])

    def flaky(request: httpx.Request) -> httpx.Response:
        return httpx.Response(next(statuses), content=b"%PDF-ok")

    fetcher = PartFetcher(
        routes=outbound_routes(None), client_for=lambda _route: _mock(flaky), sleep=lambda _s: None
    )
    dest = io.BytesIO()

    fetcher.fetch(commit_sha="c1", manifest=_ONE_PART, dest=dest)

    assert dest.getvalue() == b"%PDF-ok"


def test_size_limit_aborts_before_writing_the_oversized_part(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """逐片限大小：超限的那一片不写盘、立即中止。"""
    import app.domain.textbook_mirror as mirror_domain

    def too_big(total: int) -> None:
        raise ValueError(f"总大小 {total} 超上限")

    monkeypatch.setattr(mirror_domain, "enforce_size_limit", too_big)
    fetcher = PartFetcher(
        routes=outbound_routes(None),
        client_for=lambda _route: _mock(lambda request: httpx.Response(200, content=_PARTS[0])),
    )
    dest = io.BytesIO()

    with pytest.raises(ValueError, match="超上限"):
        fetcher.fetch(commit_sha="c1", manifest=_ONE_PART, dest=dest)

    assert dest.getvalue() == b""


def test_progress_is_reported_per_part_and_bytes_are_appended() -> None:
    served = {"b.pdf.1": _PARTS[0], "b.pdf.2": _PARTS[1]}
    progress: list[tuple[int, int]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=served[request.url.path.rsplit("/", 1)[-1]])

    fetcher = PartFetcher(routes=outbound_routes(None), client_for=lambda _route: _mock(handler))
    dest = io.BytesIO()

    written = fetcher.fetch(
        commit_sha="c1", manifest=_TWO_PARTS, dest=dest, on_progress=lambda d, t: progress.append((d, t))
    )

    assert dest.getvalue() == b"".join(_PARTS)
    assert written == len(_PDF)
    assert progress == [(1, 2), (2, 2)]


def test_byte_progress_reports_position_and_known_total() -> None:
    """按字节回传进度：已写入多少在涨，「共多少」取上游声明的 Content-Length（逐片累加）。"""
    served = {"b.pdf.1": _PARTS[0], "b.pdf.2": _PARTS[1]}
    bytes_seen: list[tuple[int, int | None]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=served[request.url.path.rsplit("/", 1)[-1]])

    fetcher = PartFetcher(routes=outbound_routes(None), client_for=lambda _route: _mock(handler))
    dest = io.BytesIO()

    fetcher.fetch(
        commit_sha="c1", manifest=_TWO_PARTS, dest=dest, on_bytes=lambda pos, known: bytes_seen.append((pos, known))
    )

    assert dest.getvalue() == b"".join(_PARTS)
    positions = [position for position, _known in bytes_seen]
    assert positions == sorted(positions) and positions[-1] == len(_PDF)
    # 第一片刚开始：只知道第一片的大小；第二片一开始，两片的大小就都知道了
    assert bytes_seen[0] == (len(_PARTS[0]), len(_PARTS[0]))
    assert bytes_seen[-1] == (len(_PDF), len(_PDF))


class _DroppedStream(httpx.SyncByteStream):
    """下到一半对端断开。"""

    def __init__(self, first: bytes) -> None:
        self._first = first

    def __iter__(self):
        yield self._first
        raise httpx.ReadError("对端在传输中途断开")


def test_mid_stream_failure_restarts_the_part_without_leaving_half_bytes() -> None:
    """线路下到一半断开：换线路从头下这一片——半片不留在文件里，进度退回去重新涨（不重复累计）。"""
    mib = 1024 * 1024
    part = bytes(range(256)) * (12 * 1024)  # 3 MiB
    direct_calls = 0

    def proxy_handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, headers={"Content-Length": str(len(part))}, stream=_DroppedStream(part[: 2_500_000])
        )

    def direct_handler(request: httpx.Request) -> httpx.Response:
        nonlocal direct_calls
        direct_calls += 1
        return httpx.Response(200, content=part)

    bytes_seen: list[tuple[int, int | None]] = []
    fetcher = PartFetcher(
        routes=outbound_routes("http://proxy.invalid:9"),
        client_for=lambda route: _mock(proxy_handler if route.name == "proxy" else direct_handler),
        sleep=lambda _seconds: None,
    )
    dest = io.BytesIO()

    written = fetcher.fetch(
        commit_sha="c1", manifest=_ONE_PART, dest=dest, on_bytes=lambda pos, known: bytes_seen.append((pos, known))
    )

    assert dest.getvalue() == part and written == len(part)
    assert direct_calls == 1
    # 坏线路上每 MiB 涨一次、涨到 2 MiB 断了；换线路后退回 1 MiB 重新涨到整片
    assert [position for position, _known in bytes_seen] == [mib, 2 * mib, mib, 2 * mib, 3 * mib]
    assert all(known == len(part) for _position, known in bytes_seen)


def test_stop_flag_aborts_before_the_next_part() -> None:
    """关停时的协作式取消：下一片开始前看到停止标志就收手。"""
    requested: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requested.append(request.url.path)
        return httpx.Response(200, content=_PARTS[len(requested) - 1])

    fetcher = PartFetcher(routes=outbound_routes(None), client_for=lambda _route: _mock(handler))
    dest = io.BytesIO()

    with pytest.raises(PartFetchError, match="中止"):
        fetcher.fetch(commit_sha="c1", manifest=_TWO_PARTS, dest=dest, should_stop=lambda: len(requested) >= 1)

    assert requested == ["/TapXWorld/ChinaTextbook/c1/b.pdf.1"]
    assert dest.getvalue() == _PARTS[0]


def test_outbound_routes_order() -> None:
    assert outbound_routes(None) == (OutboundRoute("direct", None),)
    assert outbound_routes("http://p:1") == (
        OutboundRoute("proxy", "http://p:1"),
        OutboundRoute("direct", None),
    )


# ---------------------------------------------------------------- 字节区间


@pytest.mark.parametrize(
    ("header", "expected"),
    [
        (None, None),
        ("", None),
        ("bytes=0-4", (0, 4)),
        ("bytes=10-", (10, 99)),
        ("bytes=-5", (95, 99)),
        ("bytes=90-500", (90, 99)),
        ("bytes=5-2", (5, 99)),  # 尾端非法按开区间处理
        ("bytes=0-4,10-14", None),  # 多区间：忽略，整份返回
        ("items=0-4", None),
    ],
)
def test_parse_byte_range(header, expected) -> None:
    result = parse_byte_range(header, 100)

    assert result is None if expected is None else (result.start, result.end) == expected


@pytest.mark.parametrize("header", ["bytes=100-", "bytes=100-200", "bytes=-0", "bytes=x-y"])
def test_parse_byte_range_unsatisfiable(header) -> None:
    with pytest.raises(RangeNotSatisfiable):
        parse_byte_range(header, 100)


# ---------------------------------------------------------------- 共享缓存


def test_cache_round_trip_and_half_written_cache() -> None:
    store = MemoryObjectStore()
    assert read_cache_meta(store, "rr_1", "c1") is None

    meta = write_cache(
        store, "rr_1", "c1", _PDF, title="数学 一年级 上册", parts_total=2,
        fetched_at="2026-12-08T00:00:00+00:00",
    )

    assert meta.sha256 == hashlib.sha256(_PDF).hexdigest()
    assert read_cache_meta(store, "rr_1", "c1") == meta
    pdf_key, meta_key = cache_keys("rr_1", "c1")
    assert (pdf_key, meta_key) == ("catalog-cache/rr_1/c1.pdf", "catalog-cache/rr_1/c1.json")

    # 半成品（元数据在、PDF 没落上）不算命中
    store.delete(pdf_key)
    assert read_cache_meta(store, "rr_1", "c1") is None


def test_cache_rejects_unsafe_keys_and_non_pdf() -> None:
    store = MemoryObjectStore()

    with pytest.raises(MirrorError):
        cache_keys("../etc", "c1")
    with pytest.raises(MirrorError):
        cache_keys("rr_1", "")
    with pytest.raises(MirrorError):
        write_cache(store, "rr_1", "c1", b"not a pdf", title="x", parts_total=1, fetched_at="t")


def test_prefetch_order_puts_core_subjects_first() -> None:
    rows = [
        ("高中", "物理", "a.pdf"),
        ("小学", "语文", "z.pdf"),
        ("初中", "", "b.pdf"),
        ("小学", "数学", "m.pdf"),
        ("大学", "", "c.pdf"),
    ]

    ordered = sorted(rows, key=lambda row: prefetch_sort_key(*row))

    assert ordered == [
        ("小学", "语文", "z.pdf"),
        ("小学", "数学", "m.pdf"),
        ("初中", "", "b.pdf"),
        ("高中", "物理", "a.pdf"),
        ("大学", "", "c.pdf"),
    ]


# ---------------------------------------------------------------- 下载器（进程级行为）


#: 对象存储两种后端各跑一遍：内存替身（没配 S3 的部署）与 MinIO（生产）。
#: 2026-12-09 的生产回归只在 MinIO 上出现——读不存在的键抛的不是 KeyError，
#: 接口级测试当时全在内存替身上跑，全绿。
BOTH_STORES = pytest.mark.parametrize(
    "store_factory", [MemoryObjectStore, minio_store], ids=["memory", "minio"]
)

class _FakeJobs:
    """IngestJobRepository 替身：只记录调用，不碰数据库。"""

    def __init__(self, waiting_ids: tuple[str, ...] = ("ij_a", "ij_b")) -> None:
        self.waiting_ids = list(waiting_ids)
        self.progress: list[int] = []
        self.finalized: list[tuple[str, str, str]] = []
        self.failed: list[tuple[str, str]] = []

    async def set_progress(self, resource_id: str, *, parts_fetched: int) -> int:
        self.progress.append(parts_fetched)
        return len(self.waiting_ids)

    async def fail_waiting(self, resource_id: str, status: str, detail: str) -> int:
        self.failed.append((status, detail))
        return len(self.waiting_ids)

    async def waiting(self, resource_id: str) -> list:
        return [SimpleNamespace(id=job_id, owner_id="u1") for job_id in self.waiting_ids]

    async def finalize(self, job_id: str, **fields):
        self.finalized.append((job_id, fields["owner_scope"], fields["object_key"]))
        return SimpleNamespace(id=job_id, owner_id="u1")


class _FakeResources:
    def __init__(self) -> None:
        self.created: list[tuple[str, str]] = []

    async def create(self, record, owner_id=None):
        self.created.append((record.storage_key, owner_id))
        return record, False


class _StaticFetcher:
    def __init__(self, data: bytes, *, gate: threading.Event | None = None) -> None:
        self._data = data
        self._gate = gate

    def fetch(self, *, commit_sha, manifest, dest, on_progress=None, on_bytes=None, should_stop=None) -> int:
        if self._gate is not None:
            self._gate.wait(20)
        dest.write(self._data)
        if on_progress is not None:
            on_progress(1, 1)
        return len(self._data)


def _target(resource_id: str = "rr_book", commit: str = "c1") -> MirrorTarget:
    return MirrorTarget(
        resource_id=resource_id, commit_sha=commit, title="书", source_url="", parts=((1, "b.pdf.1"),)
    )


def test_second_process_reuses_cache_without_downloading() -> None:
    """重启后的新进程：缓存已在对象存储里 → 不重下，等待中的任务直接就绪。"""
    store = MemoryObjectStore()
    downloads: list[int] = []

    def factory() -> _StaticFetcher:
        downloads.append(1)
        return _StaticFetcher(_PDF)

    async def scenario() -> None:
        first_jobs = _FakeJobs()
        first = TextbookMirror(first_jobs, _FakeResources(), store, factory)

        meta = await first.ensure(_target())

        assert meta.sha256 == hashlib.sha256(_PDF).hexdigest()
        assert first_jobs.progress == [0, 1]  # 排队 → 第一片
        assert first_jobs.failed == []
        assert downloads == [1]
        expected = [
            ("ij_a", "catalog_shared", "catalog-cache/rr_book/c1.pdf"),
            ("ij_b", "catalog_shared", "catalog-cache/rr_book/c1.pdf"),
        ]
        assert first_jobs.finalized == expected

        # 「重启」：全新实例（内存任务表为空），同一个对象存储，任务行还挂在等待态
        second_jobs = _FakeJobs()
        second_resources = _FakeResources()
        second = TextbookMirror(second_jobs, second_resources, store, factory)

        again = await second.ensure(_target())

        assert again == meta
        assert downloads == [1]  # 没有再下一次
        assert second_jobs.finalized == expected
        assert second_resources.created == [
            ("catalog-cache/rr_book/c1.pdf", "u1"),
            ("catalog-cache/rr_book/c1.pdf", "u1"),
        ]

    asyncio.run(scenario())


def test_concurrent_requests_share_one_download() -> None:
    downloads: list[int] = []

    def factory() -> _StaticFetcher:
        downloads.append(1)
        return _StaticFetcher(_PDF)

    async def scenario() -> None:
        jobs = _FakeJobs()
        mirror = TextbookMirror(jobs, _FakeResources(), MemoryObjectStore(), factory)

        tasks = [mirror.ensure(_target(), urgent=True) for _ in range(5)]

        assert len({id(task) for task in tasks}) == 1  # 同一本书：同一个任务
        metas = await asyncio.gather(*tasks)
        assert len({meta.sha256 for meta in metas}) == 1
        assert downloads == [1]
        assert [job for job, _scope, _key in jobs.finalized] == ["ij_a", "ij_b"]  # 就绪回写只做一次

    asyncio.run(scenario())


class _StreamingFetcher:
    """分两块写、每块回传字节进度；写完第一块卡在 gate 上（模拟大书下到一半）。"""

    def __init__(self, data: bytes, gate: threading.Event, first_chunk: threading.Event) -> None:
        self._data = data
        self._gate = gate
        self._first_chunk = first_chunk

    def fetch(self, *, commit_sha, manifest, dest, on_progress=None, on_bytes=None, should_stop=None) -> int:
        half = len(self._data) // 2
        dest.write(self._data[:half])
        if on_bytes is not None:
            on_bytes(half, len(self._data))
        self._first_chunk.set()
        self._gate.wait(20)
        dest.write(self._data[half:])
        if on_bytes is not None:
            on_bytes(len(self._data), len(self._data))
        if on_progress is not None:
            on_progress(1, 1)
        return len(self._data)


def test_live_progress_tracks_bytes_while_the_download_runs() -> None:
    """入库进行中：内存里读得到实时字节进度；下完就撤（之后只看任务行自己的状态）。"""
    gate = threading.Event()
    first_chunk = threading.Event()
    half = len(_PDF) // 2

    def factory() -> _StreamingFetcher:
        return _StreamingFetcher(_PDF, gate, first_chunk)

    async def scenario() -> None:
        jobs = _FakeJobs()
        # 目录记了整本大小 →「共多少」从一开始就是定值；没记 → 用上游逐片声明的
        sized = TextbookMirror(jobs, _FakeResources(), MemoryObjectStore(), factory)
        unsized = TextbookMirror(jobs, _FakeResources(), MemoryObjectStore(), factory)

        task = sized.ensure(replace(_target(), size_bytes=len(_PDF)))
        assert await asyncio.to_thread(first_chunk.wait, 5)
        live = sized.progress_of("rr_book")
        assert live is not None
        assert (live.parts_fetched, live.bytes_fetched, live.bytes_total, live.total_or_known) == (
            0, half, len(_PDF), len(_PDF),
        )
        gate.set()
        await task
        assert sized.progress_of("rr_book") is None

        gate.clear()
        first_chunk.clear()
        task = unsized.ensure(_target())
        assert await asyncio.to_thread(first_chunk.wait, 5)
        live = unsized.progress_of("rr_book")
        assert live is not None and live.bytes_total is None
        assert (live.bytes_fetched, live.total_or_known) == (half, len(_PDF))  # 上游声明的这一片大小
        gate.set()
        await task

    asyncio.run(scenario())


def test_download_failure_marks_waiting_jobs_failed() -> None:
    def factory() -> _StaticFetcher:
        return _StaticFetcher(b"")  # 0 字节 → 不是合法 PDF → 缓存拒收

    async def scenario() -> None:
        jobs = _FakeJobs()
        mirror = TextbookMirror(jobs, _FakeResources(), MemoryObjectStore(), factory)

        with pytest.raises(MirrorError):
            await mirror.ensure(_target())

        assert [status for status, _detail in jobs.failed] == ["failed"]
        assert jobs.finalized == []

    asyncio.run(scenario())


class _FailingFetcher:
    def fetch(self, *, commit_sha, manifest, dest, on_progress=None, on_bytes=None, should_stop=None) -> int:
        raise PartFetchError("分片 b.pdf.1 下载失败（3 轮 × 1 条线路）——线路 direct：ConnectError")


def test_prefetch_runs_sequentially_and_persists_its_state() -> None:
    """逐本顺序下；单本失败不中断整批；状态落对象存储，另一个实例读得到。"""
    store = MemoryObjectStore()
    # 预取是顺序的：下载器按调用次序拿到「好 / 坏 / 好」
    behaviours = iter([_StaticFetcher(_PDF), _FailingFetcher(), _StaticFetcher(_PDF)])

    def factory():
        return next(behaviours)

    async def scenario() -> None:
        jobs = _FakeJobs(waiting_ids=())
        mirror = TextbookMirror(jobs, _FakeResources(), store, factory)

        run = await mirror.start_prefetch(
            [_target("rr_ok"), _target("rr_bad"), _target("rr_ok2")], stage="小学"
        )
        await mirror.join_prefetch()

        assert (run.status, run.done, run.cached, run.failed) == ("done", 3, 2, 1)
        assert run.errors[0]["resource_id"] == "rr_bad"
        assert "下载失败" in run.errors[0]["error"]
        assert run.bytes_done == 2 * len(_PDF)

        # 状态落在对象存储：另一个实例读得到
        fresh = TextbookMirror(_FakeJobs(waiting_ids=()), _FakeResources(), store, factory)
        assert await fresh.load_prefetch("latest") == run
        assert await fresh.load_prefetch(run.id) == run

    asyncio.run(scenario())


def test_prefetch_rejects_a_second_batch_and_can_be_cancelled() -> None:
    gate = threading.Event()

    async def scenario() -> None:
        mirror = TextbookMirror(
            _FakeJobs(waiting_ids=()), _FakeResources(), MemoryObjectStore(),
            lambda: _StaticFetcher(_PDF, gate=gate),
        )
        run = await mirror.start_prefetch([_target("rr_a"), _target("rr_b")])
        await asyncio.sleep(0.05)  # 让第一批开跑并卡在下载里

        with pytest.raises(PrefetchBusyError):
            await mirror.start_prefetch([_target("rr_c")])

        cancelled = await mirror.cancel_prefetch()
        assert cancelled is run and run.status == "cancelled"
        gate.set()
        await mirror.join_prefetch()
        assert (run.status, run.done) == ("cancelled", 1)  # 在下的那本下完就停，不再开新的

    asyncio.run(scenario())


def test_run_left_running_by_a_dead_process_is_reported_interrupted() -> None:
    store = MemoryObjectStore()
    ghost = PrefetchRun(id="pfr_ghost", status="running", stage="", subject="", total=9, started_at="t")
    store.put("catalog-cache/_prefetch/latest.json", json.dumps(asdict(ghost)).encode(), "application/json")

    async def scenario() -> None:
        mirror = TextbookMirror(_FakeJobs(waiting_ids=()), _FakeResources(), store, lambda: _StaticFetcher(_PDF))

        loaded = await mirror.latest_prefetch()

        assert loaded is not None and loaded.status == "interrupted"
        assert loaded.total == 9  # 已完成多少如实保留
        persisted = json.loads(store.get("catalog-cache/_prefetch/latest.json"))
        assert persisted["status"] == "interrupted"

    asyncio.run(scenario())


# ---------------------------------------------------------------- API


class _Fetcher:
    """可编排的替身下载器：预置分片；可卡在第一片之后；可按路径前缀失败。"""

    def __init__(self, harness: _Harness) -> None:
        self._harness = harness

    def fetch(self, *, commit_sha, manifest, dest, on_progress=None, on_bytes=None, should_stop=None) -> int:
        harness = self._harness
        first_path = manifest.entries[0][1]
        harness.fetched.append(first_path)
        if harness.fail_prefix and first_path.startswith(harness.fail_prefix):
            raise PartFetchError(
                f"分片 {first_path} 下载失败（3 轮 × 2 条线路）——线路 direct：ConnectError: 网络不可达"
            )
        written = 0
        declared = 0  # 真下载器逐片上报上游声明的 Content-Length——这里按已开始的片累加
        for done, (_index, path) in enumerate(manifest.entries, start=1):
            part = harness.parts_by_path[path]
            declared += len(part)
            dest.write(part)
            written += len(part)
            if on_bytes is not None:
                on_bytes(written, declared)
            if on_progress is not None:
                on_progress(done, len(manifest.entries))
            if harness.gate is not None and done == 1 and len(manifest.entries) > 1:
                harness.first_part_written.set()
                harness.gate.wait(20)
        return written


class _Harness:
    """同一个 sqlite 库：anon = auth-off（管理员操作放行）；authed = alice、bob 登录。"""

    def __init__(
        self,
        tmp_path,
        monkeypatch: pytest.MonkeyPatch,
        tree: list[tuple[str, str, int]],
        *,
        pdf: bytes = _PDF,
        store: ObjectStore | None = None,
    ) -> None:
        #: 对象存储缺省是内存替身；传 MinIO 后端 = 生产同一条路径
        self.store = store if store is not None else MemoryObjectStore()
        self.db_path = tmp_path / "mirror.db"
        self.url = f"sqlite+aiosqlite:///{self.db_path}"
        import app.api.routes.catalog as catalog_route

        self.parts_by_path: dict[str, bytes] = {}
        books: dict[str, list[str]] = {}
        for path, _blob, _size in tree:
            books.setdefault(re.sub(r"\.\d+$", "", path), []).append(path)
        for paths in books.values():
            chunks = [pdf] if len(paths) == 1 else [pdf[:3000], pdf[3000:]]
            self.parts_by_path.update(zip(paths, chunks))
        self.fail_prefix = ""
        self.fetched: list[str] = []
        self.gate: threading.Event | None = None
        self.first_part_written = threading.Event()
        # tree 里的 size 用真实字节数（调用方给的占位数不算）：目录据此记每本书的大小
        sized_tree = [(path, blob, len(self.parts_by_path[path])) for path, blob, _size in tree]
        monkeypatch.setattr(catalog_route, "_fetch_tree", lambda *a, **k: ("sha-sync-1", sized_tree))

    def fetcher(self) -> _Fetcher:
        return _Fetcher(self)

    def seed(self, query: str) -> str:
        """auth-off 播种目录，返回搜到的第一个条目 id。"""
        with self.anon() as client:
            seeded = client.post("/api/v1/catalog/sync-runs", json={})
            assert seeded.status_code == 201, seeded.text
            rows = client.get("/api/v1/catalog/search", params={"q": query}).json()
            assert rows, "播种后应能搜到条目"
            return rows[0]["id"]

    @contextmanager
    def anon(self):
        with TestClient(create_app(
                self.url,
                textbook_fetcher_factory=self.fetcher,
                object_store_factory=lambda: self.store,
            )) as client:
            yield client

    @contextmanager
    def authed(self, monkeypatch: pytest.MonkeyPatch):
        from app.core.config import get_settings

        monkeypatch.setenv("AUTH_SECRET", "mirror-secret-0123456789abcdefghij")
        get_settings.cache_clear()
        try:
            with TestClient(create_app(
                self.url,
                textbook_fetcher_factory=self.fetcher,
                object_store_factory=lambda: self.store,
            )) as client:
                tokens = {}
                for name in ("alice", "bob"):
                    registered = client.post(
                        "/api/v1/auth/register", json={"username": name, "password": "password-123"}
                    )
                    assert registered.status_code in (200, 201), registered.text
                    tokens[name] = client.post(
                        "/api/v1/auth/login", json={"username": name, "password": "password-123"}
                    ).json()["access_token"]
                yield client, tokens
        finally:
            monkeypatch.delenv("AUTH_SECRET", raising=False)
            get_settings.cache_clear()


def _bearer(tokens: dict, name: str = "alice") -> dict:
    return {"Authorization": f"Bearer {tokens[name]}"}


def _poll(client: TestClient, url: str, headers: dict | None, done, timeout: float = 15.0) -> dict:
    deadline = time.time() + timeout
    while True:
        response = client.get(url, headers=headers)
        assert response.status_code == 200, response.text
        body = response.json()
        if done(body):
            return body
        assert time.time() < deadline, body
        time.sleep(0.05)


def _import(client: TestClient, headers: dict, resource_id: str) -> dict:
    created = client.post(
        "/api/v1/library/imports",
        json={"resource_id": resource_id, "permission_statement": True},
        headers=headers,
    )
    assert created.status_code == 201, created.text
    return created.json()


@BOTH_STORES
def test_shared_cache_downloads_once_for_two_users(store_factory, monkeypatch, tmp_path) -> None:
    """同一本书：alice 触发下载，bob 再导入直接就绪——整站只下了一次。"""
    harness = _Harness(
        tmp_path,
        monkeypatch,
        [
            ("小学/数学/人教版/一年级数学上册.pdf.1", "b1", 1),
            ("小学/数学/人教版/一年级数学上册.pdf.2", "b2", 1),
        ],
        store=store_factory(),
    )
    resource_id = harness.seed("数学")
    with harness.authed(monkeypatch) as (client, tokens):
        alice = _import(client, _bearer(tokens), resource_id)
        assert (alice["status"], alice["parts_total"], alice["parts_fetched"]) == ("ready", 2, 2)
        assert alice["sha256"] == hashlib.sha256(_PDF).hexdigest()
        assert alice["title"] == "一年级数学上册"

        bob = _import(client, _bearer(tokens, "bob"), resource_id)
        assert (bob["status"], bob["sha256"]) == ("ready", alice["sha256"])
        assert bob["id"] != alice["id"]

        assert len(harness.fetched) == 1  # 整站只下了一次
        assert client.get("/api/v1/library/imports", headers=_bearer(tokens, "bob")).json()[0]["id"] == bob["id"]


@BOTH_STORES
def test_file_download_full_range_head_and_guards(store_factory, monkeypatch, tmp_path) -> None:
    """取回 PDF：整份 / HEAD / Range 续传 / 416 / 304；他人与未登录拿不到。"""
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)], store=store_factory())
    resource_id = harness.seed("书")
    with harness.authed(monkeypatch) as (client, tokens):
        job = _import(client, _bearer(tokens), resource_id)
        url = f"/api/v1/library/imports/{job['id']}/file"
        etag = f'"{job["sha256"]}"'

        full = client.get(url, headers=_bearer(tokens))
        assert full.status_code == 200 and full.content == _PDF
        assert full.headers["content-type"].startswith("application/pdf")
        assert full.headers["etag"] == etag
        assert full.headers["accept-ranges"] == "bytes"
        assert full.headers["content-length"] == str(len(_PDF))
        assert full.headers["content-disposition"] == (
            "inline; filename=\"textbook.pdf\"; filename*=UTF-8''%E4%B9%A6.pdf"
        )

        head = client.head(url, headers=_bearer(tokens))
        assert head.status_code == 200 and head.content == b""
        assert head.headers["content-length"] == str(len(_PDF))

        partial = client.get(url, headers={**_bearer(tokens), "Range": "bytes=100-355"})
        assert partial.status_code == 206 and partial.content == _PDF[100:356]
        assert partial.headers["content-range"] == f"bytes 100-355/{len(_PDF)}"

        tail = client.get(url, headers={**_bearer(tokens), "Range": "bytes=-10"})
        assert tail.status_code == 206 and tail.content == _PDF[-10:]

        rejected = client.get(url, headers={**_bearer(tokens), "Range": f"bytes={len(_PDF) + 5}-"})
        assert rejected.status_code == 416
        assert rejected.headers["content-range"] == f"bytes */{len(_PDF)}"

        unchanged = client.get(url, headers={**_bearer(tokens), "If-None-Match": etag})
        assert unchanged.status_code == 304

        assert client.get(url, headers=_bearer(tokens, "bob")).status_code == 404  # 他人任务
        client.cookies.clear()  # 登录时种下的 HttpOnly cookie 会让「不带凭据」的请求其实已登录
        assert client.get(url).status_code == 401  # 未登录
        missing = client.get("/api/v1/library/imports/ij_missing/file", headers=_bearer(tokens))
        assert missing.status_code == 404


@BOTH_STORES
def test_big_book_returns_progress_then_ready(store_factory, monkeypatch, tmp_path) -> None:
    """大书：请求等不到下载完就带着进度返回，轮询看到进度推进，最后就绪。"""
    import app.api.routes.library as library_route

    harness = _Harness(tmp_path, monkeypatch, [("a/大书.pdf.1", "b1", 1), ("a/大书.pdf.2", "b2", 1)], store=store_factory())
    harness.gate = threading.Event()
    monkeypatch.setattr(library_route, "IMPORT_WAIT_SECONDS", 0.3)
    resource_id = harness.seed("大书")
    with harness.authed(monkeypatch) as (client, tokens):
        job = _import(client, _bearer(tokens), resource_id)
        assert job["status"] == "downloading"
        assert job["parts_fetched"] < job["parts_total"]
        # 大书在请求里等的这段时间：字节进度已经看得到，「共多少」是目录记的整本大小
        assert (job["bytes_fetched"], job["bytes_total"]) == (3000, len(_PDF))
        assert harness.first_part_written.wait(5)
        time.sleep(0.4)  # 让第一片的进度写回落库

        midway = client.get(f"/api/v1/library/imports/{job['id']}", headers=_bearer(tokens)).json()
        assert (midway["status"], midway["parts_fetched"], midway["title"]) == ("downloading", 1, "大书")
        assert (midway["bytes_fetched"], midway["bytes_total"]) == (3000, len(_PDF))
        shelf = client.get("/api/v1/library/imports", headers=_bearer(tokens)).json()
        assert (shelf[0]["bytes_fetched"], shelf[0]["bytes_total"]) == (3000, len(_PDF))  # 书架列表同样带
        # 未就绪不能取回
        assert client.get(f"/api/v1/library/imports/{job['id']}/file", headers=_bearer(tokens)).status_code == 409

        harness.gate.set()
        ready = _poll(
            client, f"/api/v1/library/imports/{job['id']}", _bearer(tokens), lambda body: body["status"] == "ready"
        )
        assert (ready["parts_fetched"], ready["sha256"]) == (2, hashlib.sha256(_PDF).hexdigest())
        assert ready["title"] == "大书"  # 轮询拿到的就绪状态也要带书名
        assert (ready["bytes_fetched"], ready["bytes_total"]) == (None, None)  # 不在入库中：没有实时进度
        assert client.get(f"/api/v1/library/imports/{job['id']}/file", headers=_bearer(tokens)).content == _PDF


@BOTH_STORES
def test_stuck_job_is_resumed_by_polling(store_factory, monkeypatch, tmp_path) -> None:
    """重启后停在 downloading 的任务：轮询（单查或书架列表）即恢复，缓存已在就不重下。"""
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)], store=store_factory())
    resource_id = harness.seed("书")
    with harness.authed(monkeypatch) as (client, tokens):
        job = _import(client, _bearer(tokens), resource_id)
        assert job["status"] == "ready"
        digest = job["sha256"]
        job_url = f"/api/v1/library/imports/{job['id']}"

        def knock_back_to_waiting() -> None:
            """模拟「上一次进程带着任务走了」：任务行退回等待态，就绪回写被抹掉。"""
            with sqlite3.connect(harness.db_path) as conn:
                conn.execute("DELETE FROM content_blobs WHERE job_id=?", (job["id"],))
                conn.execute(
                    "UPDATE ingest_jobs SET status='downloading', parts_fetched=1, sha256='', size_bytes=0, "
                    "assembled_object_key='' WHERE id=?",
                    (job["id"],),
                )

        knock_back_to_waiting()
        polled = _poll(client, job_url, _bearer(tokens), lambda body: body["status"] == "ready")
        assert (polled["sha256"], polled["size_bytes"]) == (digest, len(_PDF))

        knock_back_to_waiting()
        listed = _poll(
            client, "/api/v1/library/imports", _bearer(tokens), lambda body: body[0]["status"] == "ready"
        )
        assert listed[0]["sha256"] == digest
        assert len(harness.fetched) == 1  # 缓存已完整：两次恢复都没有重下


def test_prefetch_requires_admin(monkeypatch, tmp_path) -> None:
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)])
    with harness.authed(monkeypatch) as (client, tokens):
        learner = _bearer(tokens)
        assert client.post("/api/v1/catalog/prefetch-runs", json={}, headers=learner).status_code == 403
        assert client.get("/api/v1/catalog/prefetch-runs/latest", headers=learner).status_code == 403
        assert client.post("/api/v1/catalog/prefetch-runs/pfr_x/cancel", headers=learner).status_code == 403


@BOTH_STORES
def test_prefetch_mirrors_the_catalog_in_priority_order(store_factory, monkeypatch, tmp_path) -> None:
    harness = _Harness(
        tmp_path,
        monkeypatch,
        [
            ("高中/物理/人教版/二.pdf.1", "b1", 1),
            ("高中/物理/人教版/二.pdf.2", "b2", 1),
            ("小学/数学/人教版/一.pdf", "b3", 1),
            ("初中/语文/人教版/三.pdf", "b4", 1),
        ],
        store=store_factory(),
    )
    with harness.anon() as client:
        assert client.post("/api/v1/catalog/sync-runs", json={}).status_code == 201
        created = client.post("/api/v1/catalog/prefetch-runs", json={})
        assert created.status_code == 201, created.text
        run = created.json()
        assert (run["status"], run["total"], run["stage"], run["subject"]) == ("running", 3, "", "")

        done = _poll(
            client, "/api/v1/catalog/prefetch-runs/latest", None, lambda body: body["status"] == "done"
        )
        assert (done["id"], done["done"], done["cached"], done["failed"], done["errors"]) == (
            run["id"], 3, 3, 0, [],
        )
        assert done["bytes_done"] == 3 * len(_PDF)
        assert done["current"] is None and done["finished_at"]
        # 主科先入：小学数学 → 初中语文 → 高中物理
        assert harness.fetched == [
            "小学/数学/人教版/一.pdf",
            "初中/语文/人教版/三.pdf",
            "高中/物理/人教版/二.pdf.1",
        ]

        # 重跑同一批：缓存已在，一本都不重下
        again = client.post("/api/v1/catalog/prefetch-runs", json={}).json()
        assert again["id"] != run["id"]
        repeated = _poll(
            client, f"/api/v1/catalog/prefetch-runs/{again['id']}", None, lambda body: body["status"] == "done"
        )
        assert (repeated["cached"], repeated["failed"]) == (3, 0)
        assert len(harness.fetched) == 3  # 一本都没重下

        # 过滤与限量
        only_high = client.post("/api/v1/catalog/prefetch-runs", json={"stage": "高中"}).json()
        assert only_high["total"] == 1
        _poll(
            client, f"/api/v1/catalog/prefetch-runs/{only_high['id']}", None, lambda body: body["status"] == "done"
        )
        limited = client.post("/api/v1/catalog/prefetch-runs", json={"limit": 2}).json()
        assert limited["total"] == 2
        assert client.get("/api/v1/catalog/prefetch-runs/pfr_missing").status_code == 404
        assert client.post("/api/v1/catalog/prefetch-runs/pfr_missing/cancel").status_code == 404


@BOTH_STORES
def test_prefetch_records_failures_and_continues(store_factory, monkeypatch, tmp_path) -> None:
    """单本失败不中断整批；原因如实记下；线路修好再跑同一批只补缺的那本。"""
    harness = _Harness(
        tmp_path,
        monkeypatch,
        [("a/好书.pdf", "b1", 1), ("b/坏书.pdf", "b2", 1), ("c/好书二.pdf", "b3", 1)],
        store=store_factory(),
    )
    harness.fail_prefix = "b/"
    with harness.anon() as client:
        assert client.post("/api/v1/catalog/sync-runs", json={}).status_code == 201
        run = client.post("/api/v1/catalog/prefetch-runs", json={}).json()
        done = _poll(
            client, f"/api/v1/catalog/prefetch-runs/{run['id']}", None, lambda body: body["status"] == "done"
        )
        assert (done["done"], done["cached"], done["failed"]) == (3, 2, 1)
        assert done["errors"][0]["title"] == "坏书.pdf"
        assert "下载失败" in done["errors"][0]["error"]

        harness.fail_prefix = ""
        repaired = client.post("/api/v1/catalog/prefetch-runs", json={}).json()
        finished = _poll(
            client, f"/api/v1/catalog/prefetch-runs/{repaired['id']}", None, lambda body: body["status"] == "done"
        )
        assert (finished["cached"], finished["failed"]) == (3, 0)
        assert harness.fetched.count("b/坏书.pdf") == 2  # 坏书重试了一次，好书没有重下


def test_prefetch_in_progress_is_not_mistaken_for_a_dead_run() -> None:
    """预取还在跑时查「最新一次」：必须回内存里那个正在跑的对象，不能读成副本误判中断。"""
    gate = threading.Event()

    async def scenario() -> None:
        mirror = TextbookMirror(
            _FakeJobs(waiting_ids=()),
            _FakeResources(),
            MemoryObjectStore(),
            lambda: _StaticFetcher(_PDF, gate=gate),
        )
        run = await mirror.start_prefetch([_target("rr_a"), _target("rr_b")])
        await asyncio.sleep(0.05)  # 让它开跑并卡在下载里

        latest = await mirror.latest_prefetch()
        by_id = await mirror.load_prefetch(run.id)

        assert latest is run and by_id is run
        assert run.status == "running"
        gate.set()
        await mirror.join_prefetch()

    asyncio.run(scenario())


@BOTH_STORES
def test_prefetch_progress_is_visible_while_books_are_downloading(store_factory, monkeypatch, tmp_path) -> None:
    """书还在下（慢）的时候轮询：状态保持 running，并带着在下那本书的分片进度。"""
    harness = _Harness(
        tmp_path,
        monkeypatch,
        [("a/甲书.pdf.1", "b1", 1), ("a/甲书.pdf.2", "b2", 1), ("b/乙书.pdf", "b3", 1)],
        store=store_factory(),
    )
    harness.gate = threading.Event()
    with harness.anon() as client:
        assert client.post("/api/v1/catalog/sync-runs", json={}).status_code == 201
        run = client.post("/api/v1/catalog/prefetch-runs", json={}).json()
        assert harness.first_part_written.wait(5)

        latest = client.get("/api/v1/catalog/prefetch-runs/latest").json()
        by_id = client.get(f"/api/v1/catalog/prefetch-runs/{run['id']}").json()
        for view in (latest, by_id):
            assert (view["id"], view["status"], view["done"]) == (run["id"], "running", 0)
            assert view["current"]["title"] == "甲书"
            assert (view["current"]["parts_fetched"], view["current"]["parts_total"]) == (1, 2)

        harness.gate.set()
        done = _poll(
            client, f"/api/v1/catalog/prefetch-runs/{run['id']}", None, lambda body: body["status"] == "done"
        )
        assert (done["cached"], done["failed"], done["current"]) == (2, 0, None)


@BOTH_STORES
def test_a_failed_import_still_shows_the_book_title(store_factory, monkeypatch, tmp_path) -> None:
    """没入库成功的任务没有 resources 记录——书名回目录条目拿，不把内部 id 当书名。"""
    harness = _Harness(
        tmp_path,
        monkeypatch,
        [("a/源仓库里没有的书.pdf", "b1", 1)],
        store=store_factory(),
    )
    harness.fail_prefix = "a/"
    resource_id = harness.seed("源仓库里没有的书")
    with harness.authed(monkeypatch) as (client, tokens):
        # 下载在等待窗口内就失败了：接口如实回 502 + 原因（任务行留在书架上）
        failed = client.post(
            "/api/v1/library/imports",
            json={"resource_id": resource_id, "permission_statement": True},
            headers=_bearer(tokens),
        )
        assert failed.status_code == 502
        listed = client.get("/api/v1/library/imports", headers=_bearer(tokens)).json()
        assert listed[0]["status"] == "failed"
        assert listed[0]["title"] == "源仓库里没有的书.pdf"


def test_import_without_login_is_refused_cleanly(monkeypatch, tmp_path) -> None:
    """免登录的本地模式做不了私有导入（任务按用户归属）——明确拒绝，不是 500。"""
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)])
    resource_id = harness.seed("书")
    with harness.anon() as client:
        refused = client.post(
            "/api/v1/library/imports",
            json={"resource_id": resource_id, "permission_statement": True},
        )
        assert refused.status_code == 422
        assert "登录" in refused.json()["detail"]
        assert harness.fetched == []


def _lose_object(store: ObjectStore, key: str) -> None:
    """存储侧把对象弄丢了（任务行与缓存元数据还在）。"""
    if isinstance(store, MinioObjectStore):
        store._client.drop(key)
    else:
        store._objects.pop(key)


@BOTH_STORES
def test_object_lost_behind_a_ready_job_is_410_not_500(store_factory, monkeypatch, tmp_path) -> None:
    """任务就绪、对象却没了：取回如实回 410「内容对象不存在」——不是 500。"""
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)], store=store_factory())
    resource_id = harness.seed("书")
    with harness.authed(monkeypatch) as (client, tokens):
        job = _import(client, _bearer(tokens), resource_id)
        assert job["status"] == "ready"
        _lose_object(harness.store, cache_keys(resource_id, "sha-sync-1")[0])
        url = f"/api/v1/library/imports/{job['id']}/file"
        gone = client.get(url, headers=_bearer(tokens))
        assert (gone.status_code, "不存在" in gone.json()["detail"]) == (410, True)
        assert client.head(url, headers=_bearer(tokens)).status_code == 410


@BOTH_STORES
def test_half_written_cache_is_a_miss_and_gets_repaired(store_factory, monkeypatch, tmp_path) -> None:
    """「元数据在、PDF 没了」按未命中处理：下一个人导入时重下一次并就绪。"""
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)], store=store_factory())
    resource_id = harness.seed("书")
    with harness.authed(monkeypatch) as (client, tokens):
        assert _import(client, _bearer(tokens), resource_id)["status"] == "ready"
        _lose_object(harness.store, cache_keys(resource_id, "sha-sync-1")[0])
        again = _import(client, _bearer(tokens, "bob"), resource_id)
        assert again["status"] == "ready"
        assert len(harness.fetched) == 2  # 缓存不完整：重下了一次
        url = f"/api/v1/library/imports/{again['id']}/file"
        assert client.get(url, headers=_bearer(tokens, "bob")).content == _PDF


def test_minio_cache_and_run_state_survive_a_restart(monkeypatch, tmp_path) -> None:
    """换一个进程接着用同一个 MinIO：上次的预取记录读得回来，缓存命中不重下。"""
    harness = _Harness(tmp_path, monkeypatch, [("a/书.pdf", "b1", 1)], store=minio_store())
    resource_id = harness.seed("书")
    with harness.anon() as client:  # 第一个进程：整批预取
        client.post("/api/v1/catalog/prefetch-runs", json={}).json()
        done = _poll(client, "/api/v1/catalog/prefetch-runs/latest", None, lambda body: body["status"] == "done")
        assert (done["cached"], len(harness.fetched)) == (1, 1)
    with harness.anon() as client:  # 第二个进程：记录还在，重跑一本都不下
        latest = client.get("/api/v1/catalog/prefetch-runs/latest").json()
        assert (latest["id"], latest["status"], latest["cached"]) == (done["id"], "done", 1)
        again = client.post("/api/v1/catalog/prefetch-runs", json={}).json()
        repeated = _poll(
            client, f"/api/v1/catalog/prefetch-runs/{again['id']}", None, lambda body: body["status"] == "done"
        )
        assert (repeated["cached"], len(harness.fetched)) == (1, 1)
    with harness.authed(monkeypatch) as (client, tokens):  # 第三个进程：用户导入直接就绪
        job = _import(client, _bearer(tokens), resource_id)
        assert (job["status"], len(harness.fetched)) == ("ready", 1)
