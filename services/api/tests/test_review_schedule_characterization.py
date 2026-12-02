"""独立复核 2026-12（迭代 2）：FSRS 封装的特征化测试——钉住当前实际行为，不改调度语义。

`next_review_fsrs` 使用 py-fsrs 的 `Scheduler()` 全默认（DEFAULT_PARAMETERS、期望保留率 0.9、
最大间隔 36500 天、学习步 1 分钟/10 分钟、enable_fuzzing=True）。既有测试只断言「间隔 ≥1 且
单调增长」，因此以下事实此前没有任何测试钉住：

- Again / Hard / Good 的首轮固定为 1 天——那是把 FSRS 的日内学习步（1 分钟 / 5.5 分钟 /
  10 分钟）向下取整到 1 天的结果，不是 FSRS 的多日排期；Easy 跳过学习步，首轮即约 8–9 天；
- 排期带随机扰动（fuzz）：同一输入在不同随机种子下得到不同间隔——「复习数据可重算」
  目前不成立；
- 信心被映射成 FSRS 评分：满信心 → Easy，三轮即数百天；低信心答对 → Hard，恒为 1 天。

本文件只记录现状；调整其中任何一条都应是有意识的产品决策（届时同步更新本文件）。
"""
from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

import pytest
from fsrs import Scheduler

from app.domain.review_schedule import (
    FSRS_ALGORITHM_VERSION,
    ReviewOutcome,
    _rating_from_outcome,
    next_review_fsrs,
)

GOOD = ReviewOutcome(correct=True, confidence=3)  # → Good
HARD = ReviewOutcome(correct=True, confidence=1)  # → Hard（答对但信心 ≤2）
EASY = ReviewOutcome(correct=True, confidence=5)  # → Easy（答对且信心满格）
AGAIN = ReviewOutcome(correct=False, confidence=3)  # → Again
FIXED_NOW = datetime(2026, 12, 2, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _isolated_global_random_state():
    """py-fsrs 的 fuzz 用标准库全局 random；测试内播种，结束后恢复全局状态。"""
    state = random.getstate()
    try:
        yield
    finally:
        random.setstate(state)


def _intervals(outcome: ReviewOutcome, count: int, seed: int) -> list[int]:
    random.seed(seed)
    memory_state = None
    now = FIXED_NOW
    intervals: list[int] = []
    for _ in range(count):
        result = next_review_fsrs(memory_state, outcome, now=now)
        assert result.memory_state is not None
        memory_state = result.memory_state
        intervals.append(result.due_in_days)
        now += timedelta(days=max(result.due_in_days, 0))
    return intervals


def test_wrapper_relies_on_library_default_scheduler_settings() -> None:
    """封装没有覆盖任何调度参数——库默认是什么，产品行为就是什么。"""
    scheduler = Scheduler()
    assert scheduler.desired_retention == 0.9
    assert scheduler.maximum_interval == 36500
    assert scheduler.enable_fuzzing is True
    assert len(tuple(scheduler.parameters)) == 21  # FSRS-6 参数个数
    assert scheduler.learning_steps == (timedelta(minutes=1), timedelta(minutes=10))


@pytest.mark.parametrize("outcome", [GOOD, HARD, AGAIN], ids=["Good", "Hard", "Again"])
def test_first_review_of_non_easy_rating_is_one_day(outcome: ReviewOutcome) -> None:
    """Again/Hard/Good 的首轮是日内学习步（1 分钟 / 5.5 分钟 / 10 分钟）——被向下取整成 1 天。"""
    result = next_review_fsrs(None, outcome, now=FIXED_NOW)
    assert result.due_in_days == 1
    assert result.algorithm_version == FSRS_ALGORITHM_VERSION
    assert result.memory_state is not None


def test_easy_rating_skips_learning_steps_and_jumps_to_about_nine_days() -> None:
    """Easy：信心满格的首个答对直接结业，首轮即约 8–9 天（库内初始稳定度 8.296）。"""
    intervals = _intervals(EASY, count=3, seed=1010)
    assert 7 <= intervals[0] <= 10
    assert 60 <= intervals[1] <= 90  # 第二轮即两个月以上
    assert intervals[2] >= 200  # 第三轮数百天


def test_confidence_is_mapped_onto_fsrs_rating() -> None:
    """信心 → 评分：≤2 Hard、3–4 Good、≥5 Easy、答错 Again（评分语义本是回忆困难度）。"""
    assert _rating_from_outcome(HARD) == 2
    assert _rating_from_outcome(GOOD) == 3
    assert _rating_from_outcome(ReviewOutcome(correct=True, confidence=4)) == 3
    assert _rating_from_outcome(EASY) == 4
    assert _rating_from_outcome(AGAIN) == 1


def test_wrong_answer_returns_to_one_day_from_any_state() -> None:
    random.seed(1010)
    built = next_review_fsrs(None, GOOD, now=FIXED_NOW).memory_state
    failed = next_review_fsrs(built, AGAIN, now=FIXED_NOW)
    assert failed.due_in_days == 1
    assert failed.memory_state is not None  # 记忆状态仍在演化，不是清空


def test_low_confidence_correct_answer_never_grows_beyond_one_day() -> None:
    """Hard 是「答对但记得很吃力」——信心 ≤2 的正确作答恒为 1 天。"""
    assert _intervals(HARD, count=4, seed=1010) == [1, 1, 1, 1]


def test_fuzzing_makes_the_same_input_non_reproducible() -> None:
    """同一作答序列在不同随机种子下排期不同——fuzz 默认开启，「可重算」目前不成立。"""
    first = _intervals(GOOD, count=5, seed=1010)
    second = _intervals(GOOD, count=5, seed=2020)
    assert first[0] == second[0] == 1
    assert first[1:] != second[1:]
    # 扰动只改变幅度，不改变量级：第二次复习 5–10 天、第三次 20–45 天
    for intervals in (first, second):
        assert 5 <= intervals[1] <= 10
        assert 20 <= intervals[2] <= 45


def test_ungraded_outcome_schedules_nothing_and_keeps_no_memory() -> None:
    result = next_review_fsrs(None, ReviewOutcome(correct=None), now=FIXED_NOW)
    assert (result.due_in_days, result.memory_state) == (0, None)
