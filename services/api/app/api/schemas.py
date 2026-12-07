from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class StartExamRequest(BaseModel):
    mode: Literal["voice", "exam"] = "exam"


class SaveAnswerRequest(BaseModel):
    sequence: int = Field(gt=0)
    question_id: str
    answer: str


class SubmitRequest(BaseModel):
    pass


class OptionOut(BaseModel):
    key: str
    text: str


class AnglesOut(BaseModel):
    concept: str
    method: str
    mistake: str
    variant: str


class PaperOut(BaseModel):
    id: str
    title: str
    subtitle: str
    source: str
    university: str | None
    year: int | None
    subject: str
    difficulty: str
    duration_minutes: int
    tags: list[str]
    origin_url: str | None
    # M15-007: 当前用户自有卷 = true（materialize 的定制课程）；公共卷 = false
    mine: bool = False
    # 这份试卷是不是「定制课程」（由课程草稿生成、有学习视图和讲稿）。
    # 自有卷不全是课程（导入卷等）；None = 这个接口没有判定，客户端自行回退
    is_course: bool | None = None


class PublicQuestionOut(BaseModel):
    id: str
    type: str
    stem: str
    options: list[OptionOut]


class ReviewQuestionOut(PublicQuestionOut):
    answer: str
    explanation: str
    angles: AnglesOut
    knowledge: list[str]


class ExamSessionOut(BaseModel):
    exam_id: str
    paper_id: str
    paper_title: str
    mode: str
    status: str
    server_started_at: str
    server_end_at: str
    server_remaining_seconds: int
    questions: list[PublicQuestionOut]
    answers: dict[str, str]
    next_sequence: int


class RubricCriterionOut(BaseModel):
    point: str
    achieved: bool | None
    evidence_id: str | None = None


class RubricOut(BaseModel):
    """M2-10 essay 结构化判分明细（prompt pack E schema）。"""

    rule_version: str
    criteria: list[RubricCriterionOut]
    score_ratio: float | None = None
    confidence: float
    judge_model: str
    prompt_hash: str = ""


class GradedItemOut(BaseModel):
    question_id: str
    given: str
    correct: bool | None
    expected: str
    explanation: str
    angles: AnglesOut
    rubric: RubricOut | None = None


class ReportItemOut(BaseModel):
    question_id: str
    sequence: int
    question_type: str
    stem: str
    given: str
    expected: str
    correct: bool | None
    score: float | None
    max_score: float
    explanation: str
    knowledge: list[str]
    evidence_ids: list[str]
    score_ratio: float | None = None


class ConceptScoreOut(BaseModel):
    concept: str
    correct: int
    total: int
    reviewed: int
    ratio: float | None = None


class RemediationTaskOut(BaseModel):
    kind: str
    title: str
    detail: str
    question_id: str


class MistakeEntryOut(BaseModel):
    question_id: str
    stem: str
    given: str
    expected: str
    explanation: str
    diagnosis: str
    knowledge: list[str]
    evidence_ids: list[str]
    remediation_task_ids: list[int]


class ReportOut(BaseModel):
    """M2-11 考试报告：总分/题分/概念分/错题/解析/补救任务/证据链接。"""

    exam_id: str
    paper_title: str
    mode: str
    score: int
    score_earned: float
    score_max: float
    correct_count: int
    total_count: int
    reviewed_count: int
    items: list[ReportItemOut]
    concepts: list[ConceptScoreOut]
    mistakes: list[MistakeEntryOut]
    remediation_tasks: list[RemediationTaskOut]
    evidence_ids: list[str]


class LearningEventOut(BaseModel):
    """M3-01 标准化学习事件：answer_events 的确定性投影（04 号文档 §2.14）。"""

    sequence: int
    event_type: str
    question_id: str
    concept_ids: list[str]
    difficulty: int
    answer: str
    correctness: bool | None
    latency_ms: int
    attempt_number: int
    hint_used: bool
    occurred_at: str
    user_id: str | None = None


class LearningEventStreamOut(BaseModel):
    exam_id: str
    paper_id: str
    events: list[LearningEventOut]


