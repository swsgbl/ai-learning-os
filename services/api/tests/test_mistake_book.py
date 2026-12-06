"""错题本：确定性投影（状态 / 合并 / 计数 / 排序 / 筛选）与导出（CSV / Anki）。"""

from __future__ import annotations

import csv
import io
from datetime import UTC, datetime, timedelta

import pytest

from app.domain.learning_events import LearningEvent, LearningEventStream
from app.domain.mistake_book import (
    ANKI_HEADERS,
    CSV_COLUMNS,
    STATUS_FILTERS,
    STATUS_MASTERED,
    STATUS_OPEN,
    STATUS_REVIEWING,
    MistakeOption,
    MistakeRecord,
    derive_mistake_book,
    display_answer,
    filter_records,
    to_anki,
    to_csv,
)
from app.domain.models import Angles, Option, Paper, Question

T0 = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
HOUR = timedelta(hours=1)
DAY = timedelta(days=1)


def _question(question_id: str, answer: str, knowledge: tuple[str, ...]) -> Question:
    return Question(
        id=question_id,
        type="mcq",
        stem=f"题干 {question_id}",
        options=(Option("A", "选项甲"), Option("B", "选项乙")),
        answer=answer,
        explanation=f"解析 {question_id}",
        angles=Angles(
            concept="概念", method="方法", mistake=f"错因 {question_id}", variant="变式"
        ),
        knowledge=knowledge,
    )


PAPER = Paper(
    id="p1",
    title="函数与导数基础",
    subtitle="",
    source="test",
    university=None,
    year=None,
    subject="math",
    difficulty="core",
    duration_minutes=10,
    tags=(),
    origin_url=None,
    license="",
    questions=(
        _question("q1", "B", ("导数", "单调性")),
        _question("q2", "A", ()),
        _question("q3", "A", ("切线",)),
    ),
)
PAPERS = {"p1": PAPER}


def _event(
    question_id: str, answer: str, correct: bool | None, at: datetime
) -> LearningEvent:
    return LearningEvent(
        sequence=1,
        event_type="answer",
        question_id=question_id,
        concept_ids=("导数",),
        difficulty=3,
        answer=answer,
        correctness=correct,
        latency_ms=0,
        attempt_number=1,
        hint_used=False,
        occurred_at=at,
    )


def _stream(
    exam_id: str, *events: LearningEvent, paper_id: str = "p1"
) -> LearningEventStream:
    return LearningEventStream(exam_id=exam_id, paper_id=paper_id, events=events)


def _ids(records) -> list[str]:
    return [item.question_id for item in records]


def _record(**overrides) -> MistakeRecord:
    base = {
        "paper_id": "p1",
        "question_id": "q1",
        "question_type": "mcq",
        "paper_title": "函数卷",
        "stem": "题干",
        "options": (MistakeOption("A", "选项甲"), MistakeOption("B", "选项乙")),
        "wrong_answers": ("A",),
        "last_wrong_answer": "A",
        "expected": "B",
        "explanation": "解析",
        "diagnosis": "错因",
        "knowledge": ("导数", "单调性"),
        "exam_id": "e1",
        "status": STATUS_OPEN,
        "wrong_count": 1,
        "attempt_count": 1,
        "correct_streak": 0,
        "first_wrong_at": T0,
        "last_wrong_at": T0,
        "last_seen_at": T0,
        "interval_days": 1.0,
        "next_review_at": T0 + DAY,
        "overdue_ratio": 2.0,
    }
    return MistakeRecord(**{**base, **overrides})


def _by_id(book, question_id: str) -> MistakeRecord:
    return next(item for item in book.items if item.question_id == question_id)


def test_question_never_answered_wrong_is_absent() -> None:
    book = derive_mistake_book(
        [_stream("e1", _event("q1", "B", True, T0))], PAPERS, now=T0
    )
    assert book.items == () and book.concepts == ()
    assert (
        book.counts.open,
        book.counts.reviewing,
        book.counts.mastered,
        book.counts.total,
    ) == (0, 0, 0, 0)
    assert derive_mistake_book([], PAPERS, now=T0).items == ()


