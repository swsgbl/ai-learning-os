"""LLM 课程首次生成（llm_course_generator）：模型的小走样不该变成接口 500。

对生产的真实模型实测（2026-12-09）：8 次生成都按约定输出，4-8 章用 313-749 token。
这里锁的是桩测覆盖不到的几条边界：输出预算、最外层不是对象、章号不是整数、JSON 前后带说明。
"""
from __future__ import annotations

import json
from typing import ClassVar

import pytest

from app.domain import llm_course_generator as generator
from app.domain.llm_course_generator import LlmCourseConfig, LlmCourseUnavailable

_CONFIG = LlmCourseConfig("https://llm.test/v1", "sk-test-00000000", "test-model")
_TITLES = ["什么是方程", "等式的性质", "解一元一次方程", "列方程解应用题"]


class _FakeGateway:
    """替身：记下输出预算，按脚本回话。"""

    replies: ClassVar[list[str]] = []
    budgets: ClassVar[list[int]] = []

    def __init__(self, **kwargs) -> None:
        pass

    def chat(self, messages, temperature: float, max_tokens: int = 1024) -> str:
        _FakeGateway.budgets.append(max_tokens)
        return _FakeGateway.replies.pop(0)


@pytest.fixture()
def gateway(monkeypatch):
    _FakeGateway.replies = []
    _FakeGateway.budgets = []
    monkeypatch.setattr(generator, "LlmGateway", _FakeGateway)
    return _FakeGateway


def _reply(**changes) -> str:
    payload = {
        "concepts": ["方程", "等式", "移项", "应用"],
        "outline": [
            {"chapter_no": number, "title": title, "difficulty": number}
            for number, title in enumerate(_TITLES, start=1)
        ],
        "assessments": [{"chapter_no": number, "stem": f"第{number}章的练习"} for number in (1, 2, 3, 4)],
    }
    payload.update(changes)
    return json.dumps(payload, ensure_ascii=False)


def test_the_model_is_given_more_room_than_the_gateway_default(gateway):
    gateway.replies = [_reply()]

    plan = generator.generate_course_plan_with_llm("学会解方程", _CONFIG)

    assert gateway.budgets == [generator.GENERATION_OUTPUT_TOKENS]
    assert generator.GENERATION_OUTPUT_TOKENS > 1024
    assert [chapter["title"] for chapter in plan["outline"]] == _TITLES


@pytest.mark.parametrize("reply", ["[]", "null", '"一段话"', "42"])
def test_output_that_is_not_an_object_is_a_retryable_failure(gateway, reply):
    """最外层写成数组 / null（改稿那边见过）：以前是 AttributeError，接口回 500；应当是「可重试」。"""
    gateway.replies = [reply]

    with pytest.raises(LlmCourseUnavailable) as cause:
        generator.generate_course_plan_with_llm("学会解方程", _CONFIG)

    assert "可重试" in str(cause.value)


def test_chapter_numbers_that_are_not_integers_do_not_crash(gateway):
    """章号写成数字串、「第2章」、汉字（取不出数字就用位置）、漏写——练习题仍要对得上章。"""
    gateway.replies = [
        _reply(
            outline=[
                {"chapter_no": "1", "title": _TITLES[0], "difficulty": 1},
                {"chapter_no": "第2章", "title": _TITLES[1], "difficulty": 2},
                {"chapter_no": "三", "title": _TITLES[2], "difficulty": 3},
                {"title": _TITLES[3], "difficulty": 4},
            ],
            assessments=[
                {"chapter_no": "第4章", "stem": "买笔的问题"},
                {"chapter_no": 1, "stem": "判断是不是方程"},
            ],
        )
    ]

    plan = generator.generate_course_plan_with_llm("学会解方程", _CONFIG)

    assert [chapter["chapter_no"] for chapter in plan["outline"]] == [1, 2, 3, 4]
    stems = {item["chapter_no"]: item["stem"] for item in plan["assessments"]}
    assert stems[1] == "判断是不是方程"
    assert stems[4] == "买笔的问题"
    assert stems[2].startswith("请用自己的话解释什么是等式的性质")


def test_a_line_of_explanation_around_the_json_is_ignored(gateway):
    gateway.replies = ["好的，下面是课程：\n" + _reply() + "\n希望对你有帮助。"]

    plan = generator.generate_course_plan_with_llm("学会解方程", _CONFIG)

    assert plan["generation_note"].startswith("LLM 动态生成 4 章")
    assert [chapter["title"] for chapter in plan["outline"]] == _TITLES


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ('{"a": 1}', '{"a": 1}'),
        ("```json\n{\"a\": 1}\n```", '{"a": 1}'),
        ('说明 {"a": 1} 完', '{"a": 1}'),
        ("说明 [1, 2]", "[1, 2]"),
        ("[1, 2] 完", "[1, 2]"),
        ("不是 JSON", "不是 JSON"),
    ],
)
def test_json_text_finds_the_json_in_the_reply(raw, expected):
    assert generator.json_text(raw) == expected
