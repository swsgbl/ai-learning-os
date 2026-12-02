"""M16-005 间隔复习调度域层测试（升级方案 Phase 6 验收）。

覆盖：初始队列模板；表现调整（独立对/高信心跳档/提示对不长档/错回短档/
未判分保持）；复习状态机（presented≠attempted≠completed；未判分不
completed）；非法转换拒绝。
"""
from __future__ import annotations

import random
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta

import pytest

from app.domain.review_schedule import (
    DEFAULT_INTERVALS_DAYS,
    ReviewOutcome,
    ReviewScheduleError,
    _rating_from_outcome,
    initial_schedule,
    next_interval_days,
    next_review_fsrs,
    review_status_transition,
)


def test_initial_schedule_template() -> None:
    now = datetime(2026, 10, 22, tzinfo=UTC)
    queue = initial_schedule(["c1", "c2"], now)
    assert [c for c, _ in queue] == ["c1", "c2"]
    assert all(due == now + timedelta(days=1) for _, due in queue)


def test_first_round_independent_correct_advances() -> None:
    review = next_interval_days(None, ReviewOutcome(correct=True, confidence=3))
    assert review.due_in_days >= 1
    assert "独立答对" in review.note


def test_high_confidence_advances_faster() -> None:
    steady = next_interval_days(7, ReviewOutcome(correct=True, confidence=3))
    confident = next_interval_days(7, ReviewOutcome(correct=True, confidence=5))
    assert confident.due_in_days > steady.due_in_days


def test_hinted_correct_does_not_extend() -> None:
    review = next_interval_days(7, ReviewOutcome(correct=True, independent=False))
    assert review.due_in_days == 7


def test_failure_resets_to_shortest() -> None:
    review = next_interval_days(30, ReviewOutcome(correct=False))
    assert review.due_in_days == 1


def test_ungraded_holds_interval() -> None:
    review = next_interval_days(7, ReviewOutcome(correct=None))
    assert review.due_in_days == 7
    assert "未判分" in review.note


def test_interval_grows_monotonically_from_template() -> None:
    """模板档是默认起点；表现调整产生连续增长值（7 → ~9 → ~12 → …）。"""
    step1 = next_interval_days(7, ReviewOutcome(correct=True, confidence=3))
    step2 = next_interval_days(step1.due_in_days, ReviewOutcome(correct=True, confidence=3))
    assert step1.due_in_days > 7
    assert step2.due_in_days > step1.due_in_days


def test_review_status_machine_honest_boundaries() -> None:
    """scheduled 不能直接 completed——必须经 presented/attempted。"""
    assert review_status_transition("scheduled", "presented") == "presented"
    assert review_status_transition("presented", "attempted") == "attempted"
    assert review_status_transition("attempted", "completed") == "completed"
    with pytest.raises(ReviewScheduleError):
        review_status_transition("scheduled", "attempted")  # 未展示不能作答
    with pytest.raises(ReviewScheduleError):
        review_status_transition("scheduled", "completed")
    with pytest.raises(ReviewScheduleError):
        review_status_transition("presented", "completed")  # 未作答不能完成
    # completed 后可重看（下一轮新记录）
    assert review_status_transition("completed", "presented") == "presented"
    with pytest.raises(ReviewScheduleError):
        review_status_transition("weird", "presented")


# ---------------------------------------------------------------- M17-003 FSRS 调度器


def test_fsrs_rating_mapping() -> None:
    from app.domain.review_schedule import _rating_from_outcome

    assert _rating_from_outcome(ReviewOutcome(correct=False)) == 1  # Again
    assert _rating_from_outcome(ReviewOutcome(correct=True, confidence=2)) == 2  # Hard
    assert _rating_from_outcome(ReviewOutcome(correct=True, confidence=3)) == 3  # Good
    assert _rating_from_outcome(ReviewOutcome(correct=True, confidence=5)) == 4  # Easy
    assert _rating_from_outcome(ReviewOutcome(correct=None)) == 1


def test_fsrs_memory_state_evolves_across_reviews() -> None:
    from app.domain.review_schedule import (
        FSRS_ALGORITHM_VERSION,
        next_review_fsrs,
    )

    first = next_review_fsrs(None, ReviewOutcome(correct=True, confidence=3))
    assert first.algorithm_version == FSRS_ALGORITHM_VERSION
    assert first.memory_state is not None and first.due_in_days >= 1
    # 高信心二轮：stability 演化（间隔增长）——记忆状态跨轮追踪是 FSRS 核心
    second = next_review_fsrs(first.memory_state, ReviewOutcome(correct=True, confidence=5))
    assert second.due_in_days > first.due_in_days
    assert second.memory_state is not None
    assert second.memory_state != first.memory_state


def test_fsrs_failure_resets_interval_but_keeps_state() -> None:
    from app.domain.review_schedule import next_review_fsrs

    first = next_review_fsrs(None, ReviewOutcome(correct=True, confidence=4))
    failed = next_review_fsrs(first.memory_state, ReviewOutcome(correct=False))
    assert failed.due_in_days == 1  # 答错回最短（Again）
    assert failed.memory_state is not None  # 状态仍在演化（difficulty 上升）


