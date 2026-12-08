"""AI 讲师讲稿：把一门定制课程（章节 + 学习目标 + 练习题）组织成可以朗读的讲稿。

- LLM 可用：按章生成口语化讲解（严格 JSON；每章一次调用，互不依赖）；
- LLM 未配置 / 调用失败 / 输出不可解析：这一章回落到模板讲稿——用已有的章节标题、
  学习目标、练习题、参考答案与解析组织成段落。**永远有内容可讲**，来源如实标注。

讲稿结构（App / Web 共用）：
{
 "intro": ["开场段落", ...],
 "sections": [{"chapter_no": 1, "heading": "...", "paragraphs": [...], "takeaway": "...", "source": "llm"|"template"}],
 "outro": ["收尾段落", ...]
}
每个段落是一次语音合成单位，播放器逐段合成、渐进播放。
"""
from __future__ import annotations

import asyncio
import json
import re
from collections import OrderedDict
from collections.abc import Callable
from dataclasses import dataclass

from app.domain.course_workflow import COURSE_TITLE_PREFIX
from app.domain.llm_course_generator import LlmCourseConfig

MAX_PARAGRAPHS_PER_CHAPTER = 8
MAX_PARAGRAPH_CHARS = 600

_SYSTEM_PROMPT = """你是一位耐心的讲师，在给一位独自学习的学生讲课。
只输出 JSON（不要 markdown 围栏、不要解释），结构：
{"paragraphs": ["段落1", "段落2"], "takeaway": "一句话小结"}
要求：3 到 6 个段落，每段 2 到 4 句，口语化、可以直接朗读；先用一句话说明这一章要解决
什么问题，再讲核心概念，配一个具体例子，最后点出常见误区；不要罗列选项字母；讲解不得与
给出的练习题参考答案矛盾；全部使用课程目标的语言。"""


@dataclass(frozen=True)
class LectureQuestion:
    stem: str
    options: tuple[tuple[str, str], ...]
    answer: str
    explanation: str


@dataclass(frozen=True)
class LectureChapter:
    chapter_no: int
    title: str
    difficulty: int
    objectives: str
    assessment_stem: str
    questions: tuple[LectureQuestion, ...]
    """先修章节的标题（课程 plan 的 remediation 给出），模板讲稿用来交代「这一章建立在什么基础上」"""
    prerequisites: tuple[str, ...] = ()


@dataclass(frozen=True)
class LectureCourse:
    title: str
    goal: str
    chapters: tuple[LectureChapter, ...]


ChapterExplainer = Callable[[LectureCourse, LectureChapter, LlmCourseConfig], "dict | None"]


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


_OPTION_KEYS = "ABCDEFGHIJ"


def _spoken_options(raw: object) -> tuple[tuple[str, str], ...]:
    """题目的选项统一成 (字母, 内容)：题库里既有 [{"key", "text"}]，也有纯字符串列表。"""
    if not isinstance(raw, list):
        return ()
    spoken = []
    for index, option in enumerate(raw):
        key = _OPTION_KEYS[index] if index < len(_OPTION_KEYS) else str(index + 1)
        if isinstance(option, dict):
            spoken.append((str(option.get("key") or key), _text(option.get("text"))))
        else:
            spoken.append((key, _text(option)))
    return tuple(spoken)


def _sentence(text: str) -> str:
    """材料自带句末标点时不再叠一个：收尾统一成一个句号。"""
    return text.strip().rstrip(" \t\r\n。！？!?；;，,、") + "。"


