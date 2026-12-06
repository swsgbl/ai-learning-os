"""错题本：全部考试里答错过的题的确定性投影（同输入恒同输出，不落库——ADR 29）。

- 调度单元 = (paper_id, question_id)：同一张卷多次作答合并成一条；不同卷的题互不合并
  （同一道题重考、覆盖作答都算这条题的历史）。
- 从未答错的题不进错题本；复核事件（correctness=None）不计数、不驱动状态。
- 状态从答题历史推导，不手工维护：
  open      最后一次作答是错的——待订正；
  reviewing 错过、之后答对过，复习间隔还没拉到 MASTERED_INTERVAL_DAYS；
  mastered  复习间隔已到 MASTERED_INTERVAL_DAYS（FSRS-lite 里约等于连续 5 次按计划答对）。
- 复习间隔 / 下次复习时间 / 紧急程度复用 review_scheduler 的单题重放，与复习队列同一口径。
- 导出（CSV / Anki）是同一份记录的两种文本渲染：CSV 防 Excel 公式注入；Anki 字段是转义过的
  HTML（官方文本导入：#html:true，换行用 <br>），字段以 <div> 开头——以 # 开头的行会被当成注释。
"""

from __future__ import annotations

import csv
import html
import io
import json
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime

from app.domain.learning_events import LearningEvent, LearningEventStream
from app.domain.models import Paper, Question
from app.domain.review_scheduler import STATUS_RETRY, replay_question

STATUS_OPEN = "open"
STATUS_REVIEWING = "reviewing"
STATUS_MASTERED = "mastered"
ACTIVE_STATUSES = (STATUS_OPEN, STATUS_REVIEWING)
ALL_STATUSES = (*ACTIVE_STATUSES, STATUS_MASTERED)
#: 筛选口径：active = 待订正 + 复习中（还没掌握的）
STATUS_FILTERS = ("active", "all", *ALL_STATUSES)
STATUS_LABELS = {
    STATUS_OPEN: "待订正",
    STATUS_REVIEWING: "复习中",
    STATUS_MASTERED: "已掌握",
}
#: 复习间隔拉到这个天数就算掌握：FSRS-lite 从 1 天起每答对一次翻倍，约等于连续 5 次按计划答对
MASTERED_INTERVAL_DAYS = 21.0
DEFAULT_LIMIT = 500
_UNCLASSIFIED = "未分类"  # 与考试报告的概念分区同一口径
_OPTION_KEYS = "ABCDEFGH"
#: Anki 导入里每张卡片都带的标签（知识点另算）
TAG_NOTE = "错题本"
ANKI_HEADERS = (
    "#separator:Tab",
    "#html:true",
    "#notetype:Basic",
    "#deck:AI Learning OS::错题本",
    "#columns:正面\t背面\t标签",
)
CSV_COLUMNS = (
    "状态",
    "知识点",
    "题型",
    "题干",
    "选项",
    "我的答案",
    "正确答案",
    "解析",
    "错因",
    "来源试卷",
    "累计答错",
    "累计作答",
    "最近答错时间",
    "下次复习时间",
)
_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


@dataclass(frozen=True, slots=True)
class MistakeOption:
    key: str
    text: str


@dataclass(frozen=True, slots=True)
class MistakeRecord:
    """一条错题：最近一次答错的题面 + 整段答题历史压出来的状态。"""

    paper_id: str
    question_id: str
    question_type: str
    paper_title: str
    stem: str
    options: tuple[MistakeOption, ...]
    wrong_answers: tuple[str, ...]  # 历史上答错过的答案（去重，按首次出现）
    last_wrong_answer: str
    expected: str
    explanation: str
    diagnosis: str
    knowledge: tuple[str, ...]
    exam_id: str  # 最近一次答错所在的考试（回看报告用）
    status: str  # open | reviewing | mastered
    wrong_count: int
    attempt_count: int
    correct_streak: int  # 自最近一次答错以来连续答对次数
    first_wrong_at: datetime
    last_wrong_at: datetime
    last_seen_at: datetime
    interval_days: float
    next_review_at: datetime
    overdue_ratio: float


@dataclass(frozen=True, slots=True)
class MistakeCounts:
    open: int
    reviewing: int
    mastered: int

    @property
    def total(self) -> int:
        return self.open + self.reviewing + self.mastered


@dataclass(frozen=True, slots=True)
class ConceptMistakes:
    """知识点维度的错题计数（筛选用）。"""

    concept_id: str
    open: int
    reviewing: int
    mastered: int

    @property
    def total(self) -> int:
        return self.open + self.reviewing + self.mastered


