"""AI 讲师讲稿（M22 讲稿接口）：模板兜底、LLM 逐章讲解、缓存、归属隔离。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.domain.lecture_generator import (
    LectureCache,
    LectureChapter,
    LectureCourse,
    LectureQuestion,
    assemble_lecture,
    lecture_course,
    lecture_section,
    template_section,
)
from app.domain.llm_course_generator import LlmCourseConfig
from app.main import create_app

SQLITE_URL = "sqlite+aiosqlite:///:memory:"
SECRET = "x" * 32


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET", SECRET)
    for name in ("LLM_ENDPOINT", "LLM_API_KEY", "LLM_MODEL"):
        monkeypatch.delenv(name, raising=False)
    get_settings.cache_clear()
    with TestClient(create_app(SQLITE_URL)) as c:
        yield c
    get_settings.cache_clear()


_DAG = {
    "nodes": [
        {"id": "sql:select", "canonical_name": "SELECT 基础查询", "subject": "sql", "description": "d", "difficulty": 1},
        {"id": "sql:where", "canonical_name": "WHERE 条件过滤", "subject": "sql", "description": "d", "difficulty": 2},
    ],
    "edges": [],
    "note": "lecture-test",
}


def _login(client, username):
    client.post("/api/v1/auth/register", json={"username": username, "password": "pass-word-1234"})
    token = client.post("/api/v1/auth/login", json={"username": username, "password": "pass-word-1234"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _materialize(client, headers):
    client.portal.call(client.app.state.users.set_role, _user(headers, client), "admin")
    assert client.post("/api/v1/concept-dag/versions", json=_DAG, headers=headers).status_code == 201
    draft = client.post("/api/v1/courses/generation-drafts", json={"goal": "学 SQL"}, headers=headers)
    assert draft.status_code == 201, draft.text
    mat = client.post(f"/api/v1/courses/generation-drafts/{draft.json()['id']}/materialize", headers=headers)
    assert mat.status_code == 201, mat.text
    return mat.json()["paper_id"]


def _user(headers, client):
    me = client.get("/api/v1/auth/me", headers=headers)
    return me.json()["username"]


# ---------- 纯函数 ----------


def _course() -> LectureCourse:
    return LectureCourse(
        title="定制课程 · 学 SQL",
        goal="学会用 SELECT 查询",
        chapters=(
            LectureChapter(
                chapter_no=1,
                title="SELECT 基础",
                difficulty=1,
                objectives="理解 SELECT 的语法",
                assessment_stem="解释 SELECT 做了什么",
                questions=(
                    LectureQuestion(
                        stem="SELECT * FROM t 返回什么？",
                        options=(("A", "整张表"), ("B", "一行")),
                        answer="A",
                        explanation="不带条件就是全表。",
                    ),
                ),
            ),
            LectureChapter(chapter_no=2, title="WHERE 过滤", difficulty=2, objectives="", assessment_stem="", questions=()),
        ),
    )


def test_template_section_reads_the_existing_material():
    section = template_section(_course(), _course().chapters[0])

    assert section["source"] == "template"
    assert section["paragraphs"] == [
        "下面进入第1章：SELECT 基础。",
        "学完这一章，你应该能够：理解 SELECT 的语法。",
        "这一章的练习是：SELECT * FROM t 返回什么。",
        "题目给出的选项是：选项A，整张表；选项B，一行。",
        "参考答案是：选项A，整张表。",
        "补充一点：不带条件就是全表。",
    ]
    # 模板没有比学习目标更多的内容可总结：不换个开头再把那句话读一遍
    assert section["takeaway"] == ""


def test_template_section_without_objectives_or_questions_still_has_something_to_say():
    section = template_section(_course(), _course().chapters[1])

    assert section["paragraphs"] == ["下面进入第2章：WHERE 过滤。"]
    assert section["takeaway"] == ""


def _chapter(**overrides) -> LectureChapter:
    base = {"chapter_no": 3, "title": "导数", "difficulty": 3, "objectives": "", "assessment_stem": "", "questions": ()}
    return LectureChapter(**{**base, **overrides})


def _question(stem: str = "题干", answer: str = "", options: tuple = (), explanation: str = "") -> LectureQuestion:
    return LectureQuestion(stem=stem, options=options, answer=answer, explanation=explanation)


def test_template_never_reads_out_the_answer_json():
    """模拟器实测：模板把评分要点 JSON 原样念出来——「正确答案是：{"rubric_points": …}」。"""
    essay = _question(
        "请用自己的话解释什么是导数。", '{"rubric_points": ["说明该概念的核心含义", "给出一个具体例子"]}'
    )
    coding = _question("写一个函数。", '{"reference_solution": "def f(): pass", "tests": ["assert f()"]}')

    spoken = template_section(_course(), _chapter(questions=(essay, coding)))["paragraphs"]

    assert spoken == [
        "下面进入第3章：导数。",
        "这一章的第1道练习是：请用自己的话解释什么是导数。",
        "回答的时候，注意做到这几点：说明该概念的核心含义；给出一个具体例子。",
        "这一章的第2道练习是：写一个函数。",
        "参考答案是：参考解法在题目页上，这里不逐行念代码。",
    ]
    assert not any("{" in piece or "rubric" in piece for piece in spoken)


def test_template_turns_structured_answers_into_words():
    options = (("A", "整张表"), ("B", "一行"))
    cases = [
        (_question("q", '{"option_index": 1}', options), "参考答案是：选项B，一行。"),
        (_question("q", '{"option_indices": [0, 1]}', options), "参考答案是：选项A，整张表；选项B，一行。"),
        (_question("q", '{"value": false}', options), "参考答案是：错误。"),
        (_question("q", '{"accepted": ["4", "四"]}', options), "参考答案是：4 或 四。"),
        (_question("q", '{"latex": "x^2"}', options), "参考答案是：x^2。"),
        (_question("q", "B", options), "参考答案是：选项B，一行。"),
        (_question("q", "导数是变化率", ()), "参考答案是：导数是变化率。"),
    ]
    for question, expected in cases:
        spoken = template_section(_course(), _chapter(questions=(question,)))["paragraphs"]
        assert spoken[-1] == expected, question.answer


def test_template_does_not_double_the_full_stop_and_mentions_prerequisites():
    section = template_section(
        _course(),
        _chapter(
            objectives="理解导数的定义。",
            assessment_stem="导数是什么？",
            prerequisites=("极限", "函数"),
        ),
    )

    assert section["paragraphs"] == [
        "下面进入第3章：导数。",
        "学完这一章，你应该能够：理解导数的定义。",
        "这一章建立在极限、函数的基础上；那部分如果不熟，可以先回去复习。",
        "读完可以试着回答这个问题：导数是什么。",
    ]


def test_lecture_course_maps_prerequisites_and_plain_string_options():
    class Row:
        def __init__(self, **fields):
            self.__dict__.update(fields)

    question = Row(
        knowledge=["c2"], sort_order=2, stem="题干", options=["甲", "乙"], answer='{"option_index": 0}', explanation=""
    )
    paper = Row(title="定制课程 · 微积分")
    plan = {
        "goal": "学微积分",
        "outline": [
            {"chapter_no": 1, "concept_id": "c1", "title": "极限"},
            {"chapter_no": 2, "concept_id": "c2", "title": "导数"},
        ],
        "lessons": [{"objectives": "理解极限"}, {"objectives": "会求导数"}],
        "assessments": [{"stem": "极限是什么"}, {"stem": "求导"}],
        "remediation": [{"review_chapters": []}, {"review_chapters": [1]}],
    }

    course = lecture_course(paper, [question], plan)

    assert course.title == "定制课程 · 微积分"
    assert [chapter.title for chapter in course.chapters] == ["极限", "导数"]
    assert course.chapters[1].prerequisites == ("极限",)
    assert course.chapters[0].prerequisites == ()
    assert course.chapters[1].questions[0].options == (("A", "甲"), ("B", "乙"))
    assert course.chapters[0].questions == ()


def test_lecture_intro_drops_the_course_title_prefix_and_does_not_repeat_the_goal():
    template = template_section(_course(), _course().chapters[0])
    course = LectureCourse(title="定制课程 · data analysis", goal="data analysis", chapters=())

    assert assemble_lecture("p", course, [])["intro"] == ["欢迎来到课程「data analysis」。", "这门课目前还没有章节。"]
    assert assemble_lecture("p", _course(), [template])["intro"] == [
        "欢迎来到课程「学 SQL」。",
        "这门课的学习目标是：学会用 SELECT 查询。",
        "全课一共1章，我会逐章讲解，每章讲完留一道题给你。",
    ]


def test_lecture_section_falls_back_to_template_when_explainer_returns_none():
    calls: list[int] = []

    def explain(course, chapter, config):
        calls.append(chapter.chapter_no)

    section = lecture_section(_course(), _course().chapters[0], LlmCourseConfig(None, None, None), explain)

    assert calls == [1]
    assert section["source"] == "template"


def test_lecture_section_falls_back_to_template_when_explainer_raises():
    def explain(course, chapter, config):
        raise RuntimeError("llm down")

    section = lecture_section(_course(), _course().chapters[0], LlmCourseConfig("e", "k", "m"), explain)

    assert section["source"] == "template"


def test_lecture_section_uses_llm_explanation_when_available():
    def explain(course, chapter, config):
        return {
            "chapter_no": chapter.chapter_no,
            "heading": "x",
            "paragraphs": ["先说问题。", "再来一个例子。"],
            "takeaway": "一句话",
            "source": "llm",
        }

    section = lecture_section(_course(), _course().chapters[0], LlmCourseConfig("e", "k", "m"), explain)

    assert section["paragraphs"] == ["先说问题。", "再来一个例子。"]
    assert section["source"] == "llm"


def test_assemble_lecture_reports_source_honestly():
    template = template_section(_course(), _course().chapters[0])
    llm = {**template, "source": "llm"}

    assert assemble_lecture("p", _course(), [template])["source"] == "template"
    assert assemble_lecture("p", _course(), [llm])["source"] == "llm"
    assert assemble_lecture("p", _course(), [llm, template])["source"] == "mixed"
    intro = assemble_lecture("p", _course(), [llm, template])["intro"]
    assert "全课一共2章" in intro[-1]
    assert "学会用 SELECT 查询" in "".join(intro)


def test_lecture_cache_is_lru_and_bounded():
    cache = LectureCache(capacity=2)
    cache.put(("a", "m"), {"v": 1})
    cache.put(("b", "m"), {"v": 2})
    assert cache.get(("a", "m")) == {"v": 1}  # a 变成最近使用
    cache.put(("c", "m"), {"v": 3})

    assert cache.get(("b", "m")) is None
    assert cache.get(("a", "m")) == {"v": 1}
    assert len(cache) == 2


# ---------- 接口 ----------


def test_lecture_without_llm_is_the_template_and_covers_every_chapter(client):
    h = _login(client, "lecture_ann")
    paper_id = _materialize(client, h)

    resp = client.get(f"/api/v1/papers/{paper_id}/lecture", headers=h)

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["paper_id"] == paper_id
    assert body["source"] == "template"
    assert len(body["sections"]) >= 1
    assert all(section["source"] == "template" for section in body["sections"])
    assert body["intro"] and body["outro"]
    assert "全课一共" in body["intro"][-1]
    # 与学习视图的章节数一致
    study_view = client.get(f"/api/v1/papers/{paper_id}/study", headers=h).json()
    assert [s["chapter_no"] for s in body["sections"]] == [c["chapter_no"] for c in study_view["chapters"]]
    assert len(client.app.state.lecture_cache) == 1


def test_lecture_uses_llm_per_chapter_and_caches(client, monkeypatch):
    calls: list[tuple[str, int]] = []

    def explain(course, chapter, config):
        calls.append((config.model, chapter.chapter_no))
        if chapter.chapter_no == 2:
            return None  # 这一章 LLM 没给出可解析的结果 → 回落模板
        return {
            "chapter_no": chapter.chapter_no,
            "heading": f"第{chapter.chapter_no}章 · {chapter.title}",
            "paragraphs": [f"LLM 讲解第{chapter.chapter_no}章。"],
            "takeaway": "小结",
            "source": "llm",
        }

    monkeypatch.setattr("app.api.routes.study.build_lecture", _build_with(explain))
    monkeypatch.setattr(
        "app.api.routes.course_workflow.resolve_llm_config",
        _config_with(model="fake-model"),
    )
    h = _login(client, "lecture_ben")
    paper_id = _materialize(client, h)

    first = client.get(f"/api/v1/papers/{paper_id}/lecture", headers=h)
    second = client.get(f"/api/v1/papers/{paper_id}/lecture", headers=h)

    assert first.status_code == 200, first.text
    body = first.json()
    assert body["source"] == "mixed"
    assert body["sections"][0]["source"] == "llm"
    assert body["sections"][0]["paragraphs"] == ["LLM 讲解第1章。"]
    assert any(section["source"] == "template" for section in body["sections"])
    assert calls, "LLM 应按章被调用"
    # 第二次走缓存：不再调用 LLM
    before = len(calls)
    assert second.json() == body
    assert len(calls) == before


def test_lecture_404_for_non_course_paper_and_other_users(client):
    owner = _login(client, "lecture_carol")
    paper_id = _materialize(client, owner)
    other = _login(client, "lecture_dave")

    assert client.get("/api/v1/papers/nonexistent/lecture", headers=owner).status_code == 404
    assert client.get(f"/api/v1/papers/{paper_id}/lecture", headers=other).status_code == 404


def _build_with(explain):
    from app.domain import lecture_generator as lg

    async def build(course, config, paper_id):
        sections = [lg.lecture_section(course, chapter, config, explain) for chapter in course.chapters]
        return lg.assemble_lecture(paper_id, course, sections)

    return build


def _config_with(model: str):
    from app.domain.llm_course_generator import LlmCourseConfig

    async def resolve(request):
        return LlmCourseConfig("https://llm.invalid", "synthetic-key", model)

    return resolve