def _readable_answer(question: LectureQuestion) -> tuple[str, str]:
    """参考答案写成人读的话：(内容, 类型)。类型 rubric = 开放题的答题要点，answer = 确定的答案。

    题库里的答案是 JSON（选项下标、评分要点……）——以前模板把它原样读出来
    （「正确答案是：{"rubric_points": …}」），没有比这更不像人话的了。
    """
    raw = question.answer.strip()
    if not raw:
        return "", "answer"
    by_key = {key: text for key, text in question.options}
    if raw in by_key:
        return f"选项{raw}，{by_key[raw]}" if by_key[raw] else f"选项{raw}", "answer"
    if raw[0] not in "{[":
        return raw, "answer"
    try:
        data = json.loads(raw)
    except ValueError:
        return raw, "answer"
    if not isinstance(data, dict):
        return raw, "answer"

    def option(index: object) -> str:
        if isinstance(index, bool) or not isinstance(index, int) or not 0 <= index < len(question.options):
            return ""
        key, text = question.options[index]
        return f"选项{key}，{text}" if text else f"选项{key}"

    if isinstance(data.get("rubric_points"), list):
        points = [str(point).strip(" 。；;") for point in data["rubric_points"] if str(point).strip()]
        return "；".join(points), "rubric"
    if isinstance(data.get("option_indices"), list):
        return "；".join(filter(None, (option(index) for index in data["option_indices"]))), "answer"
    if "option_index" in data:
        return option(data["option_index"]), "answer"
    if isinstance(data.get("value"), bool):
        return ("正确" if data["value"] else "错误"), "answer"
    if "value" in data:
        return str(data["value"]), "answer"
    if isinstance(data.get("accepted"), list):
        return " 或 ".join(str(item) for item in data["accepted"]), "answer"
    if "latex" in data:
        return str(data["latex"]), "answer"
    if "reference_solution" in data:
        return "参考解法在题目页上，这里不逐行念代码", "answer"
    return raw, "answer"


def lecture_course(paper, questions: list, plan: dict) -> LectureCourse:
    """试卷行 + 题目行 + 课程 plan → 讲稿输入（章节归属与学习视图同一套规则）。"""
    by_concept: dict[str, list] = {}
    for question in questions:
        knowledge = question.knowledge if isinstance(question.knowledge, list) else []
        for concept_id in knowledge:
            if isinstance(concept_id, str):
                by_concept.setdefault(concept_id, []).append(question)
    outline = plan.get("outline", [])
    lessons = plan.get("lessons", [])
    assessments = plan.get("assessments", [])
    remediation = plan.get("remediation", [])
    titles_by_no = {
        int(entry.get("chapter_no", index + 1)): _text(entry.get("title"))
        for index, entry in enumerate(outline)
    }
    chapters = []
    for index, entry in enumerate(outline):
        lesson = lessons[index] if index < len(lessons) else {}
        assessment = assessments[index] if index < len(assessments) else {}
        review = remediation[index] if index < len(remediation) and isinstance(remediation[index], dict) else {}
        chapter_no = int(entry.get("chapter_no", index + 1))
        concept_id = entry.get("concept_id", f"llm:{index + 1}")
        owned = by_concept.get(concept_id, [])
        if not owned:
            owned = [question for question in questions if question.sort_order == index + 1]
        chapters.append(
            LectureChapter(
                chapter_no=chapter_no,
                title=_text(entry.get("title")) or f"第{chapter_no}章",
                difficulty=int(entry.get("difficulty", 3) or 3),
                objectives=_text(lesson.get("objectives")),
                assessment_stem=_text(assessment.get("stem")),
                questions=tuple(
                    LectureQuestion(
                        stem=_text(question.stem),
                        options=_spoken_options(question.options),
                        answer=_text(question.answer),
                        explanation=_text(question.explanation),
                    )
                    for question in owned
                ),
                prerequisites=tuple(
                    title
                    for title in (titles_by_no.get(number) for number in review.get("review_chapters") or [])
                    if title
                ),
            )
        )
    goal = _text(plan.get("goal")) or _text(getattr(paper, "goal", None))
    return LectureCourse(title=_text(paper.title) or "定制课程", goal=goal, chapters=tuple(chapters))