@dataclass(frozen=True, slots=True)
class MistakeBook:
    generated_at: datetime
    counts: MistakeCounts
    concepts: tuple[ConceptMistakes, ...]
    items: tuple[MistakeRecord, ...]


def _utc(value: datetime) -> datetime:
    return value if value.tzinfo is not None else value.replace(tzinfo=UTC)


def display_answer(question_type: str, raw: str) -> str:
    """答案的展示形式：JSON 形态（{"option_index": 1} / {"value": true}）折算成字母，其余原样。"""
    try:
        data = json.loads(raw)
    except ValueError:
        return raw
    if not isinstance(data, dict):
        return raw
    index, indices, value = (
        data.get("option_index"),
        data.get("option_indices"),
        data.get("value"),
    )
    if (
        isinstance(index, int)
        and not isinstance(index, bool)
        and 0 <= index < len(_OPTION_KEYS)
    ):
        return _OPTION_KEYS[index]
    if isinstance(indices, list) and all(
        isinstance(i, int) and 0 <= i < len(_OPTION_KEYS) for i in indices
    ):
        return "".join(_OPTION_KEYS[i] for i in indices) or raw
    if isinstance(value, bool):
        return "T" if value else "F"
    return raw


def _status_of(schedule_status: str, interval_days: float) -> str:
    if schedule_status == STATUS_RETRY:
        return STATUS_OPEN
    return (
        STATUS_MASTERED if interval_days >= MASTERED_INTERVAL_DAYS else STATUS_REVIEWING
    )


def _record(
    paper: Paper,
    question: Question,
    history: list[tuple[str, LearningEvent]],
    now_utc: datetime,
) -> MistakeRecord:
    ordered = sorted(history, key=lambda entry: entry[1].occurred_at)
    decided = [
        (exam_id, event) for exam_id, event in ordered if event.correctness is not None
    ]
    wrong = [(exam_id, event) for exam_id, event in decided if not event.correctness]
    schedule = replay_question([event for _exam_id, event in history], now=now_utc)
    assert (
        schedule is not None
    )  # 有答错事件就一定有调度结果（review_scheduler._replay 的不变量）
    streak = 0
    for _exam_id, event in reversed(decided):
        if not event.correctness:
            break
        streak += 1
    return MistakeRecord(
        paper_id=paper.id,
        question_id=question.id,
        question_type=question.type,
        paper_title=paper.title,
        stem=question.stem,
        options=tuple(
            MistakeOption(key=option.key, text=option.text)
            for option in question.options
        ),
        wrong_answers=tuple(dict.fromkeys(event.answer for _exam_id, event in wrong)),
        last_wrong_answer=wrong[-1][1].answer,
        expected=display_answer(question.type, question.answer),
        explanation=question.explanation,
        diagnosis=question.angles.mistake,
        knowledge=tuple(dict.fromkeys(question.knowledge)) or (_UNCLASSIFIED,),
        exam_id=wrong[-1][0],
        status=_status_of(schedule.status, schedule.interval_days),
        wrong_count=len(wrong),
        attempt_count=len(decided),
        correct_streak=streak,
        first_wrong_at=_utc(wrong[0][1].occurred_at),
        last_wrong_at=_utc(wrong[-1][1].occurred_at),
        last_seen_at=schedule.last_seen_at,
        interval_days=schedule.interval_days,
        next_review_at=schedule.next_review_at,
        overdue_ratio=schedule.overdue_ratio,
    )


def _concept_counts(items: list[MistakeRecord]) -> tuple[ConceptMistakes, ...]:
    counts: dict[str, list[int]] = {}
    for item in items:
        for concept in item.knowledge:
            slot = counts.setdefault(concept, [0, 0, 0])
            slot[ALL_STATUSES.index(item.status)] += 1
    ranked = sorted(
        counts.items(),
        key=lambda entry: (-entry[1][0], -entry[1][1], -sum(entry[1]), entry[0]),
    )
    return tuple(
        ConceptMistakes(
            concept_id=concept, open=slot[0], reviewing=slot[1], mastered=slot[2]
        )
        for concept, slot in ranked
    )


