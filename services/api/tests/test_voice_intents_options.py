"""口述作答必须落在这道题的选项上：POST /sessions/{id}/intents（App 语音陪练走的那条）。

2026-12-07 真机测试时在一次性实例上实测到的问题（当时 /intents 自己拼答案，不走 /answers 的规范化）：
- 四选项的题说「选 E」→ fsm_applied=true，答案记成 E；
- 判断题（选项键 T / F）说「我选第一个」→ 记成 A（序号按 A 起算，不看题目的选项键）；
- 判断题说「对」「错误」→ unknown，不应用。
现在 /intents 与 /answers 用同一处规范化；落不到这道题的选项上就澄清，并说清原因。
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.main import create_app

SQLITE_URL = "sqlite+aiosqlite:///:memory:"
#: seed 卷 algorithms-basics：第 1 题单选（A–D）、第 2 题判断（T / F）、第 3 题简答（没有选项）
PAPER = "algorithms-basics"
QUESTION_IDS = ("algorithms-1", "algorithms-2", "algorithms-3")


def _exam(client: TestClient) -> str:
    response = client.post(f"/api/v1/papers/{PAPER}/exams", json={"mode": "exam"})
    assert response.status_code == 201
    return response.json()["exam_id"]


def _session_at(client: TestClient, exam_id: str, position: int) -> str:
    """新建语音会话并推进到第 position 题（1-based）的「等待作答」。"""
    session_id = client.post("/api/v1/voice/sessions", json={"exam_id": exam_id}).json()["session_id"]
    for current in range(1, position + 1):
        if current > 1:
            assert client.post(f"/api/v1/voice/sessions/{session_id}/commands", json={"type": "skip"}).status_code == 200
        for command in ("start_reading", "question_read", "options_read"):
            assert client.post(
                f"/api/v1/voice/sessions/{session_id}/commands", json={"type": command}
            ).status_code == 200
    return session_id


def _intent(client: TestClient, session_id: str, transcript: str) -> dict:
    response = client.post(f"/api/v1/voice/sessions/{session_id}/intents", json={"transcript": transcript})
    assert response.status_code == 200, response.text
    return response.json()


def _answers(client: TestClient, exam_id: str) -> dict:
    return client.get(f"/api/v1/exams/{exam_id}").json()["answers"]


def test_letter_outside_the_question_options_clarifies_and_records_nothing() -> None:
    """四选项的题说「选 E」：澄清、说清可选哪些，不把 E 记成答案。"""
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 1)
        body = _intent(client, session_id, "选 E")
        assert body["ambiguous"] is True
        assert body["session"]["status"] == "CLARIFYING"
        assert "选项 E 不存在" in body["clarified_question"]
        assert "A/B/C/D" in body["clarified_question"]
        assert _answers(client, exam_id) == {}


def test_ordinal_past_the_last_option_clarifies() -> None:
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 1)
        body = _intent(client, session_id, "我选第五个")
        assert body["ambiguous"] is True
        assert "超出" in body["clarified_question"]
        assert _answers(client, exam_id) == {}


def test_a_valid_choice_still_commits_after_a_clarification() -> None:
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 1)
        assert _intent(client, session_id, "选 E")["session"]["status"] == "CLARIFYING"
        body = _intent(client, session_id, "选 b")
        assert body["ambiguous"] is False
        assert body["session"]["status"] == "ANSWER_COMMITTED"
        assert _answers(client, exam_id) == {QUESTION_IDS[0]: "B"}


@pytest.mark.parametrize(("transcript", "expected"), [("我选第一个", "T"), ("我选第二个", "F"), ("我改成第二个", "F")])
def test_ordinal_on_a_true_false_question_maps_to_the_option_key(transcript: str, expected: str) -> None:
    """判断题的选项键是 T / F：序号取该位置上的键，不是按 A 起算的字母。"""
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 2)
        body = _intent(client, session_id, transcript)
        assert body["ambiguous"] is False
        assert body["session"]["status"] == "ANSWER_COMMITTED"
        assert _answers(client, exam_id) == {QUESTION_IDS[1]: expected}


@pytest.mark.parametrize(
    ("transcript", "expected"),
    [("对", "T"), ("正确", "T"), ("不对", "F"), ("不正确", "F"), ("错误", "F")],
)
def test_judgement_words_answer_a_true_false_question(transcript: str, expected: str) -> None:
    """判断题直接说对错——解析器抽不出槽位，以前归「没听懂」；与 /answers 一致地当作作答。"""
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 2)
        body = _intent(client, session_id, transcript)
        assert body["fsm_applied"] is True
        assert body["session"]["status"] == "ANSWER_COMMITTED"
        assert _answers(client, exam_id) == {QUESTION_IDS[1]: expected}


def test_letter_that_is_not_a_true_false_option_clarifies() -> None:
    """判断题说「选 A」：A 不是这道题的选项，澄清而不是记下来。"""
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 2)
        body = _intent(client, session_id, "选 A")
        assert body["ambiguous"] is True
        assert "对" in body["clarified_question"]
        assert _answers(client, exam_id) == {}


def test_judgement_words_on_a_choice_question_are_not_an_answer() -> None:
    """单选题说「对」：不是作答，照旧「没听懂」，状态不动。"""
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 1)
        body = _intent(client, session_id, "对")
        assert body["intent"] == "unknown"
        assert body["fsm_applied"] is False
        assert client.get(f"/api/v1/voice/sessions/{session_id}").json()["status"] == "WAITING_ANSWER"
        assert _answers(client, exam_id) == {}


@pytest.mark.parametrize("transcript", ["选 B", "答案是导数"])
def test_spoken_option_on_a_written_answer_question_is_not_recorded(transcript: str) -> None:
    """简答题没有选项：口述的「选项」不记成答案（语音陪练不代收书面作答）。"""
    with TestClient(create_app(SQLITE_URL)) as client:
        exam_id = _exam(client)
        session_id = _session_at(client, exam_id, 3)
        body = _intent(client, session_id, transcript)
        assert body["ambiguous"] is True
        assert body["clarified_question"]
        assert _answers(client, exam_id) == {}