def test_single_wrong_answer_gives_open_record_with_the_question_on_it() -> None:
    book = derive_mistake_book(
        [_stream("e1", _event("q1", "A", False, T0))], PAPERS, now=T0 + 12 * HOUR
    )
    item = _by_id(book, "q1")
    assert (
        item.status == STATUS_OPEN
        and item.paper_id == "p1"
        and item.paper_title == "函数与导数基础"
    )
    assert item.stem == "题干 q1" and item.question_type == "mcq"
    assert item.options == (MistakeOption("A", "选项甲"), MistakeOption("B", "选项乙"))
    assert (
        item.wrong_answers == ("A",)
        and item.last_wrong_answer == "A"
        and item.expected == "B"
    )
    assert item.explanation == "解析 q1" and item.diagnosis == "错因 q1"
    assert item.knowledge == ("导数", "单调性") and item.exam_id == "e1"
    assert (item.wrong_count, item.attempt_count, item.correct_streak) == (1, 1, 0)
    assert item.first_wrong_at == item.last_wrong_at == item.last_seen_at == T0
    assert item.interval_days == 1.0 and item.next_review_at == T0 + DAY
    assert item.overdue_ratio == pytest.approx(0.5)  # 12 h / 1 d
    assert (book.counts.open, book.counts.total) == (1, 1)
    assert [(concept.concept_id, concept.open) for concept in book.concepts] == [
        ("单调性", 1),
        ("导数", 1),
    ]


def test_same_question_across_exams_merges_and_turns_reviewing_after_a_correct_answer() -> (
    None
):
    book = derive_mistake_book(
        [
            _stream("e1", _event("q1", "A", False, T0)),
            _stream("e2", _event("q1", "B", True, T0 + DAY)),
        ],
        PAPERS,
        now=T0 + 2 * DAY,
    )
    item = _by_id(book, "q1")
    assert (
        item.status == STATUS_REVIEWING and item.exam_id == "e1"
    )  # 回看的是答错的那场考试
    assert (item.wrong_count, item.attempt_count, item.correct_streak) == (1, 2, 1)
    assert item.last_wrong_answer == "A" and item.last_seen_at == T0 + DAY
    assert (
        item.interval_days == 2.0 and item.next_review_at == T0 + 3 * DAY
    )  # 按计划答对一次：间隔翻倍
    assert item.overdue_ratio == pytest.approx(0.5)
    assert (book.counts.open, book.counts.reviewing) == (0, 1)


def test_mastered_once_the_interval_reaches_the_threshold() -> None:
    correct_at = [
        T0 + 1 * DAY,
        T0 + 3 * DAY,
        T0 + 7 * DAY,
        T0 + 15 * DAY,
    ]  # 间隔 2 → 4 → 8 → 16 天
    reviewing = derive_mistake_book(
        [
            _stream(
                "e1",
                _event("q1", "A", False, T0),
                *[_event("q1", "B", True, at) for at in correct_at],
            )
        ],
        PAPERS,
        now=T0 + 16 * DAY,
    )
    item = _by_id(reviewing, "q1")
    assert (
        item.status == STATUS_REVIEWING
        and item.interval_days == 16.0
        and item.correct_streak == 4
    )
    mastered = derive_mistake_book(
        [
            _stream(
                "e1",
                _event("q1", "A", False, T0),
                *[_event("q1", "B", True, at) for at in [*correct_at, T0 + 31 * DAY]],
            )
        ],
        PAPERS,
        now=T0 + 32 * DAY,
    )
    item = _by_id(mastered, "q1")
    assert (
        item.status == STATUS_MASTERED
        and item.interval_days == 32.0
        and item.correct_streak == 5
    )
    assert (mastered.counts.reviewing, mastered.counts.mastered) == (0, 1)


def test_review_events_neither_count_nor_drive_status() -> None:
    only_reviewed = derive_mistake_book(
        [_stream("e1", _event("q1", "B", None, T0))], PAPERS, now=T0
    )
    assert only_reviewed.items == ()  # 只进人工复核，不算错题
    mixed = derive_mistake_book(
        [
            _stream(
                "e1", _event("q1", "A", None, T0), _event("q1", "A", False, T0 + DAY)
            )
        ],
        PAPERS,
        now=T0 + DAY,
    )
    item = _by_id(mixed, "q1")
    assert (item.status, item.attempt_count, item.wrong_count, item.last_seen_at) == (
        STATUS_OPEN,
        1,
        1,
        T0 + DAY,
    )


def test_repeated_wrong_answers_are_counted_and_listed_once_each() -> None:
    book = derive_mistake_book(
        [
            _stream(
                "e1",
                _event("q1", "A", False, T0),
                _event("q1", "C", False, T0 + HOUR),
                _event("q1", "A", False, T0 + 2 * HOUR),
            )
        ],
        PAPERS,
        now=T0 + 3 * HOUR,
    )
    item = _by_id(book, "q1")
    assert (
        item.wrong_answers == ("A", "C")
        and item.wrong_count == 3
        and item.attempt_count == 3
    )
    assert (
        item.last_wrong_answer == "A"
        and item.last_wrong_at == T0 + 2 * HOUR
        and item.first_wrong_at == T0
    )


