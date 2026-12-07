"""M15-024 学习模式（先学习再考试）：章节学习材料 + 逐章练习。

- GET /api/v1/papers/{paper_id}/study：该卷的学习视图——按章组织
  （标题/学习目标/概念解释/该章练习题），来自课程 plan 的 lessons +
  outline + assessments（materialize 时固化进 paper 关联的课程草稿）。
- 学习流：读章节目标与解释 → 练该章的题（逐题提交即时判分）→ 下一章
  → 全部完成后可整卷模拟考。此前只有"直接考试"无学习阶段（用户核心
  反馈：学习系统应先学习再考试）。
- GET /api/v1/papers/{paper_id}/lecture：AI 讲师讲稿——整门课按章成稿
  （LLM 讲解；不可用的章用模板兜底，永远有内容可讲），App 的朗读器
  逐段合成播放。
- 非 materialize 卷（无课程来源）404 如实。
"""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes.auth import current_owner_id, require_user
from app.db.orm import CourseGenerationDraftRow, PaperRow, QuestionRow
from app.domain.course_workflow import matches_course_title
from app.domain.lecture_generator import (
    LectureCache,
    build_lecture,
    lecture_course,
)
from app.domain.llm_course_generator import LlmCourseConfig

router = APIRouter(prefix="/api/v1/papers", tags=["papers"])


class StudyQuestionOut(BaseModel):
    question_id: str
    stem: str
    question_type: str
    options: dict | None = None


class StudyChapterOut(BaseModel):
    chapter_no: int
    title: str
    difficulty: int
    objectives: str
    assessment_stem: str
    questions: list[StudyQuestionOut]


class StudyViewOut(BaseModel):
    paper_id: str
    paper_title: str
    goal: str
    chapter_count: int
    chapters: list[StudyChapterOut]


class LectureSectionOut(BaseModel):
    chapter_no: int
    heading: str
    paragraphs: list[str]
    takeaway: str
    source: str = Field(pattern="^(llm|template)$")


class LectureOut(BaseModel):
    paper_id: str
    title: str
    goal: str
    source: str = Field(pattern="^(llm|template|mixed)$")
    intro: list[str]
    sections: list[LectureSectionOut]
    outro: list[str]


def _build_study_view(paper: PaperRow, questions: list[QuestionRow], draft: CourseGenerationDraftRow) -> StudyViewOut:
    plan = draft.plan if isinstance(draft.plan, dict) else {}
    outline = plan.get("outline", [])
    lessons = plan.get("lessons", [])
    assessments = plan.get("assessments", [])
    # materialize 的题目按章概念归属（LLM 动态课程 concept_id=llm:N）
    by_concept: dict[str, list[QuestionRow]] = {}
    for q in questions:
        # QuestionRow 用 knowledge（JSON list）存概念 id 列表
        for cid in (q.knowledge if isinstance(q.knowledge, list) else []):
            if isinstance(cid, str):
                by_concept.setdefault(cid, []).append(q)
    chapters = []
    for i, ch in enumerate(outline):
        lesson = lessons[i] if i < len(lessons) else {}
        assessment = assessments[i] if i < len(assessments) else {}
        concept_id = ch.get("concept_id", f"llm:{i+1}")
        ch_questions = by_concept.get(concept_id, [])
        # 概念未命中题目时按序号兜底（单题/章的 LLM 课程常见）。
        # QuestionRow 没有 sequence 字段（以前写 q.sequence，走到这条兜底就是 500）
        if not ch_questions:
            ch_questions = [q for q in questions if q.sort_order == i + 1]
        chapters.append(
            StudyChapterOut(
                chapter_no=ch.get("chapter_no", i + 1),
                title=ch.get("title", f"第{i+1}章"),
                difficulty=int(ch.get("difficulty", 3)),
                objectives=lesson.get("objectives", ""),
                assessment_stem=assessment.get("stem", ""),
                questions=[
                    StudyQuestionOut(
                        question_id=q.id,
                        stem=q.stem,
                        question_type=q.question_type,
                        options=q.options if isinstance(q.options, dict) else None,
                    )
                    for q in ch_questions
                ],
            )
        )
    return StudyViewOut(
        paper_id=paper.id,
        paper_title=paper.title,
        goal=plan.get("goal", draft.goal),
        chapter_count=len(chapters),
        chapters=chapters,
    )


