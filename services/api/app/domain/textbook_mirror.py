"""教材共享镜像 + 出站线路容错（纯逻辑——不依赖 FastAPI 与数据库）。

为什么要有它（2026-12 真机反馈「手机端下载不了」的两处根因）：
- 以前每个用户点「导入」都在那次 HTTP 请求里同步去 GitHub 拉整本书，
  而且只走出站代理。代理上游一断（现网实测 RemoteProtocolError：
  Server disconnected without sending a response），所有人的导入一起
  失败；书一大，手机端还会先超时。
- 目录教材的 PDF 字节对所有用户完全相同——下载一次放进对象存储的
  共享缓存（catalog-cache/{条目}/{commit}.pdf），之后谁要都是秒到，
  管理员也可以整批预取。

安全边界（与 M18-003 一致）：
- URL 只由服务端按目录条目拼（commit + 分片路径），不接受外部 URL；
- 代理与直连都只打固定域 raw.githubusercontent.com——直连兜底不扩大
  SSRF 面；
- 逐片限大小（超限立即中止）；分片流式追加写入调用方给的文件对象，
  不整本进内存。
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from collections.abc import Callable, Sequence
from contextlib import ExitStack
from dataclasses import asdict, dataclass
from typing import BinaryIO

import httpx

from app.domain.ingest import PartManifest, enforce_size_limit
from app.storage.objectstore import ObjectStore

#: 目录教材 raw 内容域（与 catalog.py 的 _RAW_BASE 一致）
RAW_BASE = "https://raw.githubusercontent.com/TapXWorld/ChinaTextbook"

#: 共享缓存根前缀（与用户私有命名空间 private/ 并列——共享的是目录公开教材的字节）
CACHE_ROOT = "catalog-cache"

USER_AGENT = "aios-textbook-mirror"

_SAFE_SEGMENT = re.compile(r"^[A-Za-z0-9_-]+$")
_PDF_MAGIC = b"%PDF-"


class MirrorError(ValueError):
    """缓存键非法或缓存元数据损坏。"""


class RangeNotSatisfiable(ValueError):
    """请求的字节区间超出文件范围（HTTP 416）。"""


#: 整批预取的顺序：主科先入库（顾客最常搜的），同学段内再按学科/路径
_STAGE_ORDER = {"小学": 0, "初中": 1, "高中": 2}
_SUBJECT_ORDER = {
    "语文": 0, "数学": 1, "英语": 2, "物理": 3, "化学": 4, "生物": 5, "历史": 6,
    "地理": 7, "道德与法治": 8, "政治": 9, "科学": 10,
}


def prefetch_sort_key(stage: str, subject: str, source_path: str) -> tuple[int, int, str]:
    """预取排序键（不在词表里的学段/学科排在后面，不猜）。"""
    return (_STAGE_ORDER.get(stage, 9), _SUBJECT_ORDER.get(subject, 99), source_path)


# ---------------------------------------------------------------- 缓存键与元数据


def cache_keys(resource_id: str, commit_sha: str) -> tuple[str, str]:
    """(pdf_key, meta_key)——按目录 commit 定位：同一 commit 的字节不可变。"""
    for name, value in (("resource_id", resource_id), ("commit_sha", commit_sha)):
        if not _SAFE_SEGMENT.match(value or ""):
            raise MirrorError(f"{name} 含非法字符，拒绝拼缓存键")
    base = f"{CACHE_ROOT}/{resource_id}/{commit_sha}"
    return f"{base}.pdf", f"{base}.json"


@dataclass(frozen=True, slots=True)
class CacheMeta:
    sha256: str
    size_bytes: int
    parts_total: int
    title: str
    commit_sha: str
    fetched_at: str


def read_cache_meta(store: ObjectStore, resource_id: str, commit_sha: str) -> CacheMeta | None:
    """已完整入库的镜像元数据；没有或只有半成品 → None。

    写入顺序是先 PDF 后元数据，所以「元数据在 + PDF 在」才算完整；
    元数据在而 PDF 丢了按未命中处理（重新下载会一并覆盖）。
    """
    pdf_key, meta_key = cache_keys(resource_id, commit_sha)
    try:
        raw = store.get(meta_key)
    except KeyError:
        return None
    try:
        data = json.loads(raw)
        meta = CacheMeta(
            sha256=str(data["sha256"]),
            size_bytes=int(data["size_bytes"]),
            parts_total=int(data["parts_total"]),
            title=str(data.get("title", "")),
            commit_sha=str(data.get("commit_sha", "")),
            fetched_at=str(data.get("fetched_at", "")),
        )
    except (ValueError, KeyError, TypeError) as cause:
        raise MirrorError("镜像元数据损坏") from cause
    if not store.exists(pdf_key):
        return None
    return meta


def write_cache(
    store: ObjectStore,
    resource_id: str,
    commit_sha: str,
    pdf: bytes,
    *,
    title: str,
    parts_total: int,
    fetched_at: str,
) -> CacheMeta:
    """写共享缓存（先 PDF 后元数据——读者以元数据为「完整」标志）。"""
    pdf_key, meta_key = cache_keys(resource_id, commit_sha)
    if not pdf.startswith(_PDF_MAGIC):
        raise MirrorError("镜像内容不是合法 PDF（缺 %PDF- 魔数）——拒绝入库")
    meta = CacheMeta(
        sha256=hashlib.sha256(pdf).hexdigest(),
        size_bytes=len(pdf),
        parts_total=parts_total,
        title=title,
        commit_sha=commit_sha,
        fetched_at=fetched_at,
    )
    store.put(pdf_key, pdf, content_type="application/pdf")
    store.put(
        meta_key,
        json.dumps(asdict(meta), ensure_ascii=False).encode("utf-8"),
        content_type="application/json",
    )
    return meta


# ---------------------------------------------------------------- 出站线路


@dataclass(frozen=True, slots=True)
class OutboundRoute:
    """一条出站线路。proxy=None 即直连（并且忽略环境变量里的代理）。"""

    name: str
    proxy: str | None = None


def outbound_routes(proxy: str | None) -> tuple[OutboundRoute, ...]:
    """按尝试顺序：显式代理在前（部署在不可直达的网络时仍走隧道），直连兜底。"""
    if proxy:
        return (OutboundRoute("proxy", proxy), OutboundRoute("direct", None))
    return (OutboundRoute("direct", None),)


def _client_for(route: OutboundRoute) -> httpx.Client:
    return httpx.Client(
        timeout=httpx.Timeout(connect=15.0, read=120.0, write=120.0, pool=120.0),
        # 「直连」就是真直连：不被容器里的 HTTP(S)_PROXY 悄悄改道
        trust_env=False,
        follow_redirects=True,
        proxy=route.proxy,
        headers={"User-Agent": USER_AGENT},
    )


class PartFetchError(RuntimeError):
    """全线路重试后仍拉不到分片（不吞、不折算成功）。"""

    def __init__(self, message: str, *, missing_part: bool = False) -> None:
        super().__init__(message)
        #: 上游 404/410——分片在源仓库不存在（目录与内容不一致），重试无意义
        self.missing_part = missing_part


#: 上游明确说「没有这个分片」的状态码——换线路、重试都不会变好
_MISSING_STATUSES = frozenset({404, 410})

#: 每写这么多字节回传一次进度（1 MiB——大书也有细粒度，回调开销可忽略）
_CHUNK_BYTES = 1024 * 1024


class PartFetcher:
    """按数值序串行拉分片，逐片追加写入 dest。

    线路容错：每片先走上次成功的线路（粘住——不每片都先撞一次坏代理），
    失败（连不上/超时/对端断开/5xx/429）立刻换下一条线路；所有线路都
    失败才退避重试，至多 attempts 轮。全部耗尽抛 PartFetchError。
    """

    def __init__(
        self,
        *,
        routes: Sequence[OutboundRoute] | None = None,
        client_for: Callable[[OutboundRoute], httpx.Client] = _client_for,
        attempts: int = 3,
        backoff_seconds: float = 2.0,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._routes = tuple(routes) if routes is not None else outbound_routes(None)
        self._client_for = client_for
        self._attempts = max(1, attempts)
        self._backoff_seconds = backoff_seconds
        self._sleep = sleep
        self._sticky: str | None = None

    def fetch(
        self,
        *,
        commit_sha: str,
        manifest: PartManifest,
        dest: BinaryIO,
        on_progress: Callable[[int, int], None] | None = None,
        on_bytes: Callable[[int, int | None], None] | None = None,
        should_stop: Callable[[], bool] | None = None,
    ) -> int:
        """下载全部分片并追加写入 dest；返回写入的总字节数。

        on_progress(已完成的片数, 总片数)：每下完一片一次。
        on_bytes(已写入的总字节数, 目前已知的大小或 None)：每写一块一次——
        大书单片也要让用户看见字节在涨，而不是长时间停在「0/1 片」；已知
        大小是上游逐片声明的 Content-Length 累加（后面的片还没开始就还不知道）。
        should_stop 在每片开始前检查——True 即中止（关停时的协作式取消；
        正在下的一片会下完，线程本身杀不掉）。
        """
        if not self._routes:
            raise ValueError("至少需要一条出站线路")
        total = len(manifest.entries)
        written = 0
        tracker = _ByteProgress(on_bytes)
        with ExitStack() as stack:
            clients = {
                route.name: stack.enter_context(self._client_for(route)) for route in self._routes
            }
            for done, (index, part_path) in enumerate(manifest.entries, start=1):
                if should_stop is not None and should_stop():
                    raise PartFetchError("下载已中止（服务关停）")
                url = f"{RAW_BASE}/{commit_sha}/{part_path}"
                tracker.start_part(index, written)
                written += self._get(clients, url, part_path, dest, written, tracker.report)
                if on_progress is not None:
                    on_progress(done, total)
        return written

    def _get(
        self,
        clients: dict[str, httpx.Client],
        url: str,
        part_path: str,
        dest: BinaryIO,
        before: int,
        report: Callable[[int, int | None], None],
    ) -> int:
        """把一片流式追加进 dest（从偏移 before 起），返回这一片的字节数。

        线路中途断开就换线路从头下这一片：每次尝试先退回到 before，不把
        半片留在文件里。边下边限流——超限立即中止，不等整片落盘。
        """
        last = ""
        for attempt in range(1, self._attempts + 1):
            for route in self._ordered():
                size = 0
                part_total: int | None = None
                try:
                    dest.seek(before)
                    dest.truncate()
                    with clients[route.name].stream("GET", url) as resp:
                        resp.raise_for_status()
                        part_total = _declared_length(resp)
                        for chunk in resp.iter_bytes(chunk_size=_CHUNK_BYTES):
                            size += len(chunk)
                            enforce_size_limit(before + size)
                            dest.write(chunk)
                            report(size, part_total)
                            part_total = None
                except httpx.HTTPStatusError as cause:
                    if cause.response.status_code in _MISSING_STATUSES:
                        raise PartFetchError(
                            f"分片 {part_path} 在源仓库不存在（HTTP "
                            f"{cause.response.status_code}）——目录与内容不一致",
                            missing_part=True,
                        ) from cause
                    last = self._describe(route, cause)
                except httpx.HTTPError as cause:
                    last = self._describe(route, cause)
                else:
                    self._sticky = route.name
                    return size
            if attempt < self._attempts:
                self._sleep(self._backoff_seconds * attempt)
        raise PartFetchError(
            f"分片 {part_path} 下载失败（{self._attempts} 轮 × {len(self._routes)} 条线路）——{last}"
        )

    def _ordered(self) -> tuple[OutboundRoute, ...]:
        """上次成功的线路排第一，其余保持配置顺序。"""
        if self._sticky is None:
            return self._routes
        first = tuple(r for r in self._routes if r.name == self._sticky)
        return first + tuple(r for r in self._routes if r.name != self._sticky)

    @staticmethod
    def _describe(route: OutboundRoute, cause: Exception) -> str:
        return f"线路 {route.name}：{type(cause).__name__}: {cause}"[:300]


def _declared_length(resp: httpx.Response) -> int | None:
    """上游声明的这一片字节数（进度展示用）；压缩传输或没声明就是 None。"""
    if resp.headers.get("Content-Encoding"):
        return None
    value = resp.headers.get("Content-Length", "")
    return int(value) if value.isdigit() else None


class _ByteProgress:
    """按字节计进度：换线路重下一片时这一片从头计，声明过的大小不重复累加。"""

    def __init__(self, on_bytes: Callable[[int, int | None], None] | None) -> None:
        self._on_bytes = on_bytes
        self._declared: dict[int, int] = {}
        self._index = 0
        self._base = 0

    def start_part(self, index: int, base: int) -> None:
        self._index = index
        self._base = base

    def report(self, size: int, part_total: int | None) -> None:
        if self._on_bytes is None:
            return
        if part_total is not None:
            self._declared[self._index] = part_total
        known = sum(self._declared.values()) if self._declared else None
        self._on_bytes(self._base + size, known)


# ---------------------------------------------------------------- 文件取回：字节区间


@dataclass(frozen=True, slots=True)
class ByteRange:
    start: int
    end: int  # 含端点


def parse_byte_range(header: str | None, size: int) -> ByteRange | None:
    """解析单区间 `Range: bytes=a-b`（文件接口的断点续传）。

    返回 None = 不限区间（整文件 200）；超出范围抛 RangeNotSatisfiable（416）。
    多区间与非 bytes 单位按 RFC 7233 允许的做法直接忽略（整文件）。
    """
    value = (header or "").strip()
    if not value:
        return None
    unit, _, spec = value.partition("=")
    if unit.strip().lower() != "bytes" or "," in spec:
        return None
    first, _, last = spec.strip().partition("-")
    if not first.isdigit():
        # 后缀区间 bytes=-N：最后 N 字节
        suffix = int(last) if last.isdigit() else 0
        if suffix == 0 or size == 0:
            raise RangeNotSatisfiable(f"无法满足的字节区间：{value}")
        return ByteRange(max(0, size - suffix), size - 1)
    start = int(first)
    if start >= size:
        raise RangeNotSatisfiable(f"无法满足的字节区间：{value}")
    end = min(int(last), size - 1) if last.isdigit() and int(last) >= start else size - 1
    return ByteRange(start, end)