def test_question_missing_from_the_paper_is_skipped_not_fabricated() -> None:
    book = derive_mistake_book(
        [_stream("e1", _event("gone", "A", False, T0))], PAPERS, now=T0
    )
    assert book.items == () and book.counts.total == 0
    missing_paper = derive_mistake_book(
        [_stream("e1", _event("q1", "A", False, T0), paper_id="deleted")],
        PAPERS,
        now=T0,
    )
    assert missing_paper.items == ()


def test_same_question_id_in_two_papers_stays_two_records() -> None:
    other = Paper(
        id="p2",
        title="另一张卷",
        subtitle="",
        source="test",
        university=None,
        year=None,
        subject="math",
        difficulty="core",
        duration_minutes=10,
        tags=(),
        origin_url=None,
        license="",
        questions=(_question("q1", "A", ("等差数列",)),),
    )
    book = derive_mistake_book(
        [
            _stream("e1", _event("q1", "A", False, T0)),
            _stream("e2", _event("q1", "B", False, T0), paper_id="p2"),
        ],
        {"p1": PAPER, "p2": other},
        now=T0,
    )
    assert [
        (item.paper_id, item.question_id, item.paper_title) for item in book.items
    ] == [
        ("p1", "q1", "函数与导数基础"),
        ("p2", "q1", "另一张卷"),
    ]
    assert [item.wrong_count for item in book.items] == [
        1,
        1,
    ] and book.counts.total == 2


def test_unclassified_questions_fall_back_to_the_shared_label() -> None:
    book = derive_mistake_book(
        [_stream("e1", _event("q2", "B", False, T0))], PAPERS, now=T0
    )
    assert _by_id(book, "q2").knowledge == ("未分类",)
    assert [(concept.concept_id, concept.total) for concept in book.concepts] == [
        ("未分类", 1)
    ]


def test_order_is_open_first_then_urgency_then_recency() -> None:
    book = derive_mistake_book(
        [
            _stream("e9", _event("q1", "A", False, T0)),  # 错过
            _stream(
                "e8", _event("q1", "B", True, T0 + DAY)
            ),  # → 复习中（间隔 2 天，过了 1 天：紧急度 0.5）
            _stream(
                "e7", _event("q2", "B", False, T0 + 12 * HOUR)
            ),  # 待订正（1.5 天 / 1 天）
            _stream(
                "e6", _event("q3", "B", False, T0)
            ),  # 待订正（2 天 / 1 天，最紧急）
        ],
        PAPERS,
        now=T0 + 2 * DAY,
    )
    assert [item.question_id for item in book.items] == ["q3", "q2", "q1"]
    assert [item.status for item in book.items] == [
        STATUS_OPEN,
        STATUS_OPEN,
        STATUS_REVIEWING,
    ]


def test_equally_urgent_items_list_the_most_recently_answered_first() -> None:
    # 两条都是「复习中」、紧急度都是 0.5：q2 间隔 4 天（2 天前答的），q1 间隔 2 天（1 天前答的）
    book = derive_mistake_book(
        [
            _stream(
                "e1",
                _event("q2", "B", False, T0),
                _event("q2", "A", True, T0 + DAY),
                _event("q2", "A", True, T0 + 3 * DAY),
            ),
            _stream(
                "e2",
                _event("q1", "A", False, T0 + 2 * DAY),
                _event("q1", "B", True, T0 + 4 * DAY),
            ),
        ],
        PAPERS,
        now=T0 + 5 * DAY,
    )
    assert [
        (item.question_id, item.status, item.interval_days, item.overdue_ratio)
        for item in book.items
    ] == [
        ("q1", STATUS_REVIEWING, 2.0, 0.5),
        ("q2", STATUS_REVIEWING, 4.0, 0.5),
    ]


def test_filter_records_by_status_and_knowledge() -> None:
    book = derive_mistake_book(
        [
            _stream("e1", _event("q1", "A", False, T0), _event("q3", "B", False, T0)),
            _stream("e2", _event("q1", "B", True, T0 + DAY)),
        ],
        PAPERS,
        now=T0 + 2 * DAY,
    )
    assert _ids(filter_records(book)) == ["q3", "q1"]  # 缺省 active = 待订正 + 复习中
    assert _ids(filter_records(book, status="open")) == ["q3"]
    assert _ids(filter_records(book, status="reviewing")) == ["q1"]
    assert filter_records(book, status="mastered") == ()
    assert _ids(filter_records(book, status="all")) == ["q3", "q1"]
    assert _ids(filter_records(book, knowledge="切线")) == ["q3"]
    assert filter_records(book, knowledge="没有这个知识点") == ()
    assert _ids(filter_records(book, limit=1)) == ["q3"]
    with pytest.raises(ValueError, match="status"):
        filter_records(book, status="done")
    assert set(STATUS_FILTERS) == {"active", "all", "open", "reviewing", "mastered"}


