"""M15-007 /papers mine / is_course 字段契约：自有卷 mine=true；定制课程 is_course=true。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.core.config import get_settings
from app.db.orm import CourseGenerationDraftRow
from app.main import create_app

SQLITE_URL = "sqlite+aiosqlite:///:memory:"
SECRET = "x" * 32

CALCULUS_DAG = {
    "nodes": [
        {"id": "c_limit", "canonical_name": "极限", "subject": "math", "difficulty": 2,
         "description": "极限描述函数或数列的趋近行为"},
        {"id": "c_deriv", "canonical_name": "导数", "aliases": ["微分"], "subject": "math",
         "difficulty": 3, "description": "导数刻画瞬时变化率"},
        {"id": "c_int", "canonical_name": "积分", "subject": "math", "difficulty": 4,
         "description": "积分是微分的逆运算"},
    ],
    "edges": [
        {"prerequisite_id": "c_limit", "concept_id": "c_deriv"},
        {"prerequisite_id": "c_deriv", "concept_id": "c_int"},
    ],
    "note": "微积分入门图谱",
}


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET", SECRET)
    get_settings.cache_clear()
    with TestClient(create_app(SQLITE_URL)) as c:
        yield c
    get_settings.cache_clear()


def _register_login(client: TestClient, username: str) -> dict:
    client.post("/api/v1/auth/register", json={"username": username, "password": "pass-word-1234"})
    token = client.post("/api/v1/auth/login", json={"username": username, "password": "pass-word-1234"}).json()[
        "access_token"
    ]
    return {"Authorization": f"Bearer {token}"}


def test_papers_mine_flag(client):
    alice = _register_login(client, "mine_alice")
    bob = _register_login(client, "mine_bob")

    # DAG 发布需 admin（M9-04 治理门禁）——测试内经 lifespan portal 直升角色
    # （生产由运维 admin CLI 升角色，同 set_role 通道）
    client.portal.call(client.app.state.users.set_role, "mine_alice", "admin")

    # 公共种子卷 → mine=false，也不是课程
    body = client.get("/api/v1/papers", headers=alice).json()
    assert body, "种子公共卷应存在"
    assert all(p["mine"] is False for p in body)
    assert all(p["is_course"] is False for p in body)

    # Alice 发布 DAG（learner 可发布）→ 生成草稿 → materialize 自有卷
    dag = client.post("/api/v1/concept-dag/versions", json=CALCULUS_DAG, headers=alice)
    assert dag.status_code == 201, dag.text
    draft = client.post(
        "/api/v1/courses/generation-drafts", json={"goal": "我想学导数与积分"}, headers=alice
    )
    assert draft.status_code == 201, draft.text
    draft_id = draft.json()["id"]
    materialized = client.post(
        f"/api/v1/courses/generation-drafts/{draft_id}/materialize", headers=alice
    )
    assert materialized.status_code == 201, materialized.text

    # 对 Alice：自有卷 mine=true；对 Bob：不可见（可见性不变）且全 false
    alice_papers = client.get("/api/v1/papers", headers=alice).json()
    mine_papers = [p for p in alice_papers if p["mine"] is True]
    assert len(mine_papers) == 1
    assert mine_papers[0]["title"].startswith("定制课程")

    bob_papers = client.get("/api/v1/papers", headers=bob).json()
    assert all(p["mine"] is False for p in bob_papers)
    assert mine_papers[0]["id"] not in {p["id"] for p in bob_papers}

    # is_course：由课程草稿生成的卷才是课程（有学习视图与讲稿）；其余（公共卷）都不是
    assert mine_papers[0]["is_course"] is True
    assert [p["id"] for p in alice_papers if p["is_course"] is True] == [mine_papers[0]["id"]]

    # 课程卷的元信息是给人看的，不是导入器的占位值（imported / unknown / 空副标题）
    course = mine_papers[0]
    assert course["subject"] == "定制课程"
    assert course["difficulty"] in {"basic", "core", "advanced"}
    assert course["subtitle"] == "目标：我想学导数与积分"


def test_owned_paper_that_is_not_a_course_is_not_marked_as_course(client):
    """自有卷不全是课程：直接导入的练习卷 mine=true、is_course=false（首页「我的课程」不收它）。"""
    alice = _register_login(client, "import_alice")
    imported = client.post(
        "/api/v1/papers/import",
        json=[
            {
                "title": "我导入的练习卷",
                "duration_seconds": 600,
                "questions": [
                    {
                        "question": {
                            "question_type": "mcq",
                            "stem": "1+1=?",
                            "options": ["1", "2"],
                            "answer": {"option_index": 1},
                            "explanation": "1+1=2",
                            "concept_ids": [],
                            "difficulty": 1,
                        },
                        "score": 5.0,
                    }
                ],
            }
        ],
        headers=alice,
    )
    assert imported.status_code == 201, imported.text

    papers = client.get("/api/v1/papers", headers=alice).json()
    mine_papers = [p for p in papers if p["mine"] is True]

    assert len(mine_papers) == 1
    assert mine_papers[0]["is_course"] is False


def test_course_generated_while_the_link_writeback_was_broken_is_still_recognised(client):
    """回写一度失效：那段时间生成的课程 materialized_paper_id 为空，只有标题这一个线索。

    试卷列表要照样把它标成课程，学习视图也要照样打开（App 首页「我的课程」靠这个标记）。
    """
    alice = _register_login(client, "legacy_alice")
    client.portal.call(client.app.state.users.set_role, "legacy_alice", "admin")
    assert client.post("/api/v1/concept-dag/versions", json=CALCULUS_DAG, headers=alice).status_code == 201
    draft_id = client.post(
        "/api/v1/courses/generation-drafts", json={"goal": "我想学导数与积分"}, headers=alice
    ).json()["id"]
    paper_id = client.post(
        f"/api/v1/courses/generation-drafts/{draft_id}/materialize", headers=alice
    ).json()["paper_id"]

    # 正常路径：materialize 回写了精确关联
    papers = client.get("/api/v1/papers", headers=alice).json()
    assert [p["id"] for p in papers if p["is_course"] is True] == [paper_id]

    async def drop_link():
        async with client.app.state.sessionmaker() as session:
            await session.execute(
                update(CourseGenerationDraftRow)
                .where(CourseGenerationDraftRow.id == draft_id)
                .values(materialized_paper_id=None)
            )
            await session.commit()

    client.portal.call(drop_link)

    papers = client.get("/api/v1/papers", headers=alice).json()
    assert [p["id"] for p in papers if p["is_course"] is True] == [paper_id]
    study = client.get(f"/api/v1/papers/{paper_id}/study", headers=alice)
    assert study.status_code == 200, study.text
    assert study.json()["paper_id"] == paper_id
