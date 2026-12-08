"""定制课程管理 API：POST /api/v1/papers/{paper_id}/manage 的五个动作与边界。"""
from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.core.config import get_settings
from app.db.orm import QuestionRow
from app.db.test_gate import pg_test_gate_from_env
from app.domain.lecture_generator import LectureCache
from app.main import create_app

SQLITE_URL = "sqlite+aiosqlite:///:memory:"
SECRET = "x" * 32
#: 设了 AIOS_PG_TEST_URL（安全门控只放行隔离测试库）就整套改在真实 PostgreSQL 上跑——
#: SQLite 不查列宽，超长的课程名 / 练习 / 评分要点只有到了生产库才会被拒绝。
DB_URL = pg_test_gate_from_env().url or SQLITE_URL


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET", SECRET)
    for name in ("LLM_ENDPOINT", "LLM_API_KEY", "LLM_MODEL"):
        monkeypatch.delenv(name, raising=False)
    get_settings.cache_clear()
    with TestClient(create_app(DB_URL)) as c:
        yield c
    get_settings.cache_clear()


_DAG = {
    "nodes": [
        {"id": "sql:select", "canonical_name": "SELECT 基础查询", "subject": "sql", "description": "会写 SELECT", "difficulty": 1},
        {"id": "sql:where", "canonical_name": "WHERE 条件过滤", "subject": "sql", "description": "会写 WHERE", "difficulty": 2},
    ],
    "edges": [],
    "note": "manage-test",
}


def _login(client, username):
    client.post("/api/v1/auth/register", json={"username": username, "password": "pass-word-1234"})
    token = client.post("/api/v1/auth/login", json={"username": username, "password": "pass-word-1234"}).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _course(client, headers, username, goal="学 SQL"):
    """发布一张 SQL 概念图 → 生成并 materialize 一门两章的课程。"""
    client.portal.call(client.app.state.users.set_role, username, "admin")
    assert client.post("/api/v1/concept-dag/versions", json=_DAG, headers=headers).status_code == 201
    draft = client.post("/api/v1/courses/generation-drafts", json={"goal": goal}, headers=headers)
    assert draft.status_code == 201, draft.text
    mat = client.post(f"/api/v1/courses/generation-drafts/{draft.json()['id']}/materialize", headers=headers)
    assert mat.status_code == 201, mat.text
    return mat.json()["paper_id"]