def test_projection_is_deterministic_for_the_same_input() -> None:
    streams = [_stream("e1", _event("q1", "A", False, T0))]
    assert derive_mistake_book(streams, PAPERS, now=T0 + DAY) == derive_mistake_book(
        streams, PAPERS, now=T0 + DAY
    )


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ('{"option_index": 1}', "B"),
        ('{"option_indices": [0, 2]}', "AC"),
        ('{"value": false}', "F"),
        ('{"value": true}', "T"),
        ("B", "B"),
        ("我的答案", "我的答案"),
        ('{"option_index": 99}', '{"option_index": 99}'),  # 越界：原样返回，不猜
        ("[1, 2]", "[1, 2]"),
        ("不是 JSON", "不是 JSON"),
    ],
)
def test_display_answer_folds_json_forms_into_letters(raw: str, expected: str) -> None:
    assert display_answer("mcq", raw) == expected


def test_csv_has_bom_header_and_blocks_formula_injection() -> None:
    text = to_csv([_record(stem="=SUM(A1:A2)")])
    assert text.startswith("\ufeff")
    rows = list(csv.reader(io.StringIO(text[1:])))
    assert rows[0] == list(CSV_COLUMNS) and len(rows) == 2
    row = dict(zip(CSV_COLUMNS, rows[1], strict=True))
    assert row["状态"] == "待订正" and row["题干"] == "'=SUM(A1:A2)"
    assert row["选项"] == "A. 选项甲\nB. 选项乙" and row["知识点"] == "导数、单调性"
    assert (row["我的答案"], row["正确答案"], row["解析"], row["错因"]) == (
        "A",
        "B",
        "解析",
        "错因",
    )
    assert (row["来源试卷"], row["累计答错"], row["累计作答"]) == ("函数卷", "1", "1")
    assert (
        row["最近答错时间"] == T0.isoformat()
        and row["下次复习时间"] == (T0 + DAY).isoformat()
    )


@pytest.mark.parametrize("cell", ["@cmd", "-1+1", "+1", "\t=1", "  =1"])
def test_csv_quotes_every_formula_leading_cell(cell: str) -> None:
    row = list(csv.reader(io.StringIO(to_csv([_record(explanation=cell)])[1:])))[1]
    assert row[CSV_COLUMNS.index("解析")] == f"'{cell}"


def test_anki_export_is_escaped_html_with_headers_and_tags() -> None:
    text = to_anki(
        [_record(stem="若 x<1\n则 f(x)=a & b", knowledge=("线性 代数", "导数"))]
    )
    lines = text.rstrip("\n").split("\n")
    assert lines[: len(ANKI_HEADERS)] == list(ANKI_HEADERS)
    front, back, tags = lines[len(ANKI_HEADERS)].split("\t")
    assert front.startswith('<div class="stem">')  # 不以 # 开头（Anki 把它当注释）
    assert "若 x&lt;1<br>则 f(x)=a &amp; b" in front
    assert '<div class="options">A. 选项甲<br>B. 选项乙</div>' in front
    assert "<b>答案：</b>B" in back and "解析" in back and "<b>错因：</b>错因" in back
    assert "<b>知识点：</b>线性 代数、导数" in back
    assert tags == "错题本 线性_代数 导数"  # 标签里不能有空格
    assert all(not line.startswith("#") for line in lines[len(ANKI_HEADERS) :])
    assert to_anki([]) == "\n".join(ANKI_HEADERS) + "\n"
    assert to_anki([_record(diagnosis="")]).count("错因：") == 0  # 没有错因就不编一段


def test_anki_fields_never_contain_raw_tabs_or_newlines() -> None:
    record = _record(
        stem="题\t干\n第二行",
        explanation="解\r\n析\t",
        options=(MistakeOption("A", "甲\t乙\n丙"),),
    )
    note = to_anki([record]).rstrip("\n").split("\n")[len(ANKI_HEADERS)]
    assert len(note.split("\t")) == 3
    assert (
        "题 干<br>第二行" in note and "解<br>析 " in note and "A. 甲 乙<br>丙" in note
    )
