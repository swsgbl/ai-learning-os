"""M16-002 掌握度证据状态机域层测试（升级方案 Phase 2 验收）。

覆盖：无证据 unknown；提示/未判分 → emerging；独立正确过半 → practicing；
多证据多上下文 → provisional；+延迟/迁移 → mastered；复测失败 → at_risk；
幂等重算；高信心错误信号；confidence 边界拒绝。
"""
from __future__ import annotations

from dataclasses import FrozenInstanceError

import pytest

from app.domain.mastery import (
    AttemptEvidence,
    MasteryRuleError,
    derive_mastery,
    is_high_confidence_error,
)


def _e(
    attempt: str = "a1",
    correct: bool | None = True,
    concept: str = "c_sql_select",
    **kw: object,
) -> AttemptEvidence:
    return AttemptEvidence(attempt_id=attempt, concept_id=concept, correct=correct, **kw)  # type: ignore[arg-type]


def test_no_evidence_is_unknown() -> None:
    outcome = derive_mastery([])
    assert outcome.state == "unknown"
    assert outcome.evidence_count == 0


def test_hint_or_ungraded_only_is_emerging() -> None:
    evidence = [
        _e("a1", correct=None),  # 未判分（三态——不折算为对/错）
        _e("a2", correct=True, hints_used=2, independent=False),  # 提示下答对
        _e("a3", correct=False, hints_used=1, independent=False),
    ]
    assert derive_mastery(evidence).state == "emerging"


def test_solo_independent_correct_is_practicing() -> None:
    evidence = [
        _e("a1", correct=True, context="mcq:baseline"),
        _e("a2", correct=False, context="mcq:baseline"),
        _e("a3", correct=True, context="mcq:baseline"),
    ]
    outcome = derive_mastery(evidence)
    assert outcome.state == "practicing"  # 2/3 独立正确过半，但单上下文证据不足


def test_multi_context_independent_is_provisional_not_mastered() -> None:
    """方案验收：同一题型反复答对不能直接 mastered——需多上下文+延迟/迁移。"""
    same_context = [_e(f"a{i}", correct=True, context="mcq:practice") for i in range(5)]
    outcome = derive_mastery(same_context)
    assert outcome.state == "practicing"  # 单上下文再多也不到 provisional

    multi_context = [
        _e("a1", correct=True, context="mcq:baseline"),
        _e("a2", correct=True, context="essay:practice"),
        _e("a3", correct=True, context="apply:posttest"),
    ]
    outcome = derive_mastery(multi_context)
    assert outcome.state == "provisional"  # 3 独立正确 + 3 上下文，但无延迟/迁移
    assert outcome.delayed_or_transfer_correct == 0


def test_delayed_or_transfer_evidence_upgrades_to_mastered() -> None:
    evidence = [
        _e("a1", correct=True, context="mcq:baseline"),
        _e("a2", correct=True, context="essay:practice"),
        _e("a3", correct=True, context="apply:posttest"),
        _e("a4", correct=True, delayed=True, context="mcq:delayed"),
    ]
    outcome = derive_mastery(evidence)
    assert outcome.state == "mastered"
    assert outcome.delayed_or_transfer_correct == 1


def test_failed_delayed_retest_downgrades_to_at_risk() -> None:
    """mastered 后延迟复测失败 → at_risk（复测失败是有意义的降级）。"""
    built_up = [
        _e("a1", correct=True, context="mcq:baseline"),
        _e("a2", correct=True, context="essay:practice"),
        _e("a3", correct=True, context="apply:posttest"),
        _e("a4", correct=True, delayed=True, context="mcq:delayed"),
    ]
    assert derive_mastery(built_up).state == "mastered"
    failed_retest = built_up + [_e("a5", correct=False, delayed=True, context="mcq:delayed")]
    outcome = derive_mastery(failed_retest)
    assert outcome.state == "at_risk"


def test_early_failure_then_later_pass_stays_mastered() -> None:
    """时间序敏感：延迟失败发生在通过**之前**不降级（列表序=时间序）。"""
    evidence = [
        _e("a1", correct=True, context="mcq:baseline"),
        _e("a2", correct=True, context="essay:practice"),
        _e("a3", correct=True, context="apply:posttest"),
        _e("a4", correct=False, delayed=True, context="mcq:delayed"),  # 先失败
        _e("a5", correct=True, delayed=True, context="mcq:delayed"),  # 后通过
    ]
    assert derive_mastery(evidence).state == "mastered"


def test_derive_is_deterministic_idempotent() -> None:
    evidence = [
        _e("a1", correct=True, context="mcq:baseline"),
        _e("a2", correct=False, confidence=5, context="essay:practice"),
    ]
    first = derive_mastery(evidence)
    second = derive_mastery(list(evidence))
    assert first == second  # 可重算：同一证据恒同一输出