def test_fsrs_ungraded_schedules_nothing() -> None:
    from app.domain.review_schedule import next_review_fsrs

    result = next_review_fsrs(None, ReviewOutcome(correct=None))
    assert result.due_in_days == 0
    assert result.memory_state is None
    assert "未判分" in result.note


# ------------------------------------------------ 独立复核 2026-12（迭代 2）：变异存活者反推的边界


def test_default_intervals_template_pinned() -> None:
    """导出的模板档常量即 Phase 6 规格：恰为 1/3/7/14/30 天。"""
    assert DEFAULT_INTERVALS_DAYS == (1, 3, 7, 14, 30)


def test_review_dataclasses_frozen_and_slotted() -> None:
    """ReviewOutcome / NextReview 不可变（frozen）且无实例 __dict__（slots）。"""
    outcome = ReviewOutcome(correct=True, confidence=3)
    review = next_interval_days(7, outcome)
    assert not hasattr(outcome, "__dict__")
    assert not hasattr(review, "__dict__")
    with pytest.raises(FrozenInstanceError):
        outcome.correct = False
    with pytest.raises(FrozenInstanceError):
        review.due_in_days = 1


def test_confidence_four_counts_as_high_confidence() -> None:
    """高信心边界含 4：7 天 × 1.6 = 11.2 → 11 天跳档（1.3 系数只给 9 天）。"""
    review = next_interval_days(7, ReviewOutcome(correct=True, confidence=4))
    assert review.due_in_days == 11
    assert "高信心跳档" in review.note


def test_fsrs_default_confidence_maps_to_good_rating() -> None:
    """答对但未给信心 → 默认按 Good（rating 3）分档，而非 Easy（4）。"""
    assert _rating_from_outcome(ReviewOutcome(correct=True)) == 3


def test_first_round_independent_correct_exact_intervals() -> None:
    """首轮独立答对精确档：base 取最短档 1 天（非第 2 档 3 天）。

    中信心 1×1.3 → 1 天；高信心 1×1.6 → 2 天；下限 max(1, …) 不抬升结果。
    """
    steady = next_interval_days(None, ReviewOutcome(correct=True, confidence=3))
    confident = next_interval_days(None, ReviewOutcome(correct=True, confidence=5))
    assert steady.due_in_days == 1
    assert confident.due_in_days == 2


def test_first_round_ungraded_and_hinted_start_at_shortest() -> None:
    """无先前间隔时，未判分 / 提示下答对都落最短档 1 天（非 3 天档）。"""
    ungraded = next_interval_days(None, ReviewOutcome(correct=None))
    hinted = next_interval_days(None, ReviewOutcome(correct=True, independent=False))
    assert ungraded.due_in_days == 1
    assert hinted.due_in_days == 1


def test_fsrs_note_reports_persisted_memory_state_values() -> None:
    """note 中的 stability/difficulty 与持久化 memory_state 一致（非占位 0）。"""
    random.seed(3)
    result = next_review_fsrs(None, ReviewOutcome(correct=True, confidence=3))
    assert result.memory_state is not None
    assert f"stability={result.memory_state['stability']:.2f}" in result.note
    assert f"difficulty={result.memory_state['difficulty']:.2f}" in result.note


def test_fsrs_uses_last_review_at_as_review_datetime() -> None:
    """显式 last_review_at 必须作为复习时点（due = 复习时点 + 间隔）。

    5 天前复习、now 定在 35 天后：due 相对复习时点推算 → 相对 now 已过期
    → max(1, round(负值)) = 1 天。复习时点若被偷换成 now，间隔会变成多天。
    """
    t0 = datetime(2026, 11, 1, tzinfo=UTC)
    random.seed(7)
    first = next_review_fsrs(None, ReviewOutcome(correct=True, confidence=3), now=t0)
    assert first.memory_state is not None
    random.seed(7)
    on_time = next_review_fsrs(
        first.memory_state,
        ReviewOutcome(correct=True, confidence=3),
        last_review_at=t0 + timedelta(days=5),
        now=t0 + timedelta(days=35),
    )
    assert on_time.due_in_days == 1


def test_fsrs_interval_conversion_exact_half_day_boundary() -> None:
    """秒→天换算精确边界：due 距 now 恰 1.5 天（129600 s）→ round(1.5) = 2 天。

    换算分母若偏离整 86400，1.5 天会被舍入成 1 天——用精确半日边界固定常数。
    """
    t0 = datetime(2026, 11, 1, tzinfo=UTC)
    review_at = t0 + timedelta(days=5)
    random.seed(11)
    first = next_review_fsrs(None, ReviewOutcome(correct=True, confidence=3), now=t0)
    assert first.memory_state is not None
    random.seed(11)
    probe = next_review_fsrs(
        first.memory_state,
        ReviewOutcome(correct=True, confidence=3),
        last_review_at=review_at,
        now=review_at,
    )
    due = datetime.fromisoformat(probe.memory_state["due"])
    random.seed(11)
    boundary = next_review_fsrs(
        first.memory_state,
        ReviewOutcome(correct=True, confidence=3),
        last_review_at=review_at,
        now=due - timedelta(seconds=129600),
    )
    assert boundary.due_in_days == 2
