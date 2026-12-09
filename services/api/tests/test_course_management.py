"""定制课程管理（纯函数 + LLM 改稿解析）：改名 / 手改 / 加深 / 续章 / 优化。"""
from __future__ import annotations

import json
from typing import ClassVar

import pytest

from app.domain import llm_course_editor as editor
from app.domain.course_management import (
    DEFAULT_RUBRIC,
    MAX_CHAPTERS,
    ChapterNotFound,
    CourseTooLong,
    RevisionMismatch,
    apply_revisions,
    chapter_digest,
    deepen,
    edit_chapter,
    extend,
    paper_profile,
    rename_course,
)
from app.domain.llm_course_generator import LlmCourseConfig, LlmCourseUnavailable

_CONFIG = LlmCourseConfig("http://llm.test/v1", "synthetic-key", "course-model")


def _plan(chapters: int = 3) -> dict:
    return {
        "goal": "学会 SQL",
        "matched_competencies": ["sql:select"],
        "ordered_concepts": [f"sql:c{n}" for n in range(1, chapters + 1)],
        "dag_version": 3,
        "outline": [
            {"chapter_no": n, "concept_id": f"sql:c{n}", "title": f"概念{n}", "difficulty": n}
            for n in range(1, chapters + 1)
        ],
        "lessons": [
            {"chapter_no": n, "objectives": f"理解概念{n}", "resources": []}
            for n in range(1, chapters + 1)
        ],
        "assessments": [
            {
                "chapter_no": n,
                "concept_id": f"sql:c{n}",
                "assessment_kind": "template",
                "stem": f"请解释概念{n}",
            }
            for n in range(1, chapters + 1)
        ],
        "remediation": [{"chapter_no": n, "concept_id": f"sql:c{n}", "review_chapters": []} for n in range(1, chapters + 1)],
        "generation_note": "生成 3 章",
    }


def _revisions(*numbers: int, **overrides) -> list[dict]:
    return [
        {
            "chapter_no": number,
            "title": f"新标题{number}",
            "objectives": f"新目标{number}",
            "assessment": f"新练习{number}",
            "rubric": [f"要点{number}-1", f"要点{number}-2"],
            "difficulty": 3,
            **overrides,
        }
        for number in numbers
    ]


# ---------- 纯函数 ----------


def test_rename_changes_the_goal_and_leaves_the_input_alone():
    plan = _plan()

    renamed = rename_course(plan, "  学会数据分析  ")

    assert renamed["goal"] == "学会数据分析"
    assert renamed["outline"] == plan["outline"]
    assert plan["goal"] == "学会 SQL"


def test_edit_chapter_changes_only_what_was_given():
    plan = _plan()

    edited = edit_chapter(plan, 2, title=" 条件查询 ", assessment_stem="写出一个 WHERE 例子")

    assert edited["outline"][1]["title"] == "条件查询"
    assert edited["assessments"][1]["stem"] == "写出一个 WHERE 例子"
    assert edited["lessons"][1]["objectives"] == "理解概念2"  # 没传的不动
    assert edited["outline"][0]["title"] == "概念1"
    assert plan["outline"][1]["title"] == "概念2"  # 入参不被改


def test_edit_chapter_fills_in_a_short_lessons_list():
    plan = _plan()
    plan["lessons"] = []  # 旧课程的 lessons 比大纲短

    edited = edit_chapter(plan, 2, objectives="会比较与对比")

    assert edited["lessons"][1] == {"chapter_no": 2, "objectives": "会比较与对比"}
    assert edited["outline"][1]["title"] == "概念2"


def test_edit_chapter_rejects_a_chapter_the_course_does_not_have():
    with pytest.raises(ChapterNotFound):
        edit_chapter(_plan(3), 9, title="不存在")


def test_apply_revisions_covers_every_chapter():
    plan = _plan(3)

    revised = apply_revisions(plan, _revisions(1, 2, 3))

    assert [chapter["title"] for chapter in revised["outline"]] == ["新标题1", "新标题2", "新标题3"]
    assert [lesson["objectives"] for lesson in revised["lessons"]] == ["新目标1", "新目标2", "新目标3"]
    assert [item["stem"] for item in revised["assessments"]] == ["新练习1", "新练习2", "新练习3"]
    assert revised["assessments"][0]["rubric_points"] == ["要点1-1", "要点1-2"]
    assert revised["outline"][0]["concept_id"] == "sql:c1"  # 概念归属不变