def test_high_confidence_error_signal() -> None:
    assert is_high_confidence_error(_e("a1", correct=False, confidence=4))
    assert is_high_confidence_error(_e("a1", correct=False, confidence=5))
    assert not is_high_confidence_error(_e("a1", correct=False, confidence=3))
    assert not is_high_confidence_error(_e("a1", correct=True, confidence=5))  # 答对不算
    assert not is_high_confidence_error(_e("a1", correct=False))  # 无信心值
    outcome = derive_mastery([_e("a1", correct=False, confidence=5)])
    assert outcome.high_confidence_errors == 1


def test_confidence_out_of_range_rejected() -> None:
    with pytest.raises(MasteryRuleError):
        _e("a1", confidence=0)
    with pytest.raises(MasteryRuleError):
        _e("a1", confidence=6)


def test_non_independent_correct_does_not_count_toward_provisional() -> None:
    """提示下答对不算独立证据（方案：提示作答与独立作答区分）。"""
    evidence = [
        _e("a1", correct=True, hints_used=2, independent=False, context="mcq:baseline"),
        _e("a2", correct=True, hints_used=1, independent=False, context="essay:practice"),
        _e("a3", correct=True, hints_used=3, independent=False, context="apply:posttest"),
        _e("a4", correct=True, delayed=True, independent=False),
    ]
    outcome = derive_mastery(evidence)
    assert outcome.independent_correct == 0
    assert outcome.state == "emerging"


# ------------------------------------------------ 独立复核 2026-12：变异存活者反推的边界
# 以下用例由 services/api/scripts/mutation_probe.py 的存活变异体反推：阈值边界（上下文数 2、
# 独立正确 3、正确率 50%）、值对象不变量、at_risk 的独立性条件、缺省字段与空结果统计
# 字段此前均未被断言。


def test_exactly_two_contexts_reaches_provisional_and_two_correct_do_not() -> None:
    """上下文数阈值恰为 2、独立正确条数阈值恰为 3（闭区间下界）。"""
    two_correct = [_e("a1", context="mcq:practice"), _e("a2", context="essay:practice")]
    assert derive_mastery(two_correct).state == "practicing"
    three_correct = two_correct + [_e("a3", context="mcq:practice")]
    outcome = derive_mastery(three_correct)
    assert outcome.state == "provisional"
    assert outcome.distinct_contexts == 2


def test_practicing_rate_threshold_is_exactly_half() -> None:
    """practicing 的正确率门槛恰为 50%（含）：1 对 1 错 → practicing；1 对 2 错 → emerging。"""
    assert derive_mastery([_e("a1"), _e("a2", correct=False)]).state == "practicing"
    assert derive_mastery([_e("a1"), _e("a2", correct=False), _e("a3", correct=False)]).state == "emerging"


def test_single_independent_correct_attempt_is_practicing() -> None:
    """单条独立正确作答即 practicing（门槛下界 max(1, …)）。"""
    assert derive_mastery([_e("a1")]).state == "practicing"


def test_hinted_delayed_failure_does_not_trigger_at_risk() -> None:
    """延迟复测失败必须是独立作答的失败才降级——提示下答错不算。"""
    built_up = [
        _e("a1", context="mcq:baseline"),
        _e("a2", context="essay:practice"),
        _e("a3", context="apply:posttest"),
        _e("a4", delayed=True, context="mcq:delayed"),
    ]
    hinted_failure = built_up + [_e("a5", correct=False, delayed=True, independent=False, hints_used=2)]
    assert derive_mastery(hinted_failure).state == "mastered"


def test_evidence_value_objects_are_frozen_and_slotted() -> None:
    """值对象不可变且带 __slots__：掌握度证据与结论不能被静默改写。"""
    evidence = _e("a1")
    outcome = derive_mastery([evidence])
    for value, field_name, new_value in ((evidence, "correct", False), (outcome, "state", "mastered")):
        assert not hasattr(value, "__dict__")
        with pytest.raises(FrozenInstanceError):
            setattr(value, field_name, new_value)


def test_confidence_scale_lower_bound_is_one() -> None:
    """信心标度是闭区间 [1, 5]：下界 1 合法，0 非法。"""
    assert _e("a1", confidence=1).confidence == 1
    with pytest.raises(MasteryRuleError):
        _e("a1", confidence=0)


def test_attempt_defaults_and_empty_outcome_stats_are_explicit() -> None:
    """缺省字段（提示数 0 / 独立 / 非延迟 / 非迁移）与无证据结果的各统计字段均为显式零值。"""
    evidence = _e("a1")
    assert (evidence.hints_used, evidence.independent, evidence.delayed, evidence.transfer) == (
        0, True, False, False,
    )
    empty = derive_mastery([])
    assert (empty.state, empty.evidence_count, empty.independent_correct, empty.distinct_contexts,
            empty.delayed_or_transfer_correct, empty.high_confidence_errors) == ("unknown", 0, 0, 0, 0, 0)