def template_section(course: LectureCourse, chapter: LectureChapter) -> dict:
    """模板讲稿（没有接 AI、或 AI 讲解失败时的兜底）：不依赖 LLM，按「导学」的顺序把这一章
    已有的材料讲出来——讲什么、学完能做到什么、需要什么基础、练习是什么、怎样算答得好。

    只讲材料里有的事实，不编内容；材料本身没有多少可讲，所以也不假装讲得多。
    """
    paragraphs = [f"下面进入第{chapter.chapter_no}章：{chapter.title}。"]
    if chapter.objectives:
        paragraphs.append(f"学完这一章，你应该能够：{_sentence(chapter.objectives)}")
    if chapter.prerequisites:
        paragraphs.append("这一章建立在" + "、".join(chapter.prerequisites) + "的基础上；那部分如果不熟，可以先回去复习。")
    several = len(chapter.questions) > 1
    for number, question in enumerate(chapter.questions, start=1):
        lead = f"这一章的第{number}道练习" if several else "这一章的练习"
        piece = f"{lead}是：{_sentence(question.stem)}"
        paragraphs.append(piece)
        spoken = [(key, text) for key, text in question.options if text]
        if spoken:
            paragraphs.append("题目给出的选项是：" + "；".join(f"选项{key}，{text}" for key, text in spoken) + "。")
        answer, kind = _readable_answer(question)
        if answer:
            paragraphs.append(
                f"回答的时候，注意做到这几点：{answer}。"
                if kind == "rubric"
                else f"参考答案是：{answer}。"
            )
        if question.explanation:
            paragraphs.append(f"补充一点：{_sentence(question.explanation)}")
    if not chapter.questions and chapter.assessment_stem:
        paragraphs.append(f"读完可以试着回答这个问题：{_sentence(chapter.assessment_stem)}")
    return {
        "chapter_no": chapter.chapter_no,
        "heading": f"第{chapter.chapter_no}章 · {chapter.title}",
        "paragraphs": paragraphs,
        # 模板没有比学习目标更多的内容可总结：不把刚才那句话换个开头再读一遍
        "takeaway": "",
        "source": "template",
    }


