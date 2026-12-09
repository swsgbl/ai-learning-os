"""定制课程改稿（2026-12）：加深 / 续章 / 优化——三种改法各一条 LLM 调用。

来源解析与失败语义沿用 llm_course_generator（LlmCourseConfig；未配置、调用失败、
输出不可用一律 LlmCourseUnavailable → 端点如实 503，课程原样不动）。
输出是严格 JSON 的逐章改稿。加深 / 优化必须覆盖课程的每一章——缺一章整单作废
（不做半新半旧的课程）；模型的小走样（围栏、字段别名、多写了章）尽量容忍。
"""
from __future__ import annotations

import json
import re

from app.domain.course_management import chapter_digest, chapter_numbers
from app.domain.llm_course_generator import LlmCourseConfig, LlmCourseUnavailable

_REVISION_CONTRACT = (
    "只输出 JSON（不要 markdown 围栏、不要解释），结构：\n"
    '{"chapters": [{"chapter_no": 1, "title": "章节标题", "objectives": "学习目标（一句话）", '
    '"assessment": "练习题（让学生口头或书面作答）", "rubric": ["评分要点1", "评分要点2"]}]}'
)
_LIMITS = (
    "objectives 不超过 80 字，assessment 不超过 150 字，rubric 2-3 条、每条不超过 40 字；"
    "全部使用课程目标的语言。"
)
# 课程摘要把每章写成「第2章「标题」」，模型会照这个格式给标题带上章号——应用自己会显示
# 「第 N 章 · 标题」，带上就成了「第5章 · 第5章「…」」（生产的真实模型实测到的）。
_TITLE_RULE = "title 只写标题本身，不要带「第N章」这样的章号（应用会自己显示章号）；"
# 「加深一级」在真实模型上会变成学术化的大跃进（初一的课写出「集合论视角」「通解公式的完备性」）。
_ONE_STEP_DEEPER = (
    "「加深一级」是往前一小步：保持课程原有的学习者与平实的说法（课程目标里写了给谁学），"
    "加深后的内容仍要是这些学习者听得懂、做得出的；不要引入更高年级或大学才学的概念与术语。"
)
# 每章改稿的输出预算（token）：标题 + 学习目标 + 练习 + 评分要点 + JSON 开销。
# 网关默认只给 1024 token——不按章数加预算，长课程的改稿会被截断成半截 JSON。
_TOKENS_PER_CHAPTER = 450
_TOKENS_BASE = 400
MAX_OUTPUT_TOKENS = 8192


def output_budget(chapters: int) -> int:
    """按章数给 LLM 输出预算（不低于网关默认的 1024）。"""
    return min(MAX_OUTPUT_TOKENS, max(1024, _TOKENS_BASE + _TOKENS_PER_CHAPTER * max(1, chapters)))


def deepen_with_llm(goal: str, plan: dict, config: LlmCourseConfig) -> list[dict]:
    """整门课加深一级：每章的学习目标、练习、评分要点往深里改一步（章号不变）。"""
    numbers = chapter_numbers(plan)
    if not numbers:
        raise LlmCourseUnavailable("这门课还没有章节，没有可以加深的内容")
    system = (
        "你是课程设计师，负责把一门已有的自学课程整体加深一级。\n"
        + _REVISION_CONTRACT
        + "\n约束：chapters 与给出的课程逐章一一对应，chapter_no 原样保留，不增不减不换序；"
        "每章在原有内容的基础上往深里走一步（原理、适用边界、易错点、综合应用），不换主题；"
        "assessment 要比原来的练习更难：要求分析、推导、比较或迁移应用。"
        + _ONE_STEP_DEEPER + _TITLE_RULE + _LIMITS
    )
    revisions = _parse_revisions(_chat(config, system, chapter_digest(goal, plan), len(numbers)))
    return _only_existing_chapters(revisions, numbers)


