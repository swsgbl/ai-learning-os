"""定制课程管理（2026-12）：生成好的课程随时可以改，不用重新生成一门。

POST /api/v1/papers/{paper_id}/manage，一个端点五个动作：
- rename：改课程名（学习目标）；
- edit：手动改一章的标题 / 学习目标 / 练习；
- deepen：整门课加深一级（LLM 逐章改学习目标、练习、评分要点）；
- extend：在末尾续写 1-4 章（LLM）；
- optimize：按学习者写的要求逐章优化（LLM）。

权限与学习视图同一套规则（仅课程主人；他人 404）。有考试还没结束 409——
改到一半的卷子不能被换题。LLM 改稿在事务之外完成：改稿对不上、LLM 不可用时
课程原样不动；落库在一个事务里（草稿 plan、试卷门面、逐章练习题、审计一起成败）。
改过的课程，讲稿缓存作废。
"""
from __future__ import annotations

import asyncio
import copy
import json
import uuid
from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import build_audit_payload, current_owner_id, require_user
from app.api.routes.course_workflow import resolve_llm_config
from app.api.routes.study import (
    StudyViewOut,
    _build_study_view,
    _course_context,
    _lecture_cache,
)
from app.db.orm import CourseGenerationDraftRow, ExamSessionRow, PaperRow, QuestionRow
from app.domain.audit_chain import append_audit
from app.domain.course_management import (
    DEFAULT_RUBRIC,
    EXTEND_MAX,
    MAX_CHAPTERS,
    ChapterNotFound,
    CourseTooLong,
    RevisionMismatch,
    apply_revisions,
    deepen,
    edit_chapter,
    extend,
    paper_profile,
    rename_course,
)
from app.domain.llm_course_editor import (
    deepen_with_llm,
    extend_with_llm,
    optimize_with_llm,
)
from app.domain.llm_course_generator import LlmCourseUnavailable
from app.domain.questions import EssayAnswer
from app.repositories.memory import utc_now

router = APIRouter(prefix="/api/v1/papers", tags=["papers"])

Action = Literal["rename", "edit", "deepen", "extend", "optimize"]
_LLM_ACTIONS = frozenset({"deepen", "extend", "optimize"})
_OPEN_EXAM_STATUSES = ("created", "active")
_EMPTY_ANGLES = {"concept": "", "method": "", "mistake": "", "variant": ""}
# 记进 generation_note 的改动痕迹（保留最近几条，列宽 512）
_STAMPS = {
    "rename": "改名",
    "edit": "手改",
    "deepen": "加深一级",
    "extend": "续写",
    "optimize": "按要求优化",
}


class ManageRequest(BaseModel):
    action: Action
    # rename：新课程名
    goal: str | None = Field(default=None, max_length=512)
    # optimize：想怎么改
    note: str | None = Field(default=None, max_length=512)
    # extend：续写几章
    count: int | None = Field(default=None, ge=1, le=EXTEND_MAX)
    # edit：改哪一章、改成什么（传了哪项改哪项）
    chapter_no: int | None = Field(default=None, ge=1)
    title: str | None = Field(default=None, max_length=120)
    objectives: str | None = Field(default=None, max_length=600)
    assessment_stem: str | None = Field(default=None, max_length=600)


class ManageOut(BaseModel):
    action: Action
    # 给人看的一句回执（App / Web 原样显示）
    summary: str
    study: StudyViewOut