def derive_mistake_book(
    streams: Iterable[LearningEventStream],
    papers: Mapping[str, Paper],
    *,
    now: datetime,
) -> MistakeBook:
    """从全部学习事件流推导错题本（纯函数：同 (事件集, now) 恒等输出）。

    试卷里已找不到的题（卷子被改掉）不进错题本——不虚构题面。
    排序：待订正在前，其后按紧急程度（overdue_ratio 降序）、最近作答时间降序。
    """
    histories: dict[tuple[str, str], list[tuple[str, LearningEvent]]] = {}
    for stream in streams:
        for event in stream.events:
            histories.setdefault((stream.paper_id, event.question_id), []).append(
                (stream.exam_id, event)
            )
    now_utc = _utc(now)
    items: list[MistakeRecord] = []
    for (paper_id, question_id), history in histories.items():
        if not any(event.correctness is False for _exam_id, event in history):
            continue
        paper = papers.get(paper_id)
        question = (
            next((entry for entry in paper.questions if entry.id == question_id), None)
            if paper
            else None
        )
        if question is None:
            continue
        items.append(_record(paper, question, history, now_utc))
    items.sort(
        key=lambda item: (
            ALL_STATUSES.index(item.status),
            -item.overdue_ratio,
            -item.last_seen_at.timestamp(),
        )
    )
    return MistakeBook(
        generated_at=now_utc,
        counts=MistakeCounts(
            **{
                status: sum(1 for item in items if item.status == status)
                for status in ALL_STATUSES
            }
        ),
        concepts=_concept_counts(items),
        items=tuple(items),
    )


def filter_records(
    book: MistakeBook,
    *,
    status: str = "active",
    knowledge: str | None = None,
    limit: int = DEFAULT_LIMIT,
) -> tuple[MistakeRecord, ...]:
    """按状态 / 知识点筛选。status：active（待订正 + 复习中）| all | open | reviewing | mastered。"""
    if status != "all" and status != "active" and status not in ALL_STATUSES:
        raise ValueError(
            f"status 须为 active / all / {' / '.join(ALL_STATUSES)}，收到 {status!r}"
        )
    allowed = {"active": ACTIVE_STATUSES, "all": ALL_STATUSES}.get(status, (status,))
    selected = [
        item
        for item in book.items
        if item.status in allowed and (knowledge is None or knowledge in item.knowledge)
    ]
    return tuple(selected[:limit])


def _spreadsheet_safe(value: str) -> str:
    """防公式注入：以 = + - @ 或制表/回车开头的单元格前加单引号（OWASP 建议）。"""
    return f"'{value}" if value.lstrip()[:1] in _FORMULA_PREFIXES else value


def to_csv(records: Iterable[MistakeRecord]) -> str:
    """UTF-8 带 BOM（Excel 直接打开不乱码）的 CSV；时间为 ISO 8601。"""
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\r\n")
    writer.writerow(CSV_COLUMNS)
    for record in records:
        options = "\n".join(f"{option.key}. {option.text}" for option in record.options)
        writer.writerow(
            [
                _spreadsheet_safe(cell)
                for cell in (
                    STATUS_LABELS[record.status],
                    "、".join(record.knowledge),
                    record.question_type,
                    record.stem,
                    options,
                    "、".join(record.wrong_answers),
                    record.expected,
                    record.explanation,
                    record.diagnosis,
                    record.paper_title,
                    str(record.wrong_count),
                    str(record.attempt_count),
                    record.last_wrong_at.isoformat(),
                    record.next_review_at.isoformat(),
                )
            ]
        )
    return "\ufeff" + buffer.getvalue()


def _html_field(text: str) -> str:
    """Anki HTML 字段内容：转义、换行转 <br>、去掉制表与回车（字段内不能有真正的换行/制表）。"""
    lines = text.replace("\r", "").split("\n")
    return "<br>".join(
        html.escape(line, quote=False).replace("\t", " ") for line in lines
    )


def _anki_tags(record: MistakeRecord) -> str:
    """标签不能含空格：知识点里的空白折成下划线。"""
    tags = [TAG_NOTE] + [
        re.sub(r"\s+", "_", concept.strip()) for concept in record.knowledge
    ]
    return " ".join(dict.fromkeys(tag for tag in tags if tag))


def to_anki(records: Iterable[MistakeRecord]) -> str:
    """Anki 文本导入文件（2.1.54+ 识别文件头）：正面 = 题干 + 选项，背面 = 答案 + 解析 + 错因 + 知识点。"""
    lines = list(ANKI_HEADERS)
    for record in records:
        front = f'<div class="stem">{_html_field(record.stem)}</div>'
        if record.options:
            options = "<br>".join(
                f"{option.key}. {_html_field(option.text)}" for option in record.options
            )
            front += f'<div class="options">{options}</div>'
        back = f'<div class="answer"><b>答案：</b>{_html_field(record.expected)}</div>'
        back += f'<div class="explanation">{_html_field(record.explanation)}</div>'
        if record.diagnosis:
            back += f'<div class="diagnosis"><b>错因：</b>{_html_field(record.diagnosis)}</div>'
        if record.knowledge:
            back += f'<div class="knowledge"><b>知识点：</b>{_html_field("、".join(record.knowledge))}</div>'
        lines.append("\t".join((front, back, _anki_tags(record))))
    return "\n".join(lines) + "\n"
