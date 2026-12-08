"""定制课程管理（2026-12）：生成好的课程随时可以改，不必重新生成一门。

五个动作全部只动课程 plan（纯函数：深拷贝出一份新 plan，入参不动）：
- rename：改课程名（学习目标）；
- edit_chapter：手动改一章的标题 / 学习目标 / 练习；
- apply_revisions：按 LLM 给的逐章改稿覆盖（加深、优化共用）；
- deepen：apply_revisions + 每章难度上调一级；
- extend：在课程末尾续写新章。

整单生效：改稿必须与课程逐章一一对应——缺一章、多一章都抛 RevisionMismatch，
调用方据此不改课程（不做半新半旧的课程）。LLM 调用在 llm_course_editor，
落库在 api/routes/course_manage。
"""
from __future__ import annotations

import copy
import math

from app.domain.course_workflow import course_paper_title

# 一门课的章数上限（每章一道 5 分钟的练习：16 章 = 80 分钟的卷子）
MAX_CHAPTERS = 16
# 一次最多续写几章
EXTEND_MAX = 4
# 没有给出评分要点时的默认 rubric（与 materialize 的模板题一致）
DEFAULT_RUBRIC = ["说明该概念的核心含义", "给出一个具体例子"]


class ChapterNotFound(ValueError):
    """章节号不在课程里。"""


class CourseTooLong(ValueError):
    """续写后会超过章数上限。"""


class RevisionMismatch(ValueError):
    """改稿与课程章节对不上（缺章 / 多了课程里没有的章）。"""

    def __init__(self, missing: list[int], unknown: list[int]) -> None:
        self.missing = missing
        self.unknown = unknown
        super().__init__(f"改稿与章节对不上：缺 {missing}，多出 {unknown}")


def chapter_numbers(plan: dict) -> list[int]:
    """课程的章号（按大纲顺序）。"""
    return [
        int(chapter.get("chapter_no", index + 1))
        for index, chapter in enumerate(plan.get("outline") or [])
    ]


def rename_course(plan: dict, goal: str) -> dict:
    """改课程名：课程页、首页卡片、考场里显示的都是它。"""
    updated = copy.deepcopy(plan)
    updated["goal"] = goal.strip()
    return updated


def edit_chapter(
    plan: dict,
    chapter_no: int,
    *,
    title: str | None = None,
    objectives: str | None = None,
    assessment_stem: str | None = None,
) -> dict:
    """手动改一章：传了哪一项就改哪一项（None = 不动）。"""
    numbers = chapter_numbers(plan)
    if chapter_no not in numbers:
        raise ChapterNotFound(f"课程里没有第 {chapter_no} 章")
    index = numbers.index(chapter_no)
    updated = copy.deepcopy(plan)
    if title is not None:
        updated["outline"][index]["title"] = title.strip()
    if objectives is not None:
        _entry(updated, "lessons", index, chapter_no)["objectives"] = objectives.strip()
    if assessment_stem is not None:
        _entry(updated, "assessments", index, chapter_no)["stem"] = assessment_stem.strip()
    return updated


def apply_revisions(plan: dict, revisions: list[dict]) -> dict:
    """逐章覆盖标题 / 学习目标 / 练习 / 评分要点（加深、优化共用）。

    改稿里空着的字段保持原样。章节必须一一对应，否则 RevisionMismatch。
    """
    numbers = chapter_numbers(plan)
    by_no: dict[int, dict] = {}
    for revision in revisions:
        by_no[int(revision["chapter_no"])] = revision
    missing = [number for number in numbers if number not in by_no]
    unknown = sorted(number for number in by_no if number not in numbers)
    if missing or unknown:
        raise RevisionMismatch(missing, unknown)
    updated = copy.deepcopy(plan)
    for index, number in enumerate(numbers):
        revision = by_no[number]
        if revision.get("title"):
            updated["outline"][index]["title"] = revision["title"]
        lesson = _entry(updated, "lessons", index, number)
        if revision.get("objectives"):
            lesson["objectives"] = revision["objectives"]
        assessment = _entry(updated, "assessments", index, number)
        if revision.get("assessment"):
            assessment["stem"] = revision["assessment"]
        if revision.get("rubric"):
            assessment["rubric_points"] = list(revision["rubric"])
    return updated


def deepen(plan: dict, revisions: list[dict]) -> tuple[dict, int]:
    """加深 = 逐章改稿 + 每章难度上调一级（已是 5/5 的不再涨，只换内容）。

    返回 (新 plan, 已在最高难度的章数)。
    """
    updated = apply_revisions(plan, revisions)
    capped = 0
    for chapter in updated["outline"]:
        current = _difficulty(chapter.get("difficulty"))
        capped += current >= 5
        chapter["difficulty"] = min(5, current + 1)
    return updated, capped