@router.post("/{paper_id}/manage", response_model=ManageOut)
async def manage_course(paper_id: str, payload: ManageRequest, request: Request) -> ManageOut:
    """改一门定制课程（动作见 action）。仅课程主人；有考试在进行 409；LLM 改稿失败课程不动。"""
    await require_user(request)
    owner = current_owner_id(request)
    sessionmaker = getattr(request.app.state, "sessionmaker", None)
    if sessionmaker is None:
        raise HTTPException(status_code=503, detail="Course generation requires a database")
    _validate(payload)
    async with sessionmaker() as session:
        _paper, _questions, draft = await _course_context(session, paper_id, owner)
        await _require_no_open_exam(session, paper_id)
    base = copy.deepcopy(draft.plan)
    chapters_before = len(base.get("outline") or [])
    if payload.action == "extend" and chapters_before + (payload.count or 0) > MAX_CHAPTERS:
        raise HTTPException(
            status_code=409, detail=f"课程最多 {MAX_CHAPTERS} 章，现在已有 {chapters_before} 章"
        )
    # LLM 改稿可达数十秒：放在事务之外，期间不占连接、不锁行
    revisions = (
        await asyncio.to_thread(_revise, payload, base, await resolve_llm_config(request))
        if payload.action in _LLM_ACTIONS
        else []
    )
    try:
        new_plan, summary = _apply(payload, base, revisions)
    except ChapterNotFound as cause:
        raise HTTPException(status_code=404, detail=str(cause)) from cause
    except CourseTooLong as cause:
        raise HTTPException(status_code=409, detail=str(cause)) from cause
    except RevisionMismatch as cause:
        raise HTTPException(
            status_code=503, detail="课程没有改动：LLM 改稿与课程章节对不上——可以重试"
        ) from cause
    # 审计先于事务构造（它要另开会话查用户名——事务中途不能跑别的会话），再随业务一起落库
    audit = await build_audit_payload(
        request,
        action=f"course.{payload.action}",
        target_type="generation_draft",
        target_id=draft.id,
        before={"chapters": chapters_before},
        after={"chapters": len(new_plan.get("outline") or [])},
    )
    async with sessionmaker() as session, session.begin():
        await _persist(
            session,
            draft_id=draft.id,
            paper_id=paper_id,
            base=draft.plan,
            plan=new_plan,
            action=payload.action,
            chapter_no=payload.chapter_no or 0,
            audit=audit,
        )
    _lecture_cache(request.app).drop(paper_id)
    async with sessionmaker() as session:
        paper, questions, draft = await _course_context(session, paper_id, owner)
    return ManageOut(
        action=payload.action, summary=summary, study=_build_study_view(paper, questions, draft)
    )


def _validate(payload: ManageRequest) -> None:
    """动作自带的参数：缺了、空了都 422（文案给人看）。"""
    blank = "不能为空白"
    if payload.action == "rename":
        if not (payload.goal or "").strip():
            raise HTTPException(status_code=422, detail=f"新课程名{blank}")
    elif payload.action == "edit":
        fields = {
            "标题": payload.title,
            "学习目标": payload.objectives,
            "练习": payload.assessment_stem,
        }
        if payload.chapter_no is None:
            raise HTTPException(status_code=422, detail="没有说要改哪一章")
        if all(value is None for value in fields.values()):
            raise HTTPException(status_code=422, detail="没有要改的内容（标题 / 学习目标 / 练习至少填一项）")
        for label, value in fields.items():
            if value is not None and not value.strip():
                raise HTTPException(status_code=422, detail=f"{label}{blank}")
    elif payload.action == "extend":
        if payload.count is None:
            raise HTTPException(status_code=422, detail=f"没有说要续写几章（1-{EXTEND_MAX}）")
    elif payload.action == "optimize" and not (payload.note or "").strip():
        raise HTTPException(status_code=422, detail="优化要求不能为空白——想怎么改，写一句")


def _revise(payload: ManageRequest, plan: dict, config) -> list[dict]:
    """LLM 逐章改稿（ deepen / extend / optimize）；不可用如实 503。"""
    goal = str(plan.get("goal") or "")
    try:
        if payload.action == "deepen":
            return deepen_with_llm(goal, plan, config)
        if payload.action == "extend":
            return extend_with_llm(goal, plan, payload.count or 1, config)
        return optimize_with_llm(goal, plan, payload.note or "", config)
    except LlmCourseUnavailable as cause:
        raise HTTPException(status_code=503, detail=f"课程没有改动：{cause}") from cause


def _apply(payload: ManageRequest, plan: dict, revisions: list[dict]) -> tuple[dict, str]:
    """plan 变换 + 给人看的回执。"""
    chapters = len(plan.get("outline") or [])
    if payload.action == "rename":
        return rename_course(plan, payload.goal or ""), f"课程已改名为「{(payload.goal or '').strip()[:40]}」"
    if payload.action == "edit":
        updated = edit_chapter(
            plan,
            payload.chapter_no or 0,
            title=payload.title,
            objectives=payload.objectives,
            assessment_stem=payload.assessment_stem,
        )
        return updated, f"第 {payload.chapter_no} 章已更新"
    if payload.action == "deepen":
        updated, capped = deepen(plan, revisions)
        summary = f"已加深全部 {chapters} 章（难度各上调一级）"
        if capped:
            summary = f"已加深 {chapters} 章（其中 {capped} 章已是最高难度 5/5，只更新了内容）"
        return updated, summary
    if payload.action == "extend":
        updated = extend(plan, revisions)
        return updated, f"已续写 {len(revisions)} 章，现在共 {len(updated['outline'])} 章"
    updated = apply_revisions(plan, revisions)
    return updated, f"已按你的要求优化全部 {chapters} 章"