def test_apply_revisions_keeps_fields_the_model_left_blank():
    revised = apply_revisions(_plan(1), _revisions(1, title="新标题", objectives="", assessment="", rubric=[]))

    assert revised["outline"][0]["title"] == "新标题"
    assert revised["lessons"][0]["objectives"] == "理解概念1"
    assert revised["assessments"][0]["stem"] == "请解释概念1"
    assert "rubric_points" not in revised["assessments"][0]


def test_apply_revisions_is_all_or_nothing():
    plan = _plan(3)
    before = json.dumps(plan, ensure_ascii=False, sort_keys=True)

    with pytest.raises(RevisionMismatch) as missing:
        apply_revisions(plan, _revisions(1, 3))
    assert missing.value.missing == [2]
    with pytest.raises(RevisionMismatch) as unknown:
        apply_revisions(plan, _revisions(1, 2, 3, 4))
    assert unknown.value.unknown == [4]
    assert json.dumps(plan, ensure_ascii=False, sort_keys=True) == before


def test_deepen_steps_every_chapter_up_and_reports_the_ones_already_at_the_top():
    plan = _plan(3)
    plan["outline"][2]["difficulty"] = 5

    deepened, capped = deepen(plan, _revisions(1, 2, 3))

    assert [chapter["difficulty"] for chapter in deepened["outline"]] == [2, 3, 5]
    assert capped == 1
    assert deepened["assessments"][0]["stem"] == "新练习1"
    # 原课程不动
    assert [chapter["difficulty"] for chapter in plan["outline"]] == [1, 2, 5]


def test_extend_appends_chapters_that_continue_the_course():
    plan = _plan(2)

    extended = extend(plan, [
        {"title": "聚合", "difficulty": 4, "objectives": "会用 GROUP BY", "assessment": "统计每个班的平均分", "rubric": ["写出 GROUP BY"]},
        {"title": "子查询", "difficulty": 5, "objectives": "会写子查询", "assessment": "找出高于平均分的行", "rubric": []},
    ])

    assert [chapter["chapter_no"] for chapter in extended["outline"]] == [1, 2, 3, 4]
    assert extended["outline"][3] == {"chapter_no": 4, "concept_id": "llm:4", "title": "子查询", "difficulty": 5}
    assert len(extended["lessons"]) == len(extended["assessments"]) == len(extended["remediation"]) == 4
    assert extended["assessments"][2] == {
        "chapter_no": 3,
        "concept_id": "llm:3",
        "assessment_kind": "llm_explain",
        "stem": "统计每个班的平均分",
        "rubric_points": ["写出 GROUP BY"],
    }
    assert extended["remediation"][3]["review_chapters"] == [3]
    assert extended["ordered_concepts"] == ["sql:c1", "sql:c2", "llm:3", "llm:4"]
    assert extended["matched_competencies"] == ["sql:select", "聚合", "子查询"]
    assert len(plan["outline"]) == 2


def test_extend_avoids_an_existing_concept_id_and_refuses_too_long_a_course():
    plan = _plan(1)
    plan["outline"][0]["concept_id"] = "llm:2"  # 章号不连续的旧课程

    extended = extend(plan, [{"title": "下一章", "difficulty": 2, "objectives": "", "assessment": "练"}])

    assert extended["outline"][1]["concept_id"] == "llm:2x"
    assert extended["assessments"][1]["concept_id"] == "llm:2x"

    with pytest.raises(CourseTooLong):
        extend(_plan(MAX_CHAPTERS), [{"title": "多了", "difficulty": 2, "objectives": "", "assessment": "练"}])


