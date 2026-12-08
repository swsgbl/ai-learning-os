"""M8-00 release-reality: MinIO-backed object store must survive restarts.

Docker audit blocker 3: compose started MinIO but the API had no S3_*
config, so make_object_store silently fell back to MemoryObjectStore --
uploads vanished on restart. Fixes under test:

1. bucket initialization - MinioObjectStore creates a missing bucket
   idempotently at startup (fresh MinIO volumes ship with no buckets,
   so the first upload would otherwise fail);
2. backend selection - S3_* fully configured selects the MinIO backend
   (boto3 stubbed at sys.modules, no network); partial config falls
   back to the in-memory store;
3. compose wiring - the api service receives S3_* pointing at the minio
   service and waits for it to be healthy.
"""
from __future__ import annotations

import sys
import types
from pathlib import Path

import pytest
import yaml
from botocore.exceptions import ClientError

from app.storage.objectstore import (
    MemoryObjectStore,
    MinioObjectStore,
    make_object_store,
)
from tests._fake_s3 import FakeS3Client, client_error, minio_store

COMPOSE_FILE = Path(__file__).resolve().parents[3] / "infra" / "docker-compose.yml"


class _FakeExceptions:
    ClientError = type("ClientError", (Exception,), {})


class _FakeS3Client:
    """head_bucket 不存在 -> ClientError -> create_bucket 被调用（记录后不再抛）。"""

    def __init__(self, existing: set[str] | None = None) -> None:
        self.existing = existing or set()
        self.created: list[str] = []
        self.exceptions = _FakeExceptions()

    def head_bucket(self, Bucket: str) -> None:
        if Bucket not in self.existing:
            raise self.exceptions.ClientError({"Error": {"Code": "404"}}, "HeadBucket")

    def create_bucket(self, Bucket: str) -> None:
        self.created.append(Bucket)
        self.existing.add(Bucket)


def _settings(**overrides):
    class _S:
        s3_endpoint = None
        s3_bucket = None
        s3_access_key = None
        s3_secret_key = None

    s = _S()
    for k, v in overrides.items():
        setattr(s, k, v)
    return s


def test_missing_bucket_is_created_idempotently() -> None:
    """全新 MinIO 卷无 bucket -> 启动时创建；已存在 -> 不重复创建。"""
    fresh = _FakeS3Client()
    MinioObjectStore("http://minio:9000", "aios-objects", "k", "s", client=fresh)
    assert fresh.created == ["aios-objects"]

    existing = _FakeS3Client(existing={"aios-objects"})
    MinioObjectStore("http://minio:9000", "aios-objects", "k", "s", client=existing)
    assert existing.created == []


def test_make_object_store_selects_minio_when_configured(monkeypatch) -> None:
    """S3_* 四项齐全 -> MinIO 后端（boto3 桩掉，无网络）；缺任一 -> 内存替身。"""
    fake = _FakeS3Client(existing={"aios-objects"})
    monkeypatch.setitem(
        sys.modules, "boto3", types.SimpleNamespace(client=lambda *_a, **_kw: fake)
    )
    store = make_object_store(
        _settings(
            s3_endpoint="http://minio:9000",
            s3_bucket="aios-objects",
            s3_access_key="aios",
            s3_secret_key="s",
        ),
    )
    assert isinstance(store, MinioObjectStore)
    assert not isinstance(store, MemoryObjectStore)

    fallback = make_object_store(_settings(s3_endpoint="http://minio:9000"))
    assert isinstance(fallback, MemoryObjectStore)


def test_compose_wires_s3_and_minio_dependency() -> None:
    """compose api 服务注入 S3_*（指向 minio）且 depends_on minio healthy。"""
    compose = yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8"))
    api = compose["services"]["api"]
    env = api["environment"]
    assert env["S3_ENDPOINT"] == "http://minio:9000"
    assert env["S3_BUCKET"]
    assert env["S3_ACCESS_KEY"] and env["S3_SECRET_KEY"]
    assert api["depends_on"]["minio"]["condition"] == "service_healthy"
    # minio 自身必须有健康门（api 等 healthy 才有意义）
    assert "healthcheck" in compose["services"]["minio"]


# ---------------------------------------------------------------- 读缺键的契约（2026-12-09 生产回归）
# MinIO 实现读不存在的键抛 botocore ClientError(NoSuchKey)，而调用方（取回 410、
# 教材缓存未命中走下载）只认 KeyError——生产上教材导入整条路 500，测试全绿：
# 单元测试只有内存替身，这里的替身客户端当时连 get_object 都没有。


def test_minio_get_missing_key_raises_keyerror() -> None:
    """缺键 → KeyError（与内存实现同一契约）；原始 ClientError 留在 __cause__ 里。"""
    store = minio_store()
    with pytest.raises(KeyError) as caught:
        store.get("catalog-cache/rr_missing/abc.json")
    assert caught.value.args[0] == "catalog-cache/rr_missing/abc.json"
    assert isinstance(caught.value.__cause__, ClientError)
    assert store.exists("catalog-cache/rr_missing/abc.json") is False


def test_minio_numeric_404_is_also_a_missing_key() -> None:
    """个别 S3 兼容实现回数字码 404——同样算缺键。"""
    with pytest.raises(KeyError):
        minio_store(fail_get_with="404").get("k")


@pytest.mark.parametrize("code", ["NoSuchBucket", "AccessDenied", "SlowDown", "InternalError"])
def test_minio_storage_failures_are_not_mistaken_for_missing_keys(code: str) -> None:
    """桶没了 / 没权限 / 限流 / 内部错误是存储侧故障——原样上抛，绝不冒充未命中。"""
    with pytest.raises(ClientError) as caught:
        minio_store(fail_get_with=code).get("k")
    assert caught.value.response["Error"]["Code"] == code


def test_two_backends_one_contract() -> None:
    """同一套操作在两种后端上结果一致：缺键、写入、读回、覆盖、删除、删除幂等。"""
    for make_store in (MemoryObjectStore, minio_store):
        store = make_store()
        key = "catalog-cache/rr_book/0f3.pdf"
        assert store.exists(key) is False
        with pytest.raises(KeyError):
            store.get(key)
        payload = bytes(range(256)) * 300
        store.put(key, payload, content_type="application/pdf")
        assert store.exists(key) is True
        assert store.get(key) == payload
        store.put(key, b"%PDF-overwritten")
        assert store.get(key) == b"%PDF-overwritten"
        store.delete(key)
        assert store.exists(key) is False
        with pytest.raises(KeyError):
            store.get(key)
        store.delete(key)  # 删一个不存在的键不报错


def test_fake_client_matches_real_minio_error_shape() -> None:
    """替身自身的保真度：缺键时抛的就是 botocore ClientError，错误码 NoSuchKey。"""
    client = FakeS3Client()
    store = MinioObjectStore("http://minio:9000", "aios-objects", "k", "s", client=client)
    store.put("a/b.pdf", b"%PDF-1.7")
    with pytest.raises(ClientError) as caught:
        client.get_object(Bucket="aios-objects", Key="a/missing.pdf")
    assert caught.value.response["Error"]["Code"] == "NoSuchKey"
    assert client_error("GetObject", "NoSuchKey", "x", 404).response["Error"]["Code"] == "NoSuchKey"