class ConceptStateOut(BaseModel):
    """M3-03 学生-概念状态：可解释 BKT-like 重算输出（pack F）。"""

    concept_id: str
    mastery: float
    confidence: float
    forgetting_risk: float
    evidence_count: int
    correct_count: int
    wrong_count: int
    first_event_at: str
    last_event_at: str
    updated_at: str


class StudentStatesOut(BaseModel):
    concept_count: int
    states: list[ConceptStateOut]
    weak_concepts: list[str]


class MisconceptionOut(BaseModel):
    """M3-04 误解候选：单次错误仅 candidate，多独立题证据才 confirmed（pack F 要求 2/3）。"""

    concept_id: str
    pattern: str
    status: str
    confidence: float
    independent_count: int
    occurrence_count: int
    question_ids: list[str]
    first_seen_at: str
    last_seen_at: str
    updated_at: str


class MisconceptionsOut(BaseModel):
    candidate_count: int
    candidates: list[MisconceptionOut]


class ReviewItemOut(BaseModel):
    """M3-05 复习任务：FSRS-lite 间隔演化投影（错题生成 next_review_at）。"""

    question_id: str
    concept_ids: list[str]
    difficulty: int
    status: str
    interval_days: float
    last_correctness: bool
    last_seen_at: str
    next_review_at: str
    overdue_ratio: float


class ReviewQueueOut(BaseModel):
    generated_at: str
    item_count: int
    items: list[ReviewItemOut]


class PlanTaskOut(BaseModel):
    """M3-06 今日任务：kind + 选题 + reason（为什么被选中，验收要求）。"""

    kind: str
    question_id: str
    concept_ids: list[str]
    title: str
    reason: str
    priority: float


class DailyPlanOut(BaseModel):
    generated_at: str
    plan_date: str
    task_count: int
    review_count: int
    mistake_retry_count: int
    new_learning_count: int
    tasks: list[PlanTaskOut]


class SelectionItemOut(BaseModel):
    """M3-07 选题：历史错题/弱概念/难度三因素，每项带 reason（为什么被选中）。"""

    kind: str
    question_id: str
    concept_ids: list[str]
    reason: str
    priority: float


class SelectionOut(BaseModel):
    generated_at: str
    item_count: int
    retry_count: int
    weak_concept_count: int
    advanced_count: int
    items: list[SelectionItemOut]


class SubmissionOut(BaseModel):
    exam_id: str
    paper_id: str
    paper_title: str
    mode: str
    status: str
    score: int
    correct_count: int
    total_count: int
    duration_seconds: int
    rule_version: str
    items: list[GradedItemOut]
    questions: list[ReviewQuestionOut]


class MistakeOptionOut(BaseModel):
    key: str
    text: str


class MistakeRecordOut(BaseModel):
    """错题本条目：最近一次答错的题面 + 整段答题历史压出来的状态。"""

    paper_id: str
    question_id: str
    question_type: str
    paper_title: str
    stem: str
    options: list[MistakeOptionOut]
    wrong_answers: list[str]
    last_wrong_answer: str
    expected: str
    explanation: str
    diagnosis: str
    knowledge: list[str]
    exam_id: str
    status: str  # open（待订正）| reviewing（复习中）| mastered（已掌握）
    wrong_count: int
    attempt_count: int
    correct_streak: int
    first_wrong_at: str
    last_wrong_at: str
    last_seen_at: str
    interval_days: float
    next_review_at: str
    overdue_ratio: float


class MistakeCountsOut(BaseModel):
    open: int
    reviewing: int
    mastered: int
    total: int


class ConceptMistakesOut(BaseModel):
    concept_id: str
    open: int
    reviewing: int
    mastered: int
    total: int


class MistakeBookOut(BaseModel):
    generated_at: str
    status: str  # 本次筛选的状态口径
    knowledge: str | None  # 本次筛选的知识点
    counts: MistakeCountsOut  # 全量计数（不受筛选影响）
    concepts: list[ConceptMistakesOut]  # 全量知识点计数（不受筛选影响）
    item_count: int  # 筛选后的条数
    items: list[MistakeRecordOut]