def test_paper_profile_follows_the_course():
    basic = paper_profile(_plan(1))  # 难度 1
    assert basic == {
        "title": "定制课程 · 学会 SQL",
        "subtitle": "目标：学会 SQL",
        "difficulty": "basic",
        "duration_minutes": 5,
    }
    plan = _plan(4)
    plan["goal"] = "学" * 60
    advanced = paper_profile(plan)  # 平均难度 2.5 → core；4 章一道 5 分钟
    assert advanced["title"] == f"定制课程 · {'学' * 40}"
    assert advanced["subtitle"] == "目标：" + "学" * 60
    assert advanced["difficulty"] == "core"
    assert advanced["duration_minutes"] == 20
    assert paper_profile({})["duration_minutes"] == 1  # 没有练习题也至少 1 分钟


def test_chapter_digest_reads_like_the_course():
    digest = chapter_digest("学会 SQL", _plan(1))

    assert digest == (
        "课程目标：学会 SQL\n"
        "现有章节：\n"
        "第1章「概念1」（难度 1/5）\n"
        "  学习目标：理解概念1\n"
        "  练习：请解释概念1"
    )
    assert chapter_digest("", {"outline": []}).startswith("课程目标：（未给出）")


# ---------- LLM 改稿 ----------


class _FakeGateway:
    """替身：记下提示词与输出预算，按脚本回话。"""

    replies: ClassVar[list[str]] = []
    asked: ClassVar[list[tuple[str, str]]] = []
    budgets: ClassVar[list[int]] = []

    def __init__(self, **kwargs) -> None:
        pass

    def chat(self, messages, temperature: float, max_tokens: int = 1024) -> str:
        system, user = (message.content for message in messages)
        _FakeGateway.asked.append((system, user))
        _FakeGateway.budgets.append(max_tokens)
        reply = _FakeGateway.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


@pytest.fixture()
def gateway(monkeypatch):
    _FakeGateway.replies = []
    _FakeGateway.asked = []
    _FakeGateway.budgets = []
    monkeypatch.setattr("app.llm.gateway.LlmGateway", _FakeGateway)
    return _FakeGateway


def _payload(*chapters: dict) -> str:
    return "```json\n" + json.dumps({"chapters": list(chapters)}, ensure_ascii=False) + "\n```"


def test_without_a_configured_llm_nothing_is_revised(gateway):
    with pytest.raises(LlmCourseUnavailable) as cause:
        editor.deepen_with_llm("学会 SQL", _plan(), LlmCourseConfig(None, None, None))
    assert "未配置 LLM" in str(cause.value)
    assert gateway.asked == []


def test_deepen_asks_for_every_chapter_and_gets_the_revisions_back(gateway):
    gateway.replies = [_payload(
        {"chapter_no": 1, "title": "深一点的 1", "objectives": "能推导", "assessment": "证明……", "rubric": ["步骤", "结论"]},
        {"chapter_no": 2, "title": "深一点的 2", "objectives": "能比较", "assessment": "比较……", "rubric": ["共同点", "差异点", "例子", "边界", "多余的一条"]},
    )]

    revisions = editor.deepen_with_llm("学会 SQL", _plan(2), _CONFIG)

    system, user = gateway.asked[0]
    assert "逐章一一对应" in system
    assert "课程目标：学会 SQL" in user and "第2章「概念2」（难度 2/5）" in user
    assert revisions == [
        {"chapter_no": 1, "title": "深一点的 1", "objectives": "能推导", "assessment": "证明……", "rubric": ["步骤", "结论"], "difficulty": 3},
        {"chapter_no": 2, "title": "深一点的 2", "objectives": "能比较", "assessment": "比较……", "rubric": ["共同点", "差异点", "例子", "边界"], "difficulty": 3},
    ]


def test_a_revision_that_misses_a_chapter_is_rejected_as_a_whole(gateway):
    gateway.replies = [_payload({"chapter_no": 1, "title": "只改了第一章"})]
    with pytest.raises(LlmCourseUnavailable) as missing:
        editor.deepen_with_llm("学会 SQL", _plan(2), _CONFIG)
    assert "缺第 2 章" in str(missing.value)