def _manage(client, headers, paper_id, **body):
    response = client.post(f"/api/v1/papers/{paper_id}/manage", json=body, headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _study(client, headers, paper_id):
    response = client.get(f"/api/v1/papers/{paper_id}/study", headers=headers)
    assert response.status_code == 200, response.text
    return response.json()


def _questions(client, paper_id):
    async def load():
        async with client.app.state.sessionmaker() as session:
            rows = (await session.execute(select(QuestionRow).where(QuestionRow.paper_id == paper_id))).scalars().all()
            return [(row.id, row.sort_order, row.stem, row.difficulty, row.knowledge, json.loads(row.answer)) for row in rows]

    return sorted(client.portal.call(load), key=lambda row: row[1])


def _paper_row(client, headers, paper_id):
    return next(paper for paper in client.get("/api/v1/papers", headers=headers).json() if paper["id"] == paper_id)


def _revisions(*numbers: int, title="改后") -> list[dict]:
    return [
        {
            "chapter_no": number,
            "title": f"{title}{number}",
            "objectives": f"目标{number}",
            "assessment": f"练习{number}",
            "rubric": [f"要点{number}"],
        }
        for number in numbers
    ]


# ---------- rename / edit（不需要 LLM） ----------


def test_rename_updates_the_course_everywhere(client):
    h = _login(client, "manage_alice")
    paper_id = _course(client, h, "manage_alice")
    before = _questions(client, paper_id)

    body = _manage(client, h, paper_id, action="rename", goal="  学会 SQL 数据分析  ")

    assert body["action"] == "rename"
    assert body["summary"] == "课程已改名为「学会 SQL 数据分析」"
    study = _study(client, h, paper_id)
    assert study["paper_title"] == "定制课程 · 学会 SQL 数据分析"
    assert study["goal"] == "学会 SQL 数据分析"
    assert study["chapter_count"] == 2
    # 首页卡片跟着改，而且仍然认得出是定制课程（老课程靠标题回退认出——改名不能把它弄丢）
    paper = _paper_row(client, h, paper_id)
    assert paper["title"] == "定制课程 · 学会 SQL 数据分析"
    assert paper["subtitle"] == "目标：学会 SQL 数据分析"
    assert paper["is_course"] is True
    assert paper["mine"] is True
    assert _questions(client, paper_id) == before  # 改名不动题
    audit = client.portal.call(client.app.state.audit.list_recent, 5)
    assert any(entry["action"] == "course.rename" for entry in audit)


def test_edit_chapter_updates_that_practice_question_in_place(client):
    h = _login(client, "manage_bob")
    paper_id = _course(client, h, "manage_bob")
    before = _questions(client, paper_id)

    body = _manage(
        client, h, paper_id,
        action="edit", chapter_no=2, title="条件过滤", objectives="会写带条件的查询", assessment_stem="写一个 WHERE 的例子",
    )

    assert body["summary"] == "第 2 章已更新"
    chapters = _study(client, h, paper_id)["chapters"]
    assert [chapter["title"] for chapter in chapters] == ["SELECT 基础查询", "条件过滤"]
    assert chapters[1]["objectives"] == "会写带条件的查询"
    assert chapters[1]["assessment_stem"] == "写一个 WHERE 的例子"
    after = _questions(client, paper_id)
    assert [row[:2] for row in after] == [row[:2] for row in before]  # 题号、题序都没变
    assert after[1][2] == "写一个 WHERE 的例子"
    assert after[0] == before[0]


def test_edit_a_chapter_the_course_does_not_have_is_404(client):
    h = _login(client, "manage_cee")
    paper_id = _course(client, h, "manage_cee")
    response = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": "edit", "chapter_no": 9, "title": "不存在"}, headers=h)
    assert response.status_code == 404
    assert "第 9 章" in response.json()["detail"]


# ---------- deepen / extend / optimize（LLM 改稿） ----------


def test_deepen_applies_the_revisions_and_steps_the_difficulty_up(client, monkeypatch):
    seen = {}

    def fake_deepen(goal, plan, config):
        seen.update(goal=goal, chapters=[chapter["chapter_no"] for chapter in plan["outline"]])
        return _revisions(1, 2, title="加深")

    monkeypatch.setattr("app.api.routes.course_manage.deepen_with_llm", fake_deepen)
    h = _login(client, "manage_dan")
    paper_id = _course(client, h, "manage_dan")
    assert _paper_row(client, h, paper_id)["difficulty"] == "basic"

    body = _manage(client, h, paper_id, action="deepen")

    assert seen == {"goal": "学 SQL", "chapters": [1, 2]}
    assert body["summary"] == "已加深全部 2 章（难度各上调一级）"
    assert body["study"]["chapters"][1]["title"] == "加深2"
    assert [chapter["difficulty"] for chapter in _study(client, h, paper_id)["chapters"]] == [2, 3]
    questions = _questions(client, paper_id)
    assert [row[3] for row in questions] == [2, 3]
    assert [row[2] for row in questions] == ["练习1", "练习2"]
    assert questions[1][4] == ["sql:where"]  # 概念归属不变
    assert questions[1][5] == {"rubric_points": ["要点2"]}  # 开放题的评分要点跟着改
    assert _paper_row(client, h, paper_id)["difficulty"] == "core"  # 平均难度 2.5


def test_without_an_llm_the_course_is_left_untouched_and_the_reason_is_honest(client):
    h = _login(client, "manage_erin")
    paper_id = _course(client, h, "manage_erin")
    before = _study(client, h, paper_id)

    for action, extra in (("deepen", {}), ("extend", {"count": 2}), ("optimize", {"note": "更简单"})):
        response = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": action, **extra}, headers=h)
        assert response.status_code == 503, response.text
        assert "课程没有改动" in response.json()["detail"]
        assert "未配置 LLM" in response.json()["detail"]

    assert _study(client, h, paper_id) == before


def test_a_revision_that_does_not_match_the_chapters_changes_nothing(client, monkeypatch):
    monkeypatch.setattr("app.api.routes.course_manage.deepen_with_llm", lambda goal, plan, config: _revisions(1))
    h = _login(client, "manage_fay")
    paper_id = _course(client, h, "manage_fay")
    before = _study(client, h, paper_id)

    response = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": "deepen"}, headers=h)

    assert response.status_code == 503
    assert "课程没有改动" in response.json()["detail"]
    assert _study(client, h, paper_id) == before


def test_extend_adds_chapters_with_their_practice_questions(client, monkeypatch):
    def fake_extend(goal, plan, count, config):
        assert count == 2
        return [
            {"title": "聚合", "difficulty": 3, "objectives": "会用 GROUP BY", "assessment": "统计平均分", "rubric": ["写出 GROUP BY"]},
            {"title": "子查询", "difficulty": 4, "objectives": "会写子查询", "assessment": "找高于平均分的行", "rubric": []},
        ]

    monkeypatch.setattr("app.api.routes.course_manage.extend_with_llm", fake_extend)
    h = _login(client, "manage_gil")
    paper_id = _course(client, h, "manage_gil")
    assert _paper_row(client, h, paper_id)["duration_minutes"] == 10

    body = _manage(client, h, paper_id, action="extend", count=2)

    assert body["summary"] == "已续写 2 章，现在共 4 章"
    assert body["study"]["chapter_count"] == 4
    chapters = _study(client, h, paper_id)["chapters"]
    assert [(chapter["chapter_no"], chapter["title"]) for chapter in chapters[2:]] == [(3, "聚合"), (4, "子查询")]
    assert chapters[3]["assessment_stem"] == "找高于平均分的行"
    questions = _questions(client, paper_id)
    assert [row[1] for row in questions] == [1, 2, 3, 4]
    assert questions[2][2] == "统计平均分"
    assert questions[2][4] == ["llm:3"]
    assert questions[3][4] == ["llm:4"]
    assert questions[3][5] == {"rubric_points": ["说明该概念的核心含义", "给出一个具体例子"]}  # 没给要点用默认
    assert _paper_row(client, h, paper_id)["duration_minutes"] == 20
    exam = client.post(f"/api/v1/papers/{paper_id}/exams", json={"mode": "exam"}, headers=h)
    assert exam.status_code == 201, exam.text
    assert len(exam.json()["questions"]) == 4


def test_extend_refuses_to_grow_past_the_limit_before_asking_the_llm(client, monkeypatch):
    monkeypatch.setattr("app.api.routes.course_manage.MAX_CHAPTERS", 3)
    h = _login(client, "manage_hal")
    paper_id = _course(client, h, "manage_hal")

    response = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": "extend", "count": 2}, headers=h)

    assert response.status_code == 409
    assert response.json()["detail"] == "课程最多 3 章，现在已有 2 章"


def test_optimize_passes_the_note_and_rewrites_the_chapters(client, monkeypatch):
    seen = {}

    def fake_optimize(goal, plan, note, config):
        seen.update(goal=goal, note=note)
        return _revisions(1, 2, title="优化")

    monkeypatch.setattr("app.api.routes.course_manage.optimize_with_llm", fake_optimize)
    h = _login(client, "manage_ian")
    paper_id = _course(client, h, "manage_ian")

    body = _manage(client, h, paper_id, action="optimize", note="多举生活里的例子")

    assert seen == {"goal": "学 SQL", "note": "多举生活里的例子"}
    assert body["summary"] == "已按你的要求优化全部 2 章"
    chapters = _study(client, h, paper_id)["chapters"]
    assert [chapter["title"] for chapter in chapters] == ["优化1", "优化2"]
    assert [chapter["difficulty"] for chapter in chapters] == [1, 2]  # 优化不改难度


# ---------- 边界 ----------


@pytest.mark.parametrize(
    ("body", "fragment"),
    [
        ({"action": "rename", "goal": "   "}, "新课程名不能为空白"),
        ({"action": "edit", "title": "没有章号"}, "没有说要改哪一章"),
        ({"action": "edit", "chapter_no": 1}, "没有要改的内容"),
        ({"action": "edit", "chapter_no": 1, "title": "  "}, "标题不能为空白"),
        ({"action": "extend"}, "没有说要续写几章"),
        ({"action": "optimize", "note": " "}, "优化要求不能为空白"),
    ],
)
def test_incomplete_requests_are_422_with_a_readable_reason(client, body, fragment):
    h = _login(client, "manage_jay")
    paper_id = _course(client, h, "manage_jay")
    response = client.post(f"/api/v1/papers/{paper_id}/manage", json=body, headers=h)
    assert response.status_code == 422, response.text
    assert fragment in response.json()["detail"]


def test_only_the_course_owner_can_change_it(client):
    a = _login(client, "manage_kim")
    paper_id = _course(client, a, "manage_kim")
    b = _login(client, "manage_leo")
    response = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": "rename", "goal": "偷改"}, headers=b)
    assert response.status_code == 404
    assert _study(client, a, paper_id)["paper_title"] == "定制课程 · 学 SQL"


def test_a_plain_paper_has_no_course_to_manage(client):
    h = _login(client, "manage_mia")
    imported = client.post("/api/v1/papers/import", json=[{
        "title": "普通卷",
        "duration_seconds": 600,
        "questions": [{
            "question": {
                "question_type": "mcq",
                "stem": "1+1=?",
                "options": ["1", "2"],
                "answer": {"option_index": 1},
            },
            "score": 1.0,
        }],
    }], headers=h)
    assert imported.status_code == 201, imported.text
    response = client.post(f"/api/v1/papers/{imported.json()['imported'][0]}/manage", json={"action": "rename", "goal": "改"}, headers=h)
    assert response.status_code == 404


def test_a_course_with_an_open_exam_cannot_be_changed_until_it_is_submitted(client):
    h = _login(client, "manage_ned")
    paper_id = _course(client, h, "manage_ned")
    exam = client.post(f"/api/v1/papers/{paper_id}/exams", json={"mode": "exam"}, headers=h)
    assert exam.status_code == 201, exam.text

    blocked = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": "rename", "goal": "改不动"}, headers=h)

    assert blocked.status_code == 409
    assert "还没交卷" in blocked.json()["detail"]
    assert _study(client, h, paper_id)["paper_title"] == "定制课程 · 学 SQL"

    submitted = client.post(f"/api/v1/exams/{exam.json()['exam_id']}/submit", json={}, headers=h)
    assert submitted.status_code == 200, submitted.text
    assert _manage(client, h, paper_id, action="rename", goal="交卷之后可以改")["summary"] == "课程已改名为「交卷之后可以改」"


def test_an_exam_whose_time_ran_out_does_not_block_the_change(client):
    h = _login(client, "manage_oak")
    paper_id = _course(client, h, "manage_oak")
    exam = client.post(f"/api/v1/papers/{paper_id}/exams", json={"mode": "exam"}, headers=h)
    exam_id = exam.json()["exam_id"]

    async def expire():
        from app.db.orm import ExamSessionRow

        async with client.app.state.sessionmaker() as session:
            row = await session.get(ExamSessionRow, exam_id)
            row.end_at = row.end_at.replace(year=2000)  # 截止时间早就过了，只是还没人来触发翻转
            await session.commit()

    client.portal.call(expire)

    assert _manage(client, h, paper_id, action="rename", goal="超时的考试不挡路")["action"] == "rename"


def test_changing_a_course_drops_its_cached_lecture(client):
    h = _login(client, "manage_pam")
    paper_id = _course(client, h, "manage_pam")
    cache = LectureCache()
    cache.put((paper_id, "model-a"), {"paper_id": paper_id})
    cache.put((paper_id, "model-b"), {"paper_id": paper_id})
    cache.put(("another-paper", "model-a"), {"paper_id": "another-paper"})
    client.app.state.lecture_cache = cache

    _manage(client, h, paper_id, action="rename", goal="讲稿要重取")

    assert len(cache) == 1
    assert cache.get(("another-paper", "model-a")) is not None
    assert cache.get((paper_id, "model-a")) is None


def test_a_change_based_on_a_course_someone_else_just_changed_is_refused(client, monkeypatch):
    """LLM 改稿的几十秒里这门课又被改了一次：对着旧内容改出来的稿子不落库。"""
    h = _login(client, "manage_quinn")
    paper_id = _course(client, h, "manage_quinn")
    # 认「最新生成的那份」草稿，不取「列表第 0 个」：管理员看得到所有人的草稿，
    # 在共享库（AIOS_PG_TEST_URL）上第 0 个可能是别的测试留下的
    draft_id = max(
        (
            draft
            for draft in client.get("/api/v1/courses/generation-drafts", headers=h).json()
            if draft["goal"] == "学 SQL"
        ),
        key=lambda draft: draft["created_at"],
    )["id"]

    def deepen_while_another_request_races(goal, plan, config):
        from app.db.orm import CourseGenerationDraftRow

        async def edit_behind_our_back():
            async with client.app.state.sessionmaker() as session:
                row = await session.get(CourseGenerationDraftRow, draft_id)
                changed = dict(row.plan)
                changed["outline"] = [dict(chapter) for chapter in changed["outline"]]
                changed["outline"][0]["title"] = "被另一个请求先改了"
                row.plan = changed
                await session.commit()

        client.portal.call(edit_behind_our_back)
        return _revisions(1, 2)

    monkeypatch.setattr("app.api.routes.course_manage.deepen_with_llm", deepen_while_another_request_races)

    response = client.post(f"/api/v1/papers/{paper_id}/manage", json={"action": "deepen"}, headers=h)

    assert response.status_code == 409
    assert "刚被改动过" in response.json()["detail"]
    # 先到的那个改动留下，后到的这份改稿整单作废
    chapters = _study(client, h, paper_id)["chapters"]
    assert [chapter["title"] for chapter in chapters] == ["被另一个请求先改了", "WHERE 条件过滤"]
    assert [chapter["difficulty"] for chapter in chapters] == [1, 2]


def test_the_change_is_recorded_in_the_generation_note(client):
    h = _login(client, "manage_rose")
    paper_id = _course(client, h, "manage_rose")
    _manage(client, h, paper_id, action="edit", chapter_no=1, title="查询入门")
    _manage(client, h, paper_id, action="rename", goal="学会查询")

    drafts = client.get("/api/v1/courses/generation-drafts", headers=h).json()
    note = next(draft for draft in drafts if draft["goal"] == "学会查询")["generation_note"]
    assert "手改第 1 章" in note
    assert note.endswith("改名")


def test_the_longest_inputs_the_endpoint_accepts_fit_their_columns(client, monkeypatch):
    """接口允许的最长输入都落得了库：课程名 512、手改目标 / 练习各 600、
    改稿解析器的上限（标题 120、目标 300、练习 600、评分要点 4 × 120）、改动痕迹 512。

    PostgreSQL 按列宽拒绝超长值，SQLite 不会——这条在 AIOS_PG_TEST_URL 指向真库时才算验到。
    """
    h = _login(client, "manage_long")
    paper_id = _course(client, h, "manage_long")
    goal, stem = "学" * 512, "练" * 600
    _manage(client, h, paper_id, action="rename", goal=goal)
    _manage(
        client, h, paper_id, action="edit", chapter_no=1, title="题" * 120, objectives="目" * 600, assessment_stem=stem
    )
    monkeypatch.setattr(
        "app.api.routes.course_manage.deepen_with_llm",
        lambda goal, plan, config: [
            {
                "chapter_no": chapter["chapter_no"],
                "title": "标" * 120,
                "objectives": "目" * 300,
                "assessment": "练" * 600,
                "rubric": ["点" * 120] * 4,
            }
            for chapter in plan["outline"]
        ],
    )
    _manage(client, h, paper_id, action="deepen")

    questions = _questions(client, paper_id)
    assert [len(row[2]) for row in questions] == [600, 600]
    assert [len(row[5]["rubric_points"]) for row in questions] == [4, 4]
    assert all(len(row[5]["rubric_points"][0]) == 120 for row in questions)
    paper = _paper_row(client, h, paper_id)
    assert paper["subtitle"] == f"目标：{goal}"[:200]
    assert len(paper["title"]) <= 256
    drafts = client.get("/api/v1/courses/generation-drafts", headers=h).json()
    note = next(draft for draft in drafts if draft["goal"] == goal)["generation_note"]
    assert note.endswith("加深一级") and len(note) <= 512
