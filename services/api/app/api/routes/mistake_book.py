"""错题本 API：全部考试里答错过的题的一处汇总（与复习队列同源的实时投影）。

- GET /api/v1/student/mistake-book：条目 + 全量计数 + 知识点计数；status / knowledge 筛选只影响 items。
- GET /api/v1/student/mistake-book/export?format=csv|anki：同一份记录的文本导出（打印走 Web 页面）。
- 实时从学习事件投影（不落库，天然幂等，ADR 29）；now 显式指定可做确定性投影（与复习队列一致）。
- 归属：事件源读取复用 all_learning_streams——auth on 时只含当前用户的考试。
"""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, Query, Request, Response

from app.api.routes.student import all_learning_streams
from app.api.schemas import (
    ConceptMistakesOut,
    MistakeBookOut,
    MistakeCountsOut,
    MistakeOptionOut,
    MistakeRecordOut,
)
from app.domain.mistake_book import (
    DEFAULT_LIMIT,
    STATUS_FILTERS,
    MistakeBook,
    MistakeCounts,
    MistakeRecord,
    derive_mistake_book,
    filter_records,
    to_anki,
    to_csv,
)
from app.domain.models import Paper

router = APIRouter(prefix="/api/v1/student/mistake-book", tags=["student"])

_STATUS_PATTERN = f"^({'|'.join(STATUS_FILTERS)})$"
_EXPORTERS = {
    "csv": (to_csv, "text/csv; charset=utf-8", "csv"),
    "anki": (to_anki, "text/plain; charset=utf-8", "txt"),
}


def _anchor(raw: str | None) -> datetime:
    if raw is None:
        return datetime.now(UTC)
    try:
        return datetime.fromisoformat(raw)
    except ValueError as cause:
        raise HTTPException(
            status_code=422, detail=f"now 不是合法 ISO 时间: {raw}"
        ) from cause


async def _book(request: Request, anchor: datetime) -> MistakeBook:
    if getattr(request.app.state, "student_state", None) is None:
        raise HTTPException(status_code=503, detail="Mistake book requires a database")
    streams = await all_learning_streams(request)
    papers: dict[str, Paper] = {}
    for paper_id in {stream.paper_id for stream in streams}:
        paper = await request.app.state.repository.get_paper(paper_id)
        if paper is not None:
            papers[paper_id] = paper
    return derive_mistake_book(streams, papers, now=anchor)


def _counts_out(counts: MistakeCounts) -> MistakeCountsOut:
    return MistakeCountsOut(
        open=counts.open,
        reviewing=counts.reviewing,
        mastered=counts.mastered,
        total=counts.total,
    )


def _record_out(item: MistakeRecord) -> MistakeRecordOut:
    return MistakeRecordOut(
        paper_id=item.paper_id,
        question_id=item.question_id,
        question_type=item.question_type,
        paper_title=item.paper_title,
        stem=item.stem,
        options=[
            MistakeOptionOut(key=option.key, text=option.text)
            for option in item.options
        ],
        wrong_answers=list(item.wrong_answers),
        last_wrong_answer=item.last_wrong_answer,
        expected=item.expected,
        explanation=item.explanation,
        diagnosis=item.diagnosis,
        knowledge=list(item.knowledge),
        exam_id=item.exam_id,
        status=item.status,
        wrong_count=item.wrong_count,
        attempt_count=item.attempt_count,
        correct_streak=item.correct_streak,
        first_wrong_at=item.first_wrong_at.isoformat(),
        last_wrong_at=item.last_wrong_at.isoformat(),
        last_seen_at=item.last_seen_at.isoformat(),
        interval_days=item.interval_days,
        next_review_at=item.next_review_at.isoformat(),
        overdue_ratio=item.overdue_ratio,
    )


@router.get("", response_model=MistakeBookOut)
async def get_mistake_book(
    request: Request,
    status: str = Query("active", pattern=_STATUS_PATTERN),
    knowledge: str | None = None,
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=1000),
    now: str | None = None,
) -> MistakeBookOut:
    """错题本：从未答错的题不出现；同一张卷多次作答合并为一条。"""
    book = await _book(request, _anchor(now))
    items = filter_records(book, status=status, knowledge=knowledge, limit=limit)
    return MistakeBookOut(
        generated_at=book.generated_at.isoformat(),
        status=status,
        knowledge=knowledge,
        counts=_counts_out(book.counts),
        concepts=[
            ConceptMistakesOut(
                concept_id=concept.concept_id,
                open=concept.open,
                reviewing=concept.reviewing,
                mastered=concept.mastered,
                total=concept.total,
            )
            for concept in book.concepts
        ],
        item_count=len(items),
        items=[_record_out(item) for item in items],
    )


@router.get("/export")
async def export_mistake_book(
    request: Request,
    format: str = Query("csv", pattern="^(csv|anki)$"),
    status: str = Query("active", pattern=_STATUS_PATTERN),
    knowledge: str | None = None,
    now: str | None = None,
) -> Response:
    """文本导出：CSV（Excel 可直接打开）或 Anki 导入文件（.txt，正面题干 / 背面答案与解析）。"""
    book = await _book(request, _anchor(now))
    items = filter_records(book, status=status, knowledge=knowledge)
    render, media_type, extension = _EXPORTERS[format]
    return Response(
        content=render(items),
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="mistake-book-{book.generated_at:%Y%m%d}.{extension}"'
        },
    )