def extend(plan: dict, new_chapters: list[dict]) -> dict:
    """在末尾续写：章号接着排；概念 id 用 llm:N（同 LLM 动态课程——概念图里没有这些章）。"""
    updated = copy.deepcopy(plan)
    outline = updated.setdefault("outline", [])
    last = max(chapter_numbers(updated), default=0)
    if len(outline) + len(new_chapters) > MAX_CHAPTERS:
        raise CourseTooLong(f"课程最多 {MAX_CHAPTERS} 章，现在已有 {len(outline)} 章")
    existing_ids = {chapter.get("concept_id") for chapter in outline}
    for offset, chapter in enumerate(new_chapters, start=1):
        number = last + offset
        concept_id = f"llm:{number}"
        while concept_id in existing_ids:  # 章号不连续的旧课程：别撞上已有概念 id
            concept_id += "x"
        existing_ids.add(concept_id)
        outline.append({
            "chapter_no": number,
            "concept_id": concept_id,
            "title": chapter["title"],
            "difficulty": chapter["difficulty"],
        })
        updated.setdefault("lessons", []).append({
            "chapter_no": number,
            "objectives": chapter.get("objectives", ""),
            "resources": [],
        })
        updated.setdefault("assessments", []).append({
            "chapter_no": number,
            "concept_id": concept_id,
            "assessment_kind": "llm_explain",
            "stem": chapter["assessment"],
            "rubric_points": list(chapter.get("rubric") or []),
        })
        updated.setdefault("remediation", []).append({
            "chapter_no": number,
            "concept_id": concept_id,
            "review_chapters": [number - 1] if number > 1 else [],
        })
        updated["ordered_concepts"] = [*(updated.get("ordered_concepts") or []), concept_id]
        updated["matched_competencies"] = [
            *(updated.get("matched_competencies") or []),
            chapter["title"],
        ]
    return updated


def paper_profile(plan: dict) -> dict:
    """课程卷在首页 / 考场里的门面：标题、副标题、难度档、时长（每章一道 5 分钟的练习）。

    materialize 与课程管理共用——改名、加深、续写之后首页卡片跟着变。
    """
    difficulties = [_difficulty(chapter.get("difficulty")) for chapter in plan.get("outline") or []] or [3]
    average = sum(difficulties) / len(difficulties)
    seconds = max(60, 300 * len(plan.get("assessments") or []))
    return {
        "title": course_paper_title(plan.get("goal")),
        "subtitle": f"目标：{(plan.get('goal') or '').strip()}"[:200],
        "difficulty": "basic" if average < 2.5 else "core" if average < 3.5 else "advanced",
        "duration_minutes": max(1, math.ceil(seconds / 60)),
    }


def chapter_digest(goal: str, plan: dict) -> str:
    """现有课程的人读摘要——改稿提示词里「这门课现在长什么样」。"""
    lessons = plan.get("lessons") or []
    assessments = plan.get("assessments") or []
    lines = [f"课程目标：{goal}" if goal else "课程目标：（未给出）", "现有章节："]
    for index, chapter in enumerate(plan.get("outline") or []):
        number = int(chapter.get("chapter_no", index + 1))
        lesson = lessons[index] if index < len(lessons) else {}
        assessment = assessments[index] if index < len(assessments) else {}
        lines.append(f"第{number}章「{chapter.get('title', '')}」（难度 {_difficulty(chapter.get('difficulty'))}/5）")
        lines.append(f"  学习目标：{lesson.get('objectives') or '（未给出）'}")
        lines.append(f"  练习：{assessment.get('stem') or '（未给出）'}")
    return "\n".join(lines)


def _entry(plan: dict, key: str, index: int, chapter_no: int) -> dict:
    """plan[key][index]；列表比大纲短（旧课程）就补齐到这一章。"""
    entries = plan.setdefault(key, [])
    while len(entries) <= index:
        entries.append({"chapter_no": chapter_no})
    if not isinstance(entries[index], dict):
        entries[index] = {"chapter_no": chapter_no}
    return entries[index]


def _difficulty(value: object) -> int:
    try:
        return max(1, min(5, int(value)))
    except (TypeError, ValueError):
        return 3


__all__ = [
    "DEFAULT_RUBRIC",
    "EXTEND_MAX",
    "MAX_CHAPTERS",
    "ChapterNotFound",
    "CourseTooLong",
    "RevisionMismatch",
    "apply_revisions",
    "chapter_digest",
    "chapter_numbers",
    "deepen",
    "edit_chapter",
    "extend",
    "paper_profile",
    "rename_course",
]
