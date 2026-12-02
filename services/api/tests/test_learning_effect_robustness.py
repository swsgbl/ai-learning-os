"""独立复核 2026-12 轨道 D：掌握度模拟研究稳健性重算的 CI 门禁。

阈值不事后移动——AUC 门槛沿用 learning_effect_audit.MIN_MODEL_AUC（0.70）。
- 对拍：fair=False 时与审计脚本同 seed 结果逐值一致（重实现可信）；
- 多 seed 门槛：审计设计下 min AUC ≥ 0.70（原门禁只看单个 seed）；
- 构造性声明：审计设计下非掌握者永远拿不到延迟证据——「假阳性 0」是构造产物；
- 已知缺口（strict xfail）：公平设计下 mastered 假阳性 ≤ 5%、规则链排序不劣于
  平凡基线，目前都不成立。规则链重校准后会 XPASS → 失败，迫使显式更新门禁。
"""
from __future__ import annotations

import importlib.util
import random
import statistics
import sys
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "learning_effect_robustness.py"
_spec = importlib.util.spec_from_file_location("learning_effect_robustness", _SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules["learning_effect_robustness"] = mod
_spec.loader.exec_module(mod)

audit = sys.modules["learning_effect_audit"]
AUDITED = mod.SimDesign(mod.AUDITED_THETA, mod.AUDITED_DELAYED_PROB, fair=False)
FAIR = mod.SimDesign(mod.AUDITED_THETA, mod.AUDITED_DELAYED_PROB, fair=True)
KNOWN_GAP = (
    "已知缺口（独立复核 2026-12，见 docs/audit/2026-12-02-independent-verification.md）："
    "规则链重校准后本测试 XPASS → 需显式更新门禁"
)


def test_reimplementation_matches_audited_script_at_same_seed() -> None:
    """重实现可信的前提：审计 seed 下 AUC/敏感度/假阳性与原脚本一致。"""
    mine = mod.classify(mod.simulate(AUDITED, audit.RANDOM_SEED))
    theirs = audit.simulate_learners()
    assert mine.auc == pytest.approx(theirs["auc"], abs=5e-4)
    assert mine.sensitivity == pytest.approx(theirs["sensitivity_mastered"], abs=5e-3)
    assert mine.false_positive_rate == theirs["false_positive_mastered"] == 0.0


def test_auc_by_state_equals_hand_written_mann_whitney() -> None:
    """O(n) 桶实现与审计脚本 O(n²) 手算 AUC 逐值相等（并列记 0.5）。"""
    rng = random.Random(7)
    states = list(mod.MASTERY_STATES)
    learners = [
        mod.Learner(rng.choice(states), rng.random() < 0.3, "learning", False) for _ in range(300)
    ]
    positives = [float(mod.STATE_ORDER[l.judged]) for l in learners if l.true_mastered]
    negatives = [float(mod.STATE_ORDER[l.judged]) for l in learners if not l.true_mastered]
    assert mod.auc_by_state(learners) == audit.auc(positives, negatives)


def test_seed_gate_min_auc_under_audited_design() -> None:
    """多 seed 门槛（预声明阈值不变）：60 个 seed 的 min AUC ≥ 0.70。"""
    runs = mod.run_design(AUDITED, seeds=60)
    assert min(run.auc for run in runs) >= audit.MIN_MODEL_AUC


def test_audited_design_never_offers_delayed_evidence_to_non_mastered() -> None:
    """构造性声明：审计设计里只有真掌握者拿得到延迟证据 → 假阳性恒为 0 是构造产物。"""
    learners = [l for seed in range(30) for l in mod.simulate(AUDITED, seed)]
    assert learners and all(l.true_mastered for l in learners if l.had_delayed_evidence)
    assert mod.classify(learners).false_positives == 0


def test_fair_design_offers_delayed_evidence_to_every_true_state() -> None:
    """公平设计名副其实：每种真实态都有学习者拿到延迟/迁移作答机会。"""
    learners = [l for seed in range(20) for l in mod.simulate(FAIR, seed)]
    for state in mod.TRUE_STATES:
        assert any(l.had_delayed_evidence for l in learners if l.true_state == state), state


def test_grid_sensitivity_runs_over_every_axis_combination(monkeypatch: pytest.MonkeyPatch) -> None:
    """网格覆盖 θ 三轴 × 延迟概率的全部组合，并按最差 min AUC 升序返回。"""
    monkeypatch.setattr(mod, "THETA_GRID", {
        "mastered": (0.7, 0.9), "learning": (0.55, 0.75),
        "unlearned": (0.25,), "delayed_prob": (0.3, 0.6),
    })
    rows = mod.grid_sensitivity(seeds=2)
    assert len(rows) == 8
    assert [row["auc_min"] for row in rows] == sorted(row["auc_min"] for row in rows)
    assert all(0.0 <= row["auc_min"] <= 1.0 for row in rows)


@pytest.mark.xfail(strict=True, reason=KNOWN_GAP)
def test_fair_design_false_positive_within_five_percent() -> None:
    """想要成立的性质：延迟/迁移机会人人均等时，mastered 假阳性 ≤ 5%。"""
    runs = mod.run_design(FAIR, seeds=40)
    assert statistics.mean(run.false_positive_rate for run in runs) <= 0.05


@pytest.mark.xfail(strict=True, reason=KNOWN_GAP)
def test_rule_chain_ranks_mastered_no_worse_than_counting_correct_answers() -> None:
    """想要成立的性质：规则链的序数排序不劣于「只数答对条数」的平凡基线。"""
    seeds = 40
    rule_chain = statistics.mean(run.auc for run in mod.run_design(FAIR, seeds))
    baseline = statistics.mean(mod.baseline_auc(seed) for seed in range(seeds))
    assert rule_chain >= baseline