async def _require_no_open_exam(session: AsyncSession, paper_id: str) -> None:
    """有一场考试还没结束（没交卷、也没过截止时间）就不让改——改到一半的卷子不能被换题。"""
    rows = (
        await session.execute(
            select(ExamSessionRow.status, ExamSessionRow.end_at).where(
                ExamSessionRow.paper_id == paper_id,
                ExamSessionRow.status.in_(_OPEN_EXAM_STATUSES),
            )
        )
    ).all()
    now = datetime.now(UTC)
    for status, end_at in rows:
        still_open = status == "created" or end_at is None or _aware(end_at) > now
        if still_open:
            raise HTTPException(
                status_code=409, detail="这门课有一场考试还没交卷——先交卷（或等它结束）再改课程"
            )


async def _persist(
    session: AsyncSession,
    *,
    draft_id: str,
    paper_id: str,
    base: dict,
    plan: dict,
    action: Action,
    chapter_no: int = 0,
    audit: dict | None = None,
) -> None:
    """一个事务里落库：草稿 plan → 试卷门面 → 逐章练习题 → 审计。"""
    draft = await session.get(CourseGenerationDraftRow, draft_id)
    if draft is None:
        raise HTTPException(status_code=404, detail="课程不存在")
    await _require_no_open_exam(session, paper_id)
    # 改稿期间这门课可能已经被另一个请求改过：对着旧内容改出来的稿子不落库
    if (draft.plan or {}) != (base or {}):
        raise HTTPException(status_code=409, detail="这门课刚被改动过——请刷新后重试")
    draft.plan = plan
    draft.goal = str(plan.get("goal") or draft.goal)
    draft.chapter_count = len(plan.get("outline") or [])
    # 认课程的精确锚点（老课程只靠标题回退认出——改名之后那条路就断了，先把它接上）
    draft.materialized_paper_id = paper_id
    stamp = f"手改第 {chapter_no} 章" if action == "edit" else _STAMPS[action]
    draft.generation_note = f"{draft.generation_note}；{utc_now():%Y-%m-%d} {stamp}"[-512:]
    paper = await session.get(PaperRow, paper_id)
    if paper is None:
        raise HTTPException(status_code=404, detail="试卷不存在")
    for name, value in paper_profile(plan).items():
        setattr(paper, name, value)
    await _sync_questions(session, paper_id, plan)
    if audit is not None:
        await append_audit(session, audit, clock=utc_now)


async def _sync_questions(session: AsyncSession, paper_id: str, plan: dict) -> None:
    """逐章练习题与课程对齐：每章一道开放题（materialize 的形态）。

    已有的题原地更新（题号不变——错题本、历史报告还认得它）；续写出来的新章补新题。
    """
    rows = (
        (
            await session.execute(
                select(QuestionRow).where(QuestionRow.paper_id == paper_id).order_by(QuestionRow.sort_order)
            )
        )
        .scalars()
        .all()
    )
    by_order = {row.sort_order: row for row in rows}
    outline = plan.get("outline") or []
    assessments = plan.get("assessments") or []
    for position, chapter in enumerate(outline, start=1):
        assessment = assessments[position - 1] if position <= len(assessments) else {}
        number = chapter.get("chapter_no", position)
        rubric = assessment.get("rubric_points") or DEFAULT_RUBRIC
        fields = {
            "stem": assessment.get("stem") or f"第 {number} 章练习",
            "difficulty": int(chapter.get("difficulty", 3) or 3),
            "knowledge": [assessment.get("concept_id") or chapter.get("concept_id") or ""],
            "answer": json.dumps(EssayAnswer(rubric_points=rubric).model_dump(), ensure_ascii=False),
        }
        row = by_order.get(position)
        if row is None:
            session.add(
                QuestionRow(
                    id=f"q_{uuid.uuid4().hex}",
                    paper_id=paper_id,
                    question_type="essay",
                    options=[],
                    explanation="",
                    angles=dict(_EMPTY_ANGLES),
                    score=10.0,
                    sort_order=position,
                    **fields,
                )
            )
        else:
            for name, value in fields.items():
                setattr(row, name, value)


def _aware(value: datetime) -> datetime:
    """SQLite 存回来的时间是 naive 的（按 UTC 写入）。"""
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)
