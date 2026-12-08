"""M18-003 导入任务持久化：查找 / 重试重置 / 进度 / 就绪 / 失败。

归属语义沿用 M9-02：`get_owned` 对他人任务返回 None（调用方转 404，不暴露
存在性）；blob 的 key 命名空间不是授权依据——每次读取都先过这里。
"""
from __future__ import annotations

import uuid
from collections.abc import Callable
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.db.orm import ContentBlobRow, IngestJobRow
from app.repositories.memory import utc_now

#: 等镜像下载的进行态。进程重启后任务会停在这里——没有内存态可恢复，
#: 由轮询方（GET /imports/{id}）重新排队：缓存已完整就直接就绪，否则重下。
WAITING_STATUSES: tuple[str, ...] = ("queued", "downloading")
#: 可重试的失败终态——用户再点一次「导入」即重新排队（以前失败一次就永远失败）
RETRYABLE_STATUSES: tuple[str, ...] = ("failed", "incomplete_parts")


def _to_db(value: datetime) -> datetime:
    return value.astimezone(UTC)


class IngestJobRepository:
    def __init__(
        self,
        sessionmaker: async_sessionmaker[AsyncSession],
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        self._sessionmaker = sessionmaker
        self._clock = clock

    async def find(self, owner_id: str | None, resource_id: str) -> IngestJobRow | None:
        async with self._sessionmaker() as session:
            return (
                await session.execute(
                    select(IngestJobRow).where(
                        (IngestJobRow.owner_id == owner_id)
                        & (IngestJobRow.resource_id == resource_id)
                    )
                )
            ).scalar_one_or_none()

    async def get_owned(self, job_id: str, owner_id: str | None) -> IngestJobRow | None:
        async with self._sessionmaker() as session:
            row = await session.get(IngestJobRow, job_id)
            if row is None or row.owner_id != owner_id:
                return None
            return row

    async def create(
        self, *, owner_id: str | None, resource_id: str, parts_total: int
    ) -> IngestJobRow:
        async with self._sessionmaker() as session:
            row = IngestJobRow(
                id=f"ij_{uuid.uuid4().hex[:22]}",
                owner_id=owner_id,
                resource_id=resource_id,
                status="queued",
                parts_total=parts_total,
                created_at=_to_db(self._clock()),
                updated_at=_to_db(self._clock()),
            )
            session.add(row)
            await session.commit()
            return row

    async def reset_for_retry(self, job_id: str) -> IngestJobRow:
        """失败终态 → 重新排队（已就绪的任务不动——那不是重试）。"""
        async with self._sessionmaker() as session:
            row = await session.get(IngestJobRow, job_id)
            if row is None:
                raise LookupError(job_id)
            if row.status in RETRYABLE_STATUSES:
                row.status = "queued"
                row.parts_fetched = 0
                row.sha256 = ""
                row.size_bytes = 0
                row.assembled_object_key = ""
                row.error = ""
                row.updated_at = _to_db(self._clock())
                await session.commit()
            return row

    async def waiting(self, resource_id: str) -> list[IngestJobRow]:
        """同一条目下所有等待下载的任务（可能属于多个用户——搭同一班下载）。"""
        async with self._sessionmaker() as session:
            rows = (
                await session.execute(
                    select(IngestJobRow).where(
                        (IngestJobRow.resource_id == resource_id)
                        & (IngestJobRow.status.in_(WAITING_STATUSES))
                    )
                )
            ).scalars().all()
            return list(rows)

    async def set_progress(self, resource_id: str, *, parts_fetched: int) -> int:
        """把下载进度写到该条目全部等待中的任务上；返回更新的行数。"""
        now = _to_db(self._clock())
        async with self._sessionmaker() as session:
            result = await session.execute(
                select(IngestJobRow).where(
                    (IngestJobRow.resource_id == resource_id)
                    & (IngestJobRow.status.in_(WAITING_STATUSES))
                )
            )
            rows = result.scalars().all()
            for row in rows:
                row.status = "downloading"
                row.parts_fetched = parts_fetched
                row.updated_at = now
            await session.commit()
            return len(rows)

    async def finalize(
        self,
        job_id: str,
        *,
        sha256: str,
        size_bytes: int,
        object_key: str,
        owner_scope: str,
    ) -> IngestJobRow | None:
        """任务就绪 + 登记内容对象（幂等：已 ready 的任务原样返回，不重复登记）。"""
        now = _to_db(self._clock())
        async with self._sessionmaker() as session:
            row = await session.get(IngestJobRow, job_id)
            if row is None or row.status == "ready":
                return row
            row.status = "ready"
            row.parts_fetched = row.parts_total
            row.sha256 = sha256
            row.size_bytes = size_bytes
            row.assembled_object_key = object_key
            row.error = ""
            row.updated_at = now
            session.add(
                ContentBlobRow(
                    id=f"cb_{uuid.uuid4().hex[:22]}",
                    owner_id=row.owner_id,
                    resource_id=row.resource_id,
                    job_id=row.id,
                    owner_scope=owner_scope,
                    object_key=object_key,
                    sha256=sha256,
                    size_bytes=size_bytes,
                    mime_type="application/pdf",
                    created_at=now,
                )
            )
            await session.commit()
            return row

    async def fail_waiting(self, resource_id: str, status: str, detail: str) -> int:
        """该条目全部等待中的任务置失败态（如实写原因）；返回更新的行数。"""
        now = _to_db(self._clock())
        async with self._sessionmaker() as session:
            result = await session.execute(
                select(IngestJobRow).where(
                    (IngestJobRow.resource_id == resource_id)
                    & (IngestJobRow.status.in_(WAITING_STATUSES))
                )
            )
            rows = result.scalars().all()
            for row in rows:
                row.status = status
                row.error = detail[:500]
                row.updated_at = now
            await session.commit()
            return len(rows)

    async def mark_failed(self, job_id: str, status: str, detail: str) -> IngestJobRow | None:
        """单个任务置失败态（目录层就发现的问题——如缺片）。"""
        async with self._sessionmaker() as session:
            row = await session.get(IngestJobRow, job_id)
            if row is None:
                return None
            row.status = status
            row.error = detail[:500]
            row.updated_at = _to_db(self._clock())
            await session.commit()
            return row
