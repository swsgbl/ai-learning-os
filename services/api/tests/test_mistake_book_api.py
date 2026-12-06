"""错题本 API：归属隔离、历史合并、筛选口径、导出文件（真实应用 + 临时 SQLite）。"""

from __future__ import annotations

import csv
import io
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.domain.mistake_book import CSV_COLUMNS
from app.main import create_app

SQLITE_URL = "sqlite+aiosqlite:///:memory:"
SECRET = "x" * 32
MISTAKES = "/api/v1/student/mistake-book"


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET", SECRET)
    get_settings.cache_clear()
    with TestClient(create_app(SQLITE_URL)) as c:
        yield c
    get_settings.cache_clear()


def _login(client, username):
    client.post(
        "/api/v1/auth/register",
        json={"username": username, "password": "pass-word-1234"},
    )
    token = client.post(
        "/api/v1/auth/login", json={"username": username, "password": "pass-word-1234"}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _take_exam(
    client, headers, answers: dict[str, str], paper_id: str = "functions-basics"
) -> str:
    """用 seed 卷开考、按给定答案作答、交卷；answers 的顺序即作答顺序。"""
    start = client.post(
        f"/api/v1/papers/{paper_id}/exams", json={"mode": "exam"}, headers=headers
    )
    assert start.status_code == 201, start.text
    exam_id = start.json()["exam_id"]
    for sequence, (question_id, answer) in enumerate(answers.items(), start=1):
        saved = client.put(
            f"/api/v1/exams/{exam_id}/answers",
            json={"sequence": sequence, "question_id": question_id, "answer": answer},
            headers=headers,
        )
        assert saved.status_code == 200, saved.text
    submitted = client.post(f"/api/v1/exams/{exam_id}/submit", json={}, headers=headers)
    assert submitted.status_code == 200, submitted.text
    return exam_id


def test_mistake_book_requires_auth_and_starts_empty(client):
    assert client.get(MISTAKES).status_code == 401
    assert client.get(f"{MISTAKES}/export").status_code == 401
    body = client.get(MISTAKES, headers=_login(client, "mb_alice")).json()
    assert body["items"] == [] and body["concepts"] == []
    assert body["counts"] == {"open": 0, "reviewing": 0, "mastered": 0, "total": 0}
    assert (
        body["status"] == "active"
        and body["knowledge"] is None
        and body["item_count"] == 0
    )


def test_wrong_answer_becomes_an_open_record_and_right_answers_never_appear(client):
    h = _login(client, "mb_bob")
    exam_id = _take_exam(
        client, h, {"functions-1": "A", "functions-2": "B", "functions-3": "T"}
    )
    body = client.get(MISTAKES, headers=h).json()
    assert body["counts"] == {"open": 1, "reviewing": 0, "mastered": 0, "total": 1}
    assert body["item_count"] == 1
    item = body["items"][0]
    assert (
        item["question_id"] == "functions-1" and item["paper_id"] == "functions-basics"
    )
    assert item["paper_title"] == "函数与导数基础" and item["status"] == "open"
    assert (
        item["stem"].startswith("函数 f(x)=x^3-3x") and item["question_type"] == "mcq"
    )
    assert [option["key"] for option in item["options"]] == ["A", "B", "C", "D"]
    assert (
        item["wrong_answers"] == ["A"]
        and item["last_wrong_answer"] == "A"
        and item["expected"] == "B"
    )
    assert item["explanation"].startswith("f'(x)=3x^2-3") and item["diagnosis"]
    assert item["knowledge"] == ["导数", "单调性"] and item["exam_id"] == exam_id
    assert (item["wrong_count"], item["attempt_count"], item["correct_streak"]) == (
        1,
        1,
        0,
    )
    assert (
        item["interval_days"] == 1.0 and item["overdue_ratio"] < 1
    )  # 刚答错：1 天后到期，还没到期
    assert datetime.fromisoformat(item["next_review_at"]) - datetime.fromisoformat(
        item["last_seen_at"]
    ) == timedelta(days=1)
    assert [
        (concept["concept_id"], concept["open"], concept["total"])
        for concept in body["concepts"]
    ] == [
        ("单调性", 1, 1),
        ("导数", 1, 1),
    ]


def test_retaking_the_paper_merges_history_and_filters_narrow_the_list(client):
    h = _login(client, "mb_carol")
    first = _take_exam(
        client, h, {"functions-1": "A", "functions-2": "A", "functions-3": "T"}
    )
    _take_exam(
        client, h, {"functions-1": "B", "functions-2": "A", "functions-3": "T"}
    )  # 重考：第 1 题改对

    body = client.get(MISTAKES, headers=h).json()
    assert [(item["question_id"], item["status"]) for item in body["items"]] == [
        ("functions-2", "open"),
        ("functions-1", "reviewing"),
    ]
    assert (
        body["counts"] == {"open": 1, "reviewing": 1, "mastered": 0, "total": 2}
        and body["item_count"] == 2
    )
    fixed = body["items"][1]
    assert fixed["exam_id"] == first  # 回看的是答错的那场考试
    assert (fixed["wrong_count"], fixed["attempt_count"], fixed["correct_streak"]) == (
        1,
        2,
        1,
    )
    assert fixed["wrong_answers"] == ["A"] and fixed["last_wrong_answer"] == "A"
    assert (
        fixed["interval_days"] == 1.0
    )  # 刚答错马上重考算提前复习：增长 2.0 × 折扣 0.5，间隔原地不动
    assert [
        (c["concept_id"], c["open"], c["reviewing"], c["total"])
        for c in body["concepts"]
    ] == [
        ("导数", 1, 1, 2),
        ("切线", 1, 0, 1),
        ("单调性", 0, 1, 1),
    ]

    only_open = client.get(MISTAKES, params={"status": "open"}, headers=h).json()
    assert [item["question_id"] for item in only_open["items"]] == ["functions-2"]
    assert (
        only_open["status"] == "open" and only_open["counts"]["reviewing"] == 1
    )  # 计数是全量，不随筛选变
    assert [
        i["question_id"]
        for i in client.get(MISTAKES, params={"status": "reviewing"}, headers=h).json()[
            "items"
        ]
    ] == ["functions-1"]
    assert (
        client.get(MISTAKES, params={"status": "mastered"}, headers=h).json()["items"]
        == []
    )
    assert [
        i["question_id"]
        for i in client.get(MISTAKES, params={"status": "all"}, headers=h).json()[
            "items"
        ]
    ] == [
        "functions-2",
        "functions-1",
    ]
    tangent = client.get(MISTAKES, params={"knowledge": "切线"}, headers=h).json()
    assert [item["question_id"] for item in tangent["items"]] == [
        "functions-2"
    ] and tangent["knowledge"] == "切线"
    assert tangent["item_count"] == 1 and tangent["counts"]["total"] == 2
    both = client.get(
        MISTAKES, params={"knowledge": "导数", "status": "open"}, headers=h
    ).json()
    assert [item["question_id"] for item in both["items"]] == ["functions-2"]
    assert (
        client.get(MISTAKES, params={"limit": 1}, headers=h).json()["item_count"] == 1
    )


def test_now_controls_urgency_and_bad_parameters_are_rejected(client):
    h = _login(client, "mb_dan")
    _take_exam(client, h, {"functions-1": "A"})
    soon = client.get(MISTAKES, headers=h).json()["items"][0]
    assert soon["overdue_ratio"] < 1  # 刚答错：还没到期
    body = client.get(
        MISTAKES, params={"now": "2999-01-01T00:00:00+00:00"}, headers=h
    ).json()
    assert body["items"][0]["overdue_ratio"] > 1000 and body["generated_at"].startswith(
        "2999-01-01T00:00:00"
    )
    assert client.get(MISTAKES, params={"now": "昨天"}, headers=h).status_code == 422
    assert client.get(MISTAKES, params={"status": "done"}, headers=h).status_code == 422
    assert client.get(MISTAKES, params={"limit": 0}, headers=h).status_code == 422
    assert client.get(MISTAKES, params={"limit": 1001}, headers=h).status_code == 422
    assert (
        client.get(f"{MISTAKES}/export", params={"now": "昨天"}, headers=h).status_code
        == 422
    )


def test_mistakes_are_private_to_their_owner(client):
    h = _login(client, "mb_erin")
    _take_exam(client, h, {"functions-1": "A", "functions-2": "A"})
    stranger = _login(client, "mb_frank")
    body = client.get(MISTAKES, headers=stranger).json()
    assert body["items"] == [] and body["counts"]["total"] == 0
    assert (
        client.get(f"{MISTAKES}/export", headers=stranger)
        .content.decode("utf-8-sig")
        .count("\r\n")
        == 1
    )  # 只有表头


def test_projection_is_deterministic_for_a_fixed_now(client):
    h = _login(client, "mb_grace")
    _take_exam(client, h, {"functions-1": "A", "functions-3": "F"})
    params = {"now": "2026-12-20T08:00:00+00:00"}
    assert (
        client.get(MISTAKES, params=params, headers=h).json()
        == client.get(MISTAKES, params=params, headers=h).json()
    )


def test_export_csv_downloads_the_same_records(client):
    h = _login(client, "mb_hana")
    _take_exam(client, h, {"functions-1": "A", "functions-2": "B", "functions-3": "F"})
    response = client.get(
        f"{MISTAKES}/export",
        params={"format": "csv", "now": "2027-01-01T00:00:00+00:00"},
        headers=h,
    )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert (
        response.headers["content-disposition"]
        == 'attachment; filename="mistake-book-20270101.csv"'
    )
    assert response.content.startswith(b"\xef\xbb\xbf")  # BOM：Excel 直接打开不乱码
    rows = list(csv.reader(io.StringIO(response.content.decode("utf-8-sig"))))
    assert rows[0] == list(CSV_COLUMNS) and len(rows) == 3
    first = dict(zip(CSV_COLUMNS, rows[1], strict=True))
    # 两题都待订正、间隔同为 1 天：先作答的那题更久没动，排在前
    assert first["状态"] == "待订正" and first["知识点"] == "导数、单调性"
    assert (
        first["我的答案"] == "A" and first["正确答案"] == "B" and first["题型"] == "mcq"
    )
    assert (
        first["来源试卷"] == "函数与导数基础"
        and first["累计答错"] == "1"
        and first["累计作答"] == "1"
    )
    assert first["选项"] == "A. (0,1)\nB. (1,+∞)\nC. (0,+∞)\nD. 不存在"
    second = dict(zip(CSV_COLUMNS, rows[2], strict=True))
    assert (
        second["知识点"] == "极值、费马引理"
        and second["我的答案"] == "F"
        and second["正确答案"] == "T"
    )
    assert second["选项"] == "T. 正确\nF. 错误"
    filtered = client.get(
        f"{MISTAKES}/export", params={"format": "csv", "knowledge": "切线"}, headers=h
    )
    assert list(csv.reader(io.StringIO(filtered.content.decode("utf-8-sig")))) == [
        list(CSV_COLUMNS)
    ]


def test_export_anki_downloads_an_importable_text_file(client):
    h = _login(client, "mb_ivan")
    _take_exam(client, h, {"functions-1": "A"})
    response = client.get(f"{MISTAKES}/export", params={"format": "anki"}, headers=h)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/plain")
    assert response.headers["content-disposition"].startswith(
        'attachment; filename="mistake-book-'
    ) and response.headers["content-disposition"].endswith('.txt"')
    lines = response.content.decode("utf-8").rstrip("\n").split("\n")
    assert (
        lines[:2] == ["#separator:Tab", "#html:true"]
        and lines[4] == "#columns:正面\t背面\t标签"
    )
    assert len(lines) == 6 and len(lines[5].split("\t")) == 3
    front, back, tags = lines[5].split("\t")
    assert (
        front.startswith('<div class="stem">函数 f(x)=x^3-3x')
        and "A. (0,1)<br>B. (1,+∞)" in front
    )
    assert (
        "<b>答案：</b>B" in back
        and "单调递增区间是 (1,+∞)" in back
        and "<b>错因：</b>" in back
    )
    assert tags == "错题本 导数 单调性"
    assert (
        client.get(
            f"{MISTAKES}/export", params={"format": "pdf"}, headers=h
        ).status_code
        == 422
    )