async def _course_context(session, paper_id: str, owner: str | None) -> tuple[PaperRow, list[QuestionRow], CourseGenerationDraftRow]:
    """试卷 + 题目 + 课程草稿（学习视图与讲稿共用一套归属与查找规则）。"""
    paper = (await session.execute(select(PaperRow).where(PaperRow.id == paper_id))).scalar_one_or_none()
    if paper is None:
        raise HTTPException(status_code=404, detail="试卷不存在")
    if owner is not None and paper.owner_id not in (None, owner):
        raise HTTPException(status_code=404, detail="试卷不存在")
    questions = (
        (
            await session.execute(
                select(QuestionRow)
                .where(QuestionRow.paper_id == paper_id)
                .order_by(QuestionRow.sort_order)
            )
        )
        .scalars()
        .all()
    )
    # M15-024：经 materialized_paper_id 反查课程草稿（plan 含学习材料）。
    # 同一份试卷可能被多个草稿回写（重新生成 / 重试）：取最新的一个。以前用
    # scalar_one_or_none，出现第二条草稿整个学习视图就 500（现网 2026-12-07 实测）
    course_papers = await CoursePapers.load(session)
    draft = course_papers.draft_for(paper)
    if draft is None or not draft.plan:
        raise HTTPException(status_code=404, detail="该试卷无课程来源（非定制课程，无学习视图）")
    return paper, list(questions), draft


class CoursePapers:
    """哪些试卷是定制课程、对应哪一份课程草稿——学习视图与试卷列表共用同一套认定规则。

    精确关联优先：materialize 把生成的试卷 id 回写到草稿的 materialized_paper_id。
    没有关联的按 owner + 标题回退：0032 迁移之前生成的课程，以及 materialize 回写一度失效的
    那段时间生成的课程（当时把纯 id 字符串当字典取值，回写从未生效），只有标题这一个线索。
    """

    def __init__(self, linked: set[str], drafts: list[CourseGenerationDraftRow]) -> None:
        self._linked = linked
        self._drafts = drafts  # 新 → 旧

    @classmethod
    async def load(cls, session: AsyncSession) -> CoursePapers:
        linked = set(
            (
                await session.execute(
                    select(CourseGenerationDraftRow.materialized_paper_id).where(
                        CourseGenerationDraftRow.materialized_paper_id.isnot(None)
                    )
                )
            )
            .scalars()
            .all()
        )
        drafts = list(
            (
                await session.execute(
                    select(CourseGenerationDraftRow)
                    .where(
                        or_(
                            CourseGenerationDraftRow.goal.isnot(None),
                            CourseGenerationDraftRow.materialized_paper_id.isnot(None),
                        )
                    )
                    .order_by(CourseGenerationDraftRow.created_at.desc())
                )
            )
            .scalars()
            .all()
        )
        return cls({paper_id for paper_id in linked if paper_id}, drafts)

    def is_course(self, paper_id: str, paper_title: str, paper_owner: str | None) -> bool:
        return self.draft_for_id(paper_id, paper_title, paper_owner) is not None

    def draft_for(self, paper: PaperRow) -> CourseGenerationDraftRow | None:
        return self.draft_for_id(paper.id, paper.title, paper.owner_id)

    def draft_for_id(self, paper_id: str, paper_title: str, paper_owner: str | None) -> CourseGenerationDraftRow | None:
        linked = next((d for d in self._drafts if paper_id in self._linked and d.materialized_paper_id == paper_id), None)
        if linked is not None:
            return linked
        return next(
            (
                d
                for d in self._drafts
                if d.owner_id == paper_owner and matches_course_title(paper_title, d.goal)
            ),
            None,
        )


@router.get("/{paper_id}/study", response_model=StudyViewOut)
async def paper_study_view(request: Request, paper_id: str) -> StudyViewOut:
    """学习视图（章节目标+解释+逐章练习题）——材料卷（materialize）专属。"""
    await require_user(request)
    owner = current_owner_id(request)
    async with request.app.state.sessionmaker() as session:
        paper, questions, draft = await _course_context(session, paper_id, owner)
        return _build_study_view(paper, questions, draft)


def _lecture_cache(app) -> LectureCache:
    cache = getattr(app.state, "lecture_cache", None)
    if cache is None:
        cache = LectureCache()
        app.state.lecture_cache = cache
    return cache


@router.get("/{paper_id}/lecture", response_model=LectureOut)
async def paper_lecture(request: Request, paper_id: str) -> LectureOut:
    """AI 讲师讲稿：整门课按章成稿。LLM 讲解不可用的章回落模板，来源逐章如实标注。"""
    await require_user(request)
    from app.api.routes.course_workflow import resolve_llm_config

    owner = current_owner_id(request)
    async with request.app.state.sessionmaker() as session:
        paper, questions, draft = await _course_context(session, paper_id, owner)
    plan = draft.plan if isinstance(draft.plan, dict) else {}
    course = lecture_course(paper, questions, plan)
    config: LlmCourseConfig = await resolve_llm_config(request)
    cache = _lecture_cache(request.app)
    key = (paper_id, config.model or "")
    cached = cache.get(key)
    if cached is not None:
        return cached
    lecture = await build_lecture(course, config, paper_id)
    cache.put(key, lecture)
    return lecture
