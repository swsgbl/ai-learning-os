"""boto3 S3 客户端替身——错误面照真实 MinIO 的行为来，不是随手抛个异常。

2026-12-09 的生产回归出在这里：内存对象存储读缺键抛 ``KeyError``，MinIO 实现抛的是
``botocore ClientError(NoSuchKey)``，而调用方只认 ``KeyError``——当时的替身客户端连
``get_object`` 都没有，测试里从没走过「MinIO 后端 + 缺键」。有了这个替身，
「同一套流程换上 MinIO 后端再跑一遍」的测试才写得出来。
"""
from __future__ import annotations

import io
from types import SimpleNamespace

from botocore.exceptions import ClientError

from app.storage.objectstore import MinioObjectStore

BUCKET = "aios-objects"


def client_error(operation: str, code: str, message: str, status: int) -> ClientError:
    """与 botocore 真实抛出的形状一致（Error.Code / ResponseMetadata.HTTPStatusCode）。"""
    return ClientError(
        {"Error": {"Code": code, "Message": message}, "ResponseMetadata": {"HTTPStatusCode": status}},
        operation,
    )


class FakeS3Client:
    """只实现对象存储用到的方法；错误码与 botocore 真实返回一致。"""

    def __init__(self, *, buckets: tuple[str, ...] = (BUCKET,), fail_get_with: str | None = None) -> None:
        self._buckets: dict[str, dict[str, tuple[bytes, str | None]]] = {name: {} for name in buckets}
        # 真客户端的 client.exceptions.ClientError（NoSuchKey 等都是它的子类）
        self.exceptions = SimpleNamespace(ClientError=ClientError)
        #: 设了就让每次读取都以这个错误码失败（模拟存储侧故障）
        self.fail_get_with = fail_get_with
        self.calls: list[str] = []

    def head_bucket(self, Bucket: str) -> None:
        self.calls.append("HeadBucket")
        if Bucket not in self._buckets:
            raise client_error("HeadBucket", "404", "Not Found", 404)

    def create_bucket(self, Bucket: str) -> None:
        self.calls.append("CreateBucket")
        self._buckets.setdefault(Bucket, {})

    def put_object(self, Bucket: str, Key: str, Body: bytes, **extra) -> None:
        self.calls.append("PutObject")
        self._bucket(Bucket, "PutObject")[Key] = (bytes(Body), extra.get("ContentType"))

    def get_object(self, Bucket: str, Key: str) -> dict:
        self.calls.append("GetObject")
        objects = self._bucket(Bucket, "GetObject")
        if self.fail_get_with is not None:
            raise client_error("GetObject", self.fail_get_with, "storage-side failure", 500)
        if Key not in objects:
            raise client_error("GetObject", "NoSuchKey", "The specified key does not exist.", 404)
        return {"Body": io.BytesIO(objects[Key][0])}

    def head_object(self, Bucket: str, Key: str) -> dict:
        self.calls.append("HeadObject")
        objects = self._bucket(Bucket, "HeadObject")
        if Key not in objects:
            # HeadObject 的应答没有正文，botocore 只能给出数字码
            raise client_error("HeadObject", "404", "Not Found", 404)
        return {"ContentLength": len(objects[Key][0]), "ContentType": objects[Key][1]}

    def delete_object(self, Bucket: str, Key: str) -> None:
        self.calls.append("DeleteObject")
        self._bucket(Bucket, "DeleteObject").pop(Key, None)

    def _bucket(self, name: str, operation: str) -> dict[str, tuple[bytes, str | None]]:
        if name not in self._buckets:
            raise client_error(operation, "NoSuchBucket", "The specified bucket does not exist.", 404)
        return self._buckets[name]

    def keys(self, bucket: str = BUCKET) -> list[str]:
        return sorted(self._buckets.get(bucket, {}))

    def drop(self, key: str, bucket: str = BUCKET) -> None:
        """绕过对象存储直接弄丢一个对象（模拟「元数据在、内容没了」）。"""
        self._buckets[bucket].pop(key, None)


def minio_store(**kwargs) -> MinioObjectStore:
    """带替身客户端的 MinIO 后端——行为与连真 MinIO 时同一个类、同一段代码。"""
    return MinioObjectStore("http://minio:9000", BUCKET, "k", "s", client=FakeS3Client(**kwargs))
