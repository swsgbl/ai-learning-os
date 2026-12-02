"""M16-001 Sprint 状态机域层测试（升级方案 Phase 1 验收）。

覆盖：全主线合法转换、全部非法转换（跳段/回退/未知阶段）拒绝、
同状态幂等 no-op、暂停/恢复前置校验、重计划阶段边界、时间窗口判断。
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import FrozenInstanceError

import pytest

from app.domain.sprint_state import (
    ALLOWED_TRANSITIONS,
    PAUSABLE_PHASES,
    SPRINT_PHASES,
    SprintWindow,
    advance,
    can_advance,
    check_pausable,
    check_replannable,
    check_resumable,
)


def test_sprint_phase_chain_is_linear() -> None:
    """主线必须是一条单向链（方案 §4），无分叉无环。"""
    assert SPRINT_PHASES[0] == "created"
    assert SPRINT_PHASES[-1] == "follow_up"
    for index, phase in enumerate(SPRINT_PHASES[:-1]):
        # 每个非终态的合法目标恰是链上的下一个
        assert ALLOWED_TRANSITIONS[phase] == frozenset({SPRINT_PHASES[index + 1]}), phase
    assert ALLOWED_TRANSITIONS["follow_up"] == frozenset()


def test_advance_full_chain() -> None:
    current = "created"
    for target in SPRINT_PHASES[1:]:
        current = advance(current, target)
    assert current == "follow_up"


def test_advance_idempotent_same_phase() -> None:
    assert advance("learning", "learning") == "learning"


def test_advance_rejects_all_illegal_pairs() -> None:
    """穷举 (current, target) 全组合：非法对必须抛 IllegalSprintTransition。"""
    from app.domain.sprint_state import IllegalSprintTransition

    total_illegal = 0
    for current in SPRINT_PHASES:
        for target in SPRINT_PHASES:
            legal = target == current or target in ALLOWED_TRANSITIONS[current]
            if legal:
                assert can_advance(current, target)
                continue
            total_illegal += 1
            assert not can_advance(current, target)
            with pytest.raises(IllegalSprintTransition):
                advance(current, target)
    # 全非法对数量 = 全组合 - 合法对（主线 10 步相邻 + 幂等 11 态）
    assert total_illegal == len(SPRINT_PHASES) ** 2 - (len(SPRINT_PHASES) - 1) - len(SPRINT_PHASES)


def test_advance_rejects_unknown_phase() -> None:
    from app.domain.sprint_state import IllegalSprintTransition

    with pytest.raises(IllegalSprintTransition):
        advance("created", "mastered")  # 未知阶段名（掌握度是概念状态不是 Sprint 阶段）
    with pytest.raises(IllegalSprintTransition):
        advance("unknown", "created")


def test_pause_resume_rules() -> None:
    from app.domain.sprint_state import IllegalSprintTransition

    # created/follow_up 不可暂停；进行中阶段可暂停
    with pytest.raises(IllegalSprintTransition):
        check_pausable("created", paused=False)
    with pytest.raises(IllegalSprintTransition):
        check_pausable("follow_up", paused=False)
    for phase in PAUSABLE_PHASES:
        check_pausable(phase, paused=False)  # 全部合法
    # 已暂停状态下重复 pause 幂等合法
    check_pausable("learning", paused=True)
    # 未暂停不可恢复
    with pytest.raises(IllegalSprintTransition):
        check_resumable("learning", paused=False)
    check_resumable("learning", paused=True)


def test_replannable_phases() -> None:
    from app.domain.sprint_state import IllegalSprintTransition

    # 计划确认前可修改范围；进入学习后必须新开 Sprint
    for phase in ("contract_confirmed", "baseline_assessment", "concept_map_review", "plan_confirmed"):
        check_replannable(phase)
    for phase in ("created", "learning", "targeted_practice", "transfer_check", "posttest", "report", "follow_up"):
        with pytest.raises(IllegalSprintTransition):
            check_replannable(phase)


def test_sprint_window_expiry() -> None:
    window = SprintWindow(started_at=1000.0, budget_hours=48.0)
    assert not window.is_expired(1000.0 + 47 * 3600)
    assert window.is_expired(1000.0 + 48 * 3600 + 1)


# ------------------------------------------------ 独立复核 2026-12：变异存活者反推的边界
# 以下用例由 services/api/scripts/mutation_probe.py 的存活变异体反推。既有用例只在
# 「变异前后结果相同」的区域断言（未知目标阶段与非法转换抛同一个异常类、窗口判定只
# 探测接近到期的时间点），因此删掉防御分支或把 `now - started_at` 改成 `+` 仍能通过。


@pytest.mark.parametrize(
    ("current", "target"),
    [("learning", "mastered"), ("mastered", "learning"), ("", "")],
)
def test_can_advance_rejects_unknown_phase_without_raising(current: str, target: str) -> None:
    """can_advance 是查询函数：未知阶段名一律返回 False（不抛 KeyError、不返回 None）。"""
    assert can_advance(current, target) is False


def test_advance_distinguishes_unknown_target_from_illegal_transition() -> None:
    """目标阶段未知是独立的拒绝理由（错误信息可区分），不能与「非法转换」混为一谈。"""
    from app.domain.sprint_state import IllegalSprintTransition

    with pytest.raises(IllegalSprintTransition, match="未知目标阶段"):
        advance("learning", "mastered")


@pytest.mark.parametrize(
    "check",
    [
        lambda phase: check_pausable(phase, paused=False),
        lambda phase: check_resumable(phase, paused=True),
        check_replannable,
    ],
    ids=["pausable", "resumable", "replannable"],
)
def test_precondition_checks_reject_unknown_phase(check: Callable[[str], None]) -> None:
    """三个前置校验对未知阶段都先报「未知阶段」——不落到阶段集合判定。"""
    from app.domain.sprint_state import IllegalSprintTransition

    with pytest.raises(IllegalSprintTransition, match="未知阶段"):
        check("mastered")


def test_check_pausable_is_idempotent_while_paused_for_unpausable_phase() -> None:
    """已暂停状态下重复 pause 幂等——即使该阶段本身不可暂停（created/follow_up）。"""
    check_pausable("created", paused=True)
    check_pausable("follow_up", paused=True)


def test_sprint_window_not_expired_at_start_and_exactly_at_budget() -> None:
    """窗口判定是「严格超过预算才算到期」：起始时刻与恰好 48h 都未到期。"""
    window = SprintWindow(started_at=1000.0, budget_hours=48.0)
    assert window.is_expired(1000.0) is False
    assert window.is_expired(1000.0 + 48 * 3600) is False


def test_sprint_window_is_frozen_and_slotted() -> None:
    """窗口是值对象：不可变、无 __dict__（预算不能被静默改写）。"""
    window = SprintWindow(started_at=0.0, budget_hours=48.0)
    assert not hasattr(window, "__dict__")
    with pytest.raises(FrozenInstanceError):
        window.budget_hours = 999.0