def test_chapters_the_course_does_not_have_are_dropped_not_applied(gateway):
    """模型多写了一章：已有的章照改，多出来的丢掉（不往课程里塞没人要的章）。"""
    gateway.replies = [_payload(
        {"chapter_no": 1, "title": "一"},
        {"chapter_no": 2, "title": "二"},
        {"chapter_no": 3, "title": "多写的"},
    )]

    revisions = editor.optimize_with_llm("学会 SQL", _plan(2), "更贴近考试", _CONFIG)

    assert [revision["chapter_no"] for revision in revisions] == [1, 2]


def test_a_course_without_chapters_is_not_sent_to_the_model(gateway):
    with pytest.raises(LlmCourseUnavailable) as cause:
        editor.deepen_with_llm("学会 SQL", {"outline": []}, _CONFIG)
    assert "还没有章节" in str(cause.value)
    assert gateway.asked == []


def test_the_output_budget_grows_with_the_course(gateway):
    # 网关默认只给 1024 token：8 章的改稿会被截断成半截 JSON
    assert editor.output_budget(1) == 1024
    assert editor.output_budget(2) > 1024
    assert editor.output_budget(8) == 8 * 450 + 400
    assert editor.output_budget(40) == editor.MAX_OUTPUT_TOKENS
    chapters = [
        {"chapter_no": number, "title": f"第{number}章"}
        for number in range(1, 9)
    ]
    gateway.replies = [_payload(*chapters)]

    editor.deepen_with_llm("学会 SQL", _plan(8), _CONFIG)

    assert gateway.budgets == [editor.output_budget(8)]


def test_small_model_slips_are_tolerated(gateway):
    """围栏、顶层直接是数组、字段别名、要点列表、字符串章号——都不该让改稿作废。"""
    raw = "```json\n" + json.dumps([
        {"chapter_no": "1", "chapter_title": "查询入门", "learning_objectives": ["写出 SELECT", "说明执行顺序"],
         "assessment_stem": "查询全表", "rubric_points": [{"point": "语法正确"}, {"point": "能解释结果"}]},
        {"no": "2", "name": "过滤", "goal": "写出 WHERE", "practice": "筛选行", "scoring_points": "条件写在 WHERE 之后"},
    ], ensure_ascii=False) + "\n```"
    gateway.replies = [raw]

    revisions = editor.optimize_with_llm("学会 SQL", _plan(2), "更贴近考试", _CONFIG)

    assert revisions == [
        {"chapter_no": 1, "title": "查询入门", "objectives": "写出 SELECT；说明执行顺序", "assessment": "查询全表",
         "rubric": ["语法正确", "能解释结果"], "difficulty": 3},
        {"chapter_no": 2, "title": "过滤", "objectives": "写出 WHERE", "assessment": "筛选行",
         "rubric": ["条件写在 WHERE 之后"], "difficulty": 3},
    ]


def test_a_line_of_explanation_around_the_json_is_ignored(gateway):
    gateway.replies = [
        "改好了：\n"
        + json.dumps(
            {"chapters": [{"chapter_no": 1, "title": "查询入门", "objectives": "写出 SELECT",
                           "assessment": "查询全表", "rubric": ["语法正确"]}]},
            ensure_ascii=False,
        )
        + "\n如需调整请告诉我。"
    ]

    revisions = editor.optimize_with_llm("学会 SQL", _plan(1), "更贴近考试", _CONFIG)

    assert [revision["title"] for revision in revisions] == ["查询入门"]


def test_optimize_passes_the_learners_note_to_the_model(gateway):
    gateway.replies = [_payload(
        {"chapter_no": 1, "title": "查询入门", "objectives": "写出 SELECT", "assessment": "查询全表"},
        {"chapter_no": 2, "title": "过滤", "objectives": "写出 WHERE", "assessment": "筛选行"},
    )]

    revisions = editor.optimize_with_llm("学会 SQL", _plan(2), " 多举生活里的例子 ", _CONFIG)

    assert gateway.asked[0][1].endswith("修改要求：多举生活里的例子")
    assert "按学习者提出的要求" in gateway.asked[0][0]
    assert revisions[1]["rubric"] == []  # 模型没给评分要点：保持默认


