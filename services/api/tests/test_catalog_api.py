"""M18-001 课程目录 API 契约测试（审计 Prompt 1：幂等/差量/许可默认/检索）。

GitHub tree 抓取打桩（不真实外网）；auth-off 模式（require_admin 放行）
覆盖同步语义，auth-on 覆盖权限边界。
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

SQLITE_URL = "sqlite+aiosqlite:///./test_catalog_api.db"

_TREE_V1: list[tuple[str, str, int | None]] = [
    ("初中/数学/人教版/七年级上册.pdf", "blob-a1", 2048),
    ("初中/数学/人教版/七年级上册.pdf.1", "blob-a2", 35_000_000),
    ("初中/数学/人教版/七年级上册.pdf.2", "blob-a3", 35_000_000),
    ("大学/高等数学/同济第七版.pdf", "blob-b1", 8_000_000),
    ("README.md", "blob-r", 100),
]
_TREE_V2: list[tuple[str, str, int | None]] = [
    # 七年级上册消失；新增线性代数；高数 blob 更新
    ("大学/高等数学/同济第七版.pdf", "blob-b1-new", 8_100_000),
    ("大学/线性代数/清华版.pdf", "blob-c1", 5_000_000),
]


@pytest.fixture()
def app_client(monkeypatch: pytest.MonkeyPatch, tmp_path):
    import app.api.routes.catalog as catalog_route
    from app.core.config import get_settings

    url = f"sqlite+aiosqlite:///{tmp_path / 'catalog.db'}"
    state = {"sha": "sha-v1", "tree": _TREE_V1}

    def _fake_fetch(branch: str = "main", **_kw):
        return state["sha"], state["tree"]

    monkeypatch.setattr(catalog_route, "_fetch_tree", _fake_fetch)
    get_settings.cache_clear()

    with TestClient(create_app(url)) as client:
        yield client, state
    get_settings.cache_clear()


def test_sync_creates_records_with_metadata_only_permission(app_client) -> None:
    """首次同步：归一化条目入库 + 许可默认 metadata_only（审计 02 §3）。"""
    client, _ = app_client
    run = client.post("/api/v1/catalog/sync-runs", json={})
    assert run.status_code == 201, run.text
    counters = run.json()["counters"]
    # 3 blob → 归组 2 条目（分片组 + 单文件）：created=2
    assert counters["created"] == 2
    assert counters["unchanged"] == 0

    results = client.get("/api/v1/catalog/search", params={"q": "同济"}).json()
    assert len(results) == 1
    entry = results[0]
    assert entry["education_stage"] == "大学"
    assert entry["subject"] == "高等数学"
    assert entry["permission_status"] == "metadata_only"
    assert entry["source_url"].startswith("https://raw.githubusercontent.com/")
    assert "sha-v1" in entry["source_url"]


def test_parts_grouped_into_one_entry(app_client) -> None:
    """.pdf.1/.2 归组为单条目（parts_count=2——逻辑文件引用）。"""
    client, _ = app_client
    client.post("/api/v1/catalog/sync-runs", json={})
    results = client.get("/api/v1/catalog/search", params={"q": "七年级"}).json()
    assert len(results) == 1
    assert results[0]["parts_count"] == 2
    assert results[0]["source_path"].endswith("七年级上册.pdf")


def test_sync_idempotent_same_commit(app_client) -> None:
    """同 commit 重跑：全 unchanged（幂等——审计 02 §4.1 验收）。"""
    client, _ = app_client
    client.post("/api/v1/catalog/sync-runs", json={})
    again = client.post("/api/v1/catalog/sync-runs", json={})
    assert again.status_code == 201
    counters = again.json()["counters"]
    assert counters["created"] == 0
    assert counters["updated"] == 0
    assert counters["unchanged"] == 2
    # 不重复（provider+source_path 唯一）
    assert len(client.get("/api/v1/catalog/search").json()) == 2


def test_sync_diff_on_new_commit(app_client) -> None:
    """新 commit：新增 created / 变更 updated / 消失 unavailable（差量如实）。"""
    client, state = app_client
    client.post("/api/v1/catalog/sync-runs", json={})
    state["sha"] = "sha-v2"
    state["tree"] = _TREE_V2
    run = client.post("/api/v1/catalog/sync-runs", json={})
    counters = run.json()["counters"]
    assert counters["created"] == 1  # 线性代数
    assert counters["updated"] == 1  # 高数 blob 变
    assert counters["unchanged"] == 0
    assert counters["unavailable"] == 1  # 七年级上册组消失（不删历史）
    # 历史记录仍在（引用稳定）
    results = client.get("/api/v1/catalog/search", params={"q": "七年级"}).json()
    assert len(results) == 1


def test_search_filters(app_client) -> None:
    """学段/学科过滤。"""
    client, _ = app_client
    client.post("/api/v1/catalog/sync-runs", json={})
    uni = client.get(
        "/api/v1/catalog/search", params={"stage": "大学", "subject": "高等数学"}
    ).json()
    assert [r["title"] for r in uni] == ["同济第七版.pdf"]
    mid = client.get("/api/v1/catalog/search", params={"stage": "初中"}).json()
    assert len(mid) == 1


def test_resource_detail_404(app_client) -> None:
    client, _ = app_client
    assert client.get("/api/v1/catalog/resources/rr_missing").status_code == 404


def test_sync_records_sizes_and_backfills_older_rows(app_client, tmp_path) -> None:
    """目录记下每本书的大小（导入进度条的「共多少」）；旧目录行没记的，同一 commit 重跑补上。"""
    import json
    import sqlite3

    client, _ = app_client
    client.post("/api/v1/catalog/sync-runs", json={})
    db_path = tmp_path / "catalog.db"

    def stored() -> dict[str, tuple[list, dict]]:
        with sqlite3.connect(db_path) as conn:
            return {
                path: (json.loads(parts), json.loads(meta))
                for path, parts, meta in conn.execute(
                    "SELECT source_path, parts_json, metadata_json FROM resource_records"
                )
            }

    group = "初中/数学/人教版/七年级上册.pdf"
    group_parts, group_meta = stored()[group]
    assert [part["size"] for part in group_parts] == [35_000_000, 35_000_000]
    assert group_meta["size_bytes"] == 70_000_000  # 分片组 = 各片之和
    assert stored()["大学/高等数学/同济第七版.pdf"][1]["size_bytes"] == 8_000_000

    # 同一 commit 再跑：幂等，全 unchanged
    assert client.post("/api/v1/catalog/sync-runs", json={}).json()["counters"]["unchanged"] == 2

    # 「旧目录」：同一 commit 但当年没记大小 → 重跑补记，并如实计 updated
    unsized = json.dumps([{"part_index": p["part_index"], "source_path": p["source_path"]} for p in group_parts])
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE resource_records SET metadata_json=?, parts_json=? WHERE source_path=?",
            (json.dumps({"source_blob_count": 2}), unsized, group),
        )
    counters = client.post("/api/v1/catalog/sync-runs", json={}).json()["counters"]
    assert (counters["updated"], counters["unchanged"]) == (1, 1)
    assert stored()[group] == (group_parts, group_meta)


def test_sync_requires_admin_when_auth_on(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """auth-on：普通用户触发同步 403（目录事实源是管理操作）。"""
    from app.core.config import get_settings

    monkeypatch.setenv("AUTH_SECRET", "m18-001-catalog-secret-0123456789abcdef")
    get_settings.cache_clear()
    url = f"sqlite+aiosqlite:///{tmp_path / 'catalog_auth.db'}"
    try:
        with TestClient(create_app(url)) as client:
            client.post(
                "/api/v1/auth/register",
                json={"username": "alice", "password": "password-123"},
            )
            token = client.post(
                "/api/v1/auth/login",
                json={"username": "alice", "password": "password-123"},
            ).json()["access_token"]
            denied = client.post(
                "/api/v1/catalog/sync-runs",
                json={},
                headers={"Authorization": f"Bearer {token}"},
            )
            assert denied.status_code == 403
            # 搜索可用（登录用户只读）
            ok = client.get(
                "/api/v1/catalog/search", headers={"Authorization": f"Bearer {token}"}
            )
            assert ok.status_code == 200
    finally:
        monkeypatch.delenv("AUTH_SECRET", raising=False)
        get_settings.cache_clear()


def test_sync_failure_records_failed_run(app_client) -> None:
    """抓取失败：run 落 failed + 502 如实（不虚构目录）。"""
    client, state = app_client

    import httpx

    def _boom(**_kw):
        raise httpx.ConnectError("network down")

    import app.api.routes.catalog as catalog_route

    original = catalog_route._fetch_tree
    catalog_route._fetch_tree = _boom
    try:
        failed = client.post("/api/v1/catalog/sync-runs", json={})
        assert failed.status_code == 502
    finally:
        catalog_route._fetch_tree = original
    _ = state


def _recorded_runs(url: str) -> dict[str, tuple[str, str]]:
    """直接读库里的同步记录：id →（状态、原因）。"""
    import sqlite3

    with sqlite3.connect(url.split(":///", 1)[1]) as connection:
        return {
            run_id: (status, error)
            for run_id, status, error in connection.execute("select id, status, error from catalog_sync_runs")
        }


def test_every_failed_step_closes_the_run_record(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """记录先以 running 落库，之后任何一步失败都要标成 failed。

    以前只有「抓取失败」一条路会标；校验失败、落库失败、意料之外的异常都留下永远的 running
    （生产上留过一条 2026-10-23 的，一个多月后还显示 running）。
    """
    import httpx

    import app.api.routes.catalog as catalog_route
    from app.core.config import get_settings
    from app.domain.catalog import CatalogSyncError

    def _raise(error):
        def _fail(*_args, **_kwargs):
            raise error

        return _fail

    cases = [
        ("抓取失败", "_fetch_tree", _raise(httpx.ConnectError("network down")), 502, "目录抓取失败：ConnectError"),
        ("目录校验失败", "summarize_sync", _raise(CatalogSyncError("目录不是分片结构")), 422, "目录不是分片结构"),
        ("意料之外的异常", "_fetch_tree", _raise(ValueError("意料之外")), ValueError, "ValueError"),
    ]
    get_settings.cache_clear()
    try:
        for index, (name, target, replacement, outcome, error) in enumerate(cases):
            url = f"sqlite+aiosqlite:///{tmp_path / f'close-{index}.db'}"
            with monkeypatch.context() as patch:
                patch.setattr(catalog_route, "_fetch_tree", lambda *a, **k: ("sha-v1", _TREE_V1))
                patch.setattr(catalog_route, target, replacement)
                with TestClient(create_app(url)) as client:
                    if isinstance(outcome, int):
                        assert client.post("/api/v1/catalog/sync-runs", json={}).status_code == outcome, name
                    else:  # 程序异常原样上抛（线上是 500），不吞掉
                        with pytest.raises(outcome):
                            client.post("/api/v1/catalog/sync-runs", json={})
            assert list(_recorded_runs(url).values()) == [("failed", error)], name
    finally:
        get_settings.cache_clear()


def test_a_failure_while_writing_records_closes_the_run_record(monkeypatch, tmp_path) -> None:
    """落库那一步库出故障：记录标成 failed，程序异常原样上抛（线上是 500）。"""
    import app.api.routes.catalog as catalog_route
    from app.core.config import get_settings

    url = f"sqlite+aiosqlite:///{tmp_path / 'db-down.db'}"
    real = catalog_route._ensure_provider
    calls = []

    async def _fail_on_the_second_call(session):
        # 第一次在写 running 记录之前（照常）；第二次在落库那一步——这时库出故障
        calls.append(1)
        if len(calls) > 1:
            raise RuntimeError("db down")
        return await real(session)

    monkeypatch.setattr(catalog_route, "_fetch_tree", lambda *a, **k: ("sha-v1", _TREE_V1))
    monkeypatch.setattr(catalog_route, "_ensure_provider", _fail_on_the_second_call)
    get_settings.cache_clear()
    try:
        with TestClient(create_app(url)) as client, pytest.raises(RuntimeError):
            client.post("/api/v1/catalog/sync-runs", json={})
        assert list(_recorded_runs(url).values()) == [("failed", "RuntimeError")]
    finally:
        get_settings.cache_clear()


def test_a_run_left_running_by_a_dead_process_is_closed_at_the_next_sync(monkeypatch, tmp_path) -> None:
    """同步只要几秒：running 超过一小时的记录是进程中断留下的，下次同步时收尾；刚开始的不动。"""
    import sqlite3
    from datetime import UTC, datetime, timedelta

    import app.api.routes.catalog as catalog_route
    from app.core.config import get_settings

    url = f"sqlite+aiosqlite:///{tmp_path / 'abandoned.db'}"
    monkeypatch.setattr(catalog_route, "_fetch_tree", lambda *a, **k: ("sha-v1", _TREE_V1))
    get_settings.cache_clear()
    try:
        with TestClient(create_app(url)):  # 建表
            pass
        started = lambda ago: (datetime.now(UTC) - ago).strftime("%Y-%m-%d %H:%M:%S.%f")
        with sqlite3.connect(url.split(":///", 1)[1]) as connection:
            connection.executemany(
                "insert into catalog_sync_runs (id, provider_id, commit_sha, status, counters_json, error, started_at)"
                " values (?, 'rp_chinatextbook', '', 'running', '{}', '', ?)",
                [
                    ("csr_abandoned_old", started(timedelta(days=47))),
                    ("csr_abandoned_new", started(timedelta(minutes=5))),
                ],
            )
        with TestClient(create_app(url)) as client:
            assert client.post("/api/v1/catalog/sync-runs", json={}).status_code == 201
    finally:
        get_settings.cache_clear()

    runs = _recorded_runs(url)
    assert runs["csr_abandoned_old"] == ("failed", catalog_route._ABANDONED_ERROR)
    assert runs["csr_abandoned_new"] == ("running", "")
    assert [value for key, value in runs.items() if "abandoned" not in key] == [("succeeded", "")]


def test_search_tokenized_and_semantics(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    """分词 AND 搜索（用户实测修复：真机搜「一年级数学」返回空）。

    「一年级数学」拆两词分别命中路径的 数学/…/一年级 段——此前整串
    LIKE 不连续匹配不到；且 title 命中排前（数学一年级册 > 体育一年级册）。
    """
    import app.api.routes.catalog as catalog_route
    from app.core.config import get_settings

    url = f"sqlite+aiosqlite:///{tmp_path / 'tok.db'}"
    tree = [
        ("初中/数学/人教版/七年级上册.pdf", "b1", 10),
        ("小学/数学/人教版/义务教育教科书·数学一年级上册.pdf", "b2", 10),
        ("小学/体育与健康/人教版/义务教育教科书·体育与健康一年级全一册.pdf", "b3", 10),
    ]
    monkeypatch.setattr(catalog_route, "_fetch_tree", lambda *a, **k: ("sha-tok", tree))
    get_settings.cache_clear()
    with TestClient(create_app(url)) as client:
        run = client.post("/api/v1/catalog/sync-runs", json={})
        assert run.status_code == 201, run.text

        # 「一年级数学」两词 AND——只出数学一年级册（体育册不含「数学」词）
        results = client.get("/api/v1/catalog/search", params={"q": "一年级数学"}).json()
        assert len(results) == 1, [r["title"] for r in results]
        assert "数学" in results[0]["title"] and "一年级" in results[0]["title"]

        # 空格分词同义
        spaced = client.get("/api/v1/catalog/search", params={"q": "一年级 数学"}).json()
        assert len(spaced) == 1

        # 单词「一年级」命中两册（title 相关度相同——都在书名中）
        single = client.get("/api/v1/catalog/search", params={"q": "一年级"}).json()
        titles = [r["title"] for r in single]
        assert len(single) == 2, titles

        # subject 抽词使「数学」只命中 subject=数学 的册（体育册被滤除）
        math_only = client.get("/api/v1/catalog/search", params={"q": "数学"}).json()
        subjects = {r["subject"] for r in math_only}
        assert subjects == {"数学"}, subjects
        assert all("体育" not in r["title"] for r in math_only)

        # 整串不命中场景保持如实（「不存在词」→ 0）
        none = client.get("/api/v1/catalog/search", params={"q": "化学物理"}).json()
        assert none == []