def _parse_explanation(raw: str) -> dict | None:
    text = raw.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1)
    try:
        data = json.loads(text)
    except (TypeError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    raw_paragraphs = data.get("paragraphs")
    if not isinstance(raw_paragraphs, list):
        return None
    paragraphs = [str(item).strip() for item in raw_paragraphs if isinstance(item, str) and item.strip()]
    if not 1 <= len(paragraphs) <= MAX_PARAGRAPHS_PER_CHAPTER:
        return None
    if any(len(paragraph) > MAX_PARAGRAPH_CHARS for paragraph in paragraphs):
        return None
    takeaway = str(data.get("takeaway") or "").strip()[:120]
    return {"paragraphs": paragraphs, "takeaway": takeaway}


def explain_chapter_with_llm(
    course: LectureCourse, chapter: LectureChapter, config: LlmCourseConfig
) -> dict | None:
    """LLM 讲解一章。不可用、调用失败、输出不可解析一律返回 None（调用方回落模板）。"""
    if not (config.endpoint and config.api_key and config.model):
        return None
    from app.core.config import get_settings
    from app.llm.gateway import ChatMessage, LlmGateway, LlmUnavailable

    gateway = LlmGateway(
        endpoint=config.endpoint,
        api_key=config.api_key,
        model=config.model,
        timeout_seconds=config.timeout_seconds or 30.0,
        ollama_native=get_settings().llm_provider == "ollama",
    )
    practice = []
    for number, question in enumerate(chapter.questions, start=1):
        answer, kind = _readable_answer(question)
        item = f"{number}. {question.stem}｜参考答案：{answer or '（未给出）'}"
        if kind == "rubric":
            item = f"{number}. {question.stem}｜开放题，评分要点：{answer}"
        if question.explanation:
            item += f"｜解析：{question.explanation}"
        practice.append(item)
    practice_block = "本章练习题：\n" + "\n".join(practice) if practice else "本章练习题：（无）"
    if chapter.prerequisites:
        practice_block = "先修章节：" + "、".join(chapter.prerequisites) + "\n" + practice_block
    user = (
        f"课程：{course.title}\n课程目标：{course.goal}\n"
        f"本章：第{chapter.chapter_no}章 {chapter.title}（难度 {chapter.difficulty}/5）\n"
        f"本章学习目标：{chapter.objectives or '（未给出）'}\n"
        f"本章评估题：{chapter.assessment_stem or '（未给出）'}\n{practice_block}"
    )
    try:
        raw = gateway.chat(
            (
                ChatMessage(role="system", content=_SYSTEM_PROMPT),
                ChatMessage(role="user", content=user),
            ),
            temperature=0.4,
        )
    except LlmUnavailable:
        return None
    explanation = _parse_explanation(raw)
    if explanation is None:
        return None
    takeaway = explanation["takeaway"] or chapter.objectives or chapter.title
    return {
        "chapter_no": chapter.chapter_no,
        "heading": f"第{chapter.chapter_no}章 · {chapter.title}",
        "paragraphs": explanation["paragraphs"],
        "takeaway": takeaway,
        "source": "llm",
    }


def lecture_section(
    course: LectureCourse,
    chapter: LectureChapter,
    config: LlmCourseConfig,
    explain: ChapterExplainer = explain_chapter_with_llm,
) -> dict:
    """一章的讲稿：先试 LLM，拿不到就用模板。"""
    try:
        section = explain(course, chapter, config)
    except Exception:  # noqa: BLE001 - 讲解失败不等于不能讲课，回落模板
        section = None
    if section is None:
        return template_section(course, chapter)
    return section


def assemble_lecture(paper_id: str, course: LectureCourse, sections: list[dict]) -> dict:
    sources = {section["source"] for section in sections}
    source = sources.pop() if len(sources) == 1 else "mixed"
    count = len(sections)
    # 试卷标题是「定制课程 · 目标」：念出来的时候去掉前缀
    name = course.title
    if name.startswith(COURSE_TITLE_PREFIX):
        name = name[len(COURSE_TITLE_PREFIX):].strip() or course.goal or course.title
    intro = [f"欢迎来到课程「{name}」。"]
    if course.goal and course.goal != name:
        intro.append(f"这门课的学习目标是：{_sentence(course.goal)}")
    intro.append(
        f"全课一共{count}章，我会逐章讲解，每章讲完留一道题给你。"
        if count
        else "这门课目前还没有章节。"
    )
    outro = [
        "整门课讲完了。建议回到课程页把各章练习做一遍，或者直接开始模拟考，看看自己掌握了多少。"
    ]
    return {
        "paper_id": paper_id,
        "title": course.title,
        "goal": course.goal,
        "source": source,
        "intro": intro,
        "sections": sections,
        "outro": outro,
    }


async def build_lecture(
    course: LectureCourse,
    config: LlmCourseConfig,
    paper_id: str,
    explain: ChapterExplainer = explain_chapter_with_llm,
) -> dict:
    """整门课的讲稿：各章并行生成（LLM 调用在线程池里跑，总耗时≈最慢的一章）。"""
    if not course.chapters:
        return assemble_lecture(paper_id, course, [])

    async def one(chapter: LectureChapter) -> dict:
        return await asyncio.to_thread(lecture_section, course, chapter, config, explain)

    sections = list(await asyncio.gather(*(one(chapter) for chapter in course.chapters)))
    return assemble_lecture(paper_id, course, sections)


class LectureCache:
    """进程内讲稿缓存（LRU）。键带模型名：换了 LLM 配置会重新生成。"""

    def __init__(self, capacity: int = 64) -> None:
        self._capacity = capacity
        self._items: OrderedDict[tuple, dict] = OrderedDict()

    def get(self, key: tuple) -> dict | None:
        if key not in self._items:
            return None
        self._items.move_to_end(key)
        return self._items[key]

    def put(self, key: tuple, value: dict) -> None:
        self._items[key] = value
        self._items.move_to_end(key)
        while len(self._items) > self._capacity:
            self._items.popitem(last=False)

    def drop(self, paper_id: str) -> int:
        """课程被改过：这份卷的讲稿全部作废（键 = (卷 id, 模型名)，各模型的都清）。"""
        stale = [key for key in self._items if key[0] == paper_id]
        for key in stale:
            del self._items[key]
        return len(stale)

    def __len__(self) -> int:
        return len(self._items)


__all__ = [
    "ChapterExplainer",
    "LectureCache",
    "LectureChapter",
    "LectureCourse",
    "LectureQuestion",
    "assemble_lecture",
    "build_lecture",
    "explain_chapter_with_llm",
    "lecture_course",
    "lecture_section",
    "template_section",
]