def optimize_with_llm(goal: str, plan: dict, note: str, config: LlmCourseConfig) -> list[dict]:
    """按学习者写的要求逐章优化：标题、学习目标、练习、评分要点（章号与章数不变）。"""
    numbers = chapter_numbers(plan)
    if not numbers:
        raise LlmCourseUnavailable("这门课还没有章节，没有可以优化的内容")
    system = (
        "你是课程设计师，按学习者提出的要求改进一门已有的自学课程。\n"
        + _REVISION_CONTRACT
        + "\n约束：chapters 与给出的课程逐章一一对应，chapter_no 原样保留，不增不减不换序；"
        "保留每章的主题与顺序；按修改要求把标题改得更准确、学习目标改得更具体可检验、"
        "练习改得更贴合目标；修改要求没有涉及的章也要输出（润色即可）。" + _TITLE_RULE + _LIMITS
    )
    user = f"{chapter_digest(goal, plan)}\n\n修改要求：{note.strip()}"
    revisions = _parse_revisions(_chat(config, system, user, len(numbers)))
    return _only_existing_chapters(revisions, numbers)


def extend_with_llm(goal: str, plan: dict, count: int, config: LlmCourseConfig) -> list[dict]:
    """在课程末尾续写 count 章：接着往深处教，不重复已有章节。"""
    system = (
        "你是课程设计师，负责给一门已有的自学课程续写后面的章节。\n"
        "只输出 JSON（不要 markdown 围栏、不要解释），结构：\n"
        '{"chapters": [{"title": "新章节标题", "difficulty": 3, "objectives": "学习目标（一句话）", '
        '"assessment": "练习题（让学生口头或书面作答）", "rubric": ["评分要点1", "评分要点2"]}]}'
        f"\n约束：正好 {count} 章，接在现有最后一章之后继续往深处教，不重复已有章节；"
        "章节间有先修顺序、由浅入深；difficulty 为 1-5 整数。" + _TITLE_RULE + _LIMITS
    )
    digest = chapter_digest(goal, plan)
    outline = plan.get("outline") or []
    tail = f"（现有最后一章的难度是 {_difficulty(outline[-1].get('difficulty'))}/5，新章不低于它）" if outline else ""
    user = f"{digest}\n\n请在现有 {len(outline)} 章之后续写 {count} 章。{tail}"
    revisions = _parse_revisions(_chat(config, system, user, count))
    if len(revisions) < count:
        raise LlmCourseUnavailable(
            f"LLM 只续写了 {len(revisions)} 章（要求 {count} 章）——可以重试"
        )
    return revisions[:count]


def _chat(config: LlmCourseConfig, system: str, user: str, chapters: int) -> str:
    if not (config.endpoint and config.api_key and config.model):
        raise LlmCourseUnavailable("未配置 LLM（个人密钥或服务端网关）——加深、续章、优化需要 AI 改稿")
    from app.core.config import get_settings
    from app.llm.gateway import ChatMessage, LlmGateway, LlmUnavailable

    gateway = LlmGateway(
        endpoint=config.endpoint,
        api_key=config.api_key,
        model=config.model,
        timeout_seconds=config.timeout_seconds or 30.0,
        ollama_native=get_settings().llm_provider == "ollama",
    )
    try:
        return gateway.chat(
            (ChatMessage(role="system", content=system), ChatMessage(role="user", content=user)),
            temperature=0.2,
            max_tokens=output_budget(chapters),
        )
    except LlmUnavailable as cause:
        raise LlmCourseUnavailable(f"LLM 调用失败：{cause}") from cause


def _only_existing_chapters(revisions: list[dict], numbers: list[int]) -> list[dict]:
    """加深 / 优化的改稿必须覆盖课程的每一章；课程里没有的章号（模型多写的）丢掉。"""
    covered = {revision["chapter_no"] for revision in revisions}
    missing = [number for number in numbers if number not in covered]
    if missing:
        detail = "、".join(map(str, missing))
        raise LlmCourseUnavailable(f"LLM 改稿与课程章节对不上（缺第 {detail} 章）——可以重试")
    wanted = set(numbers)
    return [revision for revision in revisions if revision["chapter_no"] in wanted]