def test_extend_returns_just_the_chapters_asked_for(gateway):
    extra = {"title": "聚合", "difficulty": 4, "objectives": "会用 GROUP BY", "assessment": "统计平均分", "rubric": ["写出 GROUP BY"]}
    gateway.replies = [_payload(extra, extra, extra)]

    revisions = editor.extend_with_llm("学会 SQL", _plan(2), 2, _CONFIG)

    assert len(revisions) == 2
    assert [revision["chapter_no"] for revision in revisions] == [1, 2]  # 章号由课程自己接着排
    assert revisions[0]["difficulty"] == 4
    assert "正好 2 章" in gateway.asked[0][0]
    assert "请在现有 2 章之后续写 2 章" in gateway.asked[0][1]
    assert "现有最后一章的难度是 2/5" in gateway.asked[0][1]

    gateway.replies = [_payload(extra)]
    with pytest.raises(LlmCourseUnavailable) as short:
        editor.extend_with_llm("学会 SQL", _plan(2), 2, _CONFIG)
    assert "只续写了 1 章" in str(short.value)


def test_titles_carrying_their_own_chapter_number_are_cleaned_up(gateway):
    """生产的真实模型照着课程摘要的格式给标题带上章号——应用自己显示「第 N 章 · 标题」，不能重复。"""
    chapter = {"difficulty": 3, "objectives": "会用", "assessment": "练习"}
    gateway.replies = [_payload(
        {"title": "第5章「一元一次方程的拓展应用」", **chapter},
        {"title": "第 6 章：从方程到不等式入门", **chapter},
        {"title": "第七讲 —— 代数式的值", **chapter},
        {"title": "第三章·因式分解", **chapter},
        {"title": "“去括号与合并同类项”", **chapter},  # 只有引号、没有章号
        {"title": "第二次工业革命", **chapter},  # 「第二次」不是章号
        {"title": "第1章", **chapter},  # 只有章号：去掉就什么都不是，原样保留
    )]

    revisions = editor.extend_with_llm("学会 SQL", _plan(2), 7, _CONFIG)

    assert [revision["title"] for revision in revisions] == [
        "一元一次方程的拓展应用", "从方程到不等式入门", "代数式的值", "因式分解",
        "去括号与合并同类项", "第二次工业革命", "第1章",
    ]


def test_prompts_keep_titles_unnumbered_and_deepening_to_one_step(gateway):
    chapter = {"chapter_no": 1, "title": "一", "objectives": "能", "assessment": "练"}
    gateway.replies = [_payload(chapter), _payload(chapter), _payload({"title": "新的一章"})]

    editor.deepen_with_llm("学会 SQL", _plan(1), _CONFIG)
    editor.optimize_with_llm("学会 SQL", _plan(1), "更贴近考试", _CONFIG)
    editor.extend_with_llm("学会 SQL", _plan(1), 1, _CONFIG)

    deepen_system, optimize_system, extend_system = (asked[0] for asked in gateway.asked)
    # 「加深一级」在真实模型上会变成学术化的大跃进（初一的课写出「集合论视角」）
    assert "「加深一级」是往前一小步" in deepen_system
    assert "更高年级或大学才学的概念" in deepen_system
    # 三种改法的标题都不能带章号（应用自己显示章号）
    for system in (deepen_system, optimize_system, extend_system):
        assert "不要带「第N章」这样的章号" in system


def test_unusable_model_output_is_an_honest_failure(gateway):
    from app.llm.gateway import LlmUnavailable

    for reply in ("不是 JSON", '{"chapters": []}', _payload({"title": "  ", "objectives": "缺标题"})):
        gateway.replies = [reply]
        with pytest.raises(LlmCourseUnavailable):
            editor.deepen_with_llm("学会 SQL", _plan(1), _CONFIG)

    gateway.replies = [LlmUnavailable("连接超时")]
    with pytest.raises(LlmCourseUnavailable) as cause:
        editor.deepen_with_llm("学会 SQL", _plan(1), _CONFIG)
    assert "LLM 调用失败" in str(cause.value)


def test_default_rubric_matches_the_materialize_template():
    assert DEFAULT_RUBRIC == ["说明该概念的核心含义", "给出一个具体例子"]