def _parse_revisions(raw: str) -> list[dict]:
    """LLM 输出 → 逐章改稿（字段截断到落库上限）；不是可解析的 JSON 就当 LLM 失败。

    容忍模型常见的小走样：markdown 围栏、顶层直接是数组、字段别名
    （assessment_stem / stem、rubric_points……）、学习目标写成数组、章号是字符串。
    """
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = None
    chapters = data.get("chapters") if isinstance(data, dict) else data
    if not isinstance(chapters, list) or not chapters:
        raise LlmCourseUnavailable("LLM 输出不是可解析的改稿 JSON——可以重试")
    revisions = []
    for position, item in enumerate(chapters, start=1):
        if not isinstance(item, dict):
            raise LlmCourseUnavailable("LLM 改稿里有缺标题的章——可以重试")
        title = _title(_first(item, "title", "chapter_title", "name"), 120)
        if not title:
            raise LlmCourseUnavailable("LLM 改稿里有缺标题的章——可以重试")
        revisions.append({
            "chapter_no": _whole_number(_first(item, "chapter_no", "chapter", "no"), position),
            "title": title,
            "objectives": _text(_first(item, "objectives", "goal", "learning_objectives"), 300),
            "assessment": _text(_first(item, "assessment", "assessment_stem", "stem", "practice"), 600),
            "rubric": _rubric(_first(item, "rubric", "rubric_points", "scoring_points")),
            "difficulty": _difficulty(item.get("difficulty")),
        })
    return revisions


def _first(item: dict, *keys: str) -> object:
    """按顺序取第一个有值的键（都没给就是 None）。"""
    for key in keys:
        if item.get(key) is not None:
            return item[key]
    return None


def _text(value: object, limit: int) -> str:
    """字符串截断；数组（模型把学习目标写成了要点列表）用「；」连起来。"""
    if isinstance(value, (list, tuple)):
        value = "；".join(str(part).strip() for part in value if str(part).strip())
    return str(value).strip()[:limit] if value is not None else ""


# 模型给标题自带的章号：「第5章」「第 6 章：」「第三章·」「第七讲 ——」（数字、汉字都见过）
_OWN_CHAPTER_NUMBER = re.compile(r"^\s*第\s*[0-9０-９一二三四五六七八九十百零两]+\s*[章讲节]\s*[：:·、.，,\-—–\s]*")
_WRAPPING_QUOTES = (("「", "」"), ("『", "』"), ("“", "”"), ("‘", "’"), ('"', '"'), ("'", "'"), ("《", "》"))


def _title(value: object, limit: int) -> str:
    """标题：去掉自带的章号和包在最外层的引号；去掉后什么都不是（标题只有章号）就原样保留。"""
    text = _text(value, limit)
    stripped = _OWN_CHAPTER_NUMBER.sub("", text).strip()
    for opening, closing in _WRAPPING_QUOTES:
        if len(stripped) >= 2 and stripped.startswith(opening) and stripped.endswith(closing):
            stripped = stripped[1:-1].strip()
            break
    return stripped or text


def _rubric(value: object) -> list[str]:
    """评分要点：字符串列表（或 [{"point": …}]、单条字符串）→ 最多 4 条非空文本。"""
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    points = []
    for part in value:
        if isinstance(part, dict):
            part = _first(part, "point", "text", "criterion")
        text = _text(part, 120)
        if text:
            points.append(text)
    return points[:4]


def _whole_number(value: object, fallback: int) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        digits = re.search(r"\d+", str(value or ""))
        return int(digits.group()) if digits else fallback


def _difficulty(value: object) -> int:
    try:
        return max(1, min(5, int(value)))
    except (TypeError, ValueError):
        return 3


__all__ = ["deepen_with_llm", "extend_with_llm", "optimize_with_llm", "output_budget"]
