#!/usr/bin/env python3
"""掌握度模拟研究的稳健性重算（独立复核 2026-12，轨道 D）。

`learning_effect_audit.py` 的模拟研究有三个未声明的局限：
1. 单 seed 点估计（AUC 0.913 / 敏感度 0.64），没有区间；
2. 答对率 θ 只有单一一组假定值（.25/.55/.90），没有敏感性分析；
3. 只有「真掌握」学习者会被追加延迟证据，且强制答对——非掌握者按构造永远拿不到
   mastered 所需的延迟/迁移证据，因此「假阳性 0.000」是模拟器构造的产物，
   不是规则链被验证的性质（产品里 Sprint 结束后每个概念都进复测队列，
   迁移检验对所有人开放）。

本脚本按测量学报告惯例重算（设计先声明、阈值不事后移动——AUC 门槛沿用
learning_effect_audit.MIN_MODEL_AUC）：
- 种子稳健性：同一设计跨多 seed 的 AUC/敏感度/假阳性分布与 95% 区间；
- 参数敏感性：θ（掌握/学习中/未学）× 延迟证据出现概率 的网格；
- 公平设计：延迟/迁移作答机会对每类学习者一视同仁，正确性由 θ 抽样；
- 平凡基线：仅按「答对条数」排序的 AUC——对照规则链是否优于数数。

用法：python services/api/scripts/learning_effect_robustness.py [--seeds 300] [--grid-seeds 40]
输出：stdout 报告（记录型，exit 0 恒定——样本量与区间如实报告，门禁在 pytest）。
"""
from __future__ import annotations

import argparse
import importlib.util
import itertools
import json
import math
import random
import statistics
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

_API_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_API_DIR))

from app.domain.mastery import (
    MASTERY_STATES,
    AttemptEvidence,
    derive_mastery,
)

if "learning_effect_audit" in sys.modules:  # pytest 已加载同一脚本时复用
    audit = sys.modules["learning_effect_audit"]
else:
    _spec = importlib.util.spec_from_file_location(
        "learning_effect_audit", _API_DIR / "scripts" / "learning_effect_audit.py"
    )
    audit = importlib.util.module_from_spec(_spec)
    sys.modules["learning_effect_audit"] = audit
    _spec.loader.exec_module(audit)

TRUE_STATES: tuple[str, ...] = ("unlearned", "learning", "mastered")
STATE_WEIGHTS: tuple[float, ...] = (0.3, 0.4, 0.3)
#: 审计脚本的假定答对率（单组点值）
AUDITED_THETA: dict[str, float] = {"unlearned": 0.25, "learning": 0.55, "mastered": 0.90}
AUDITED_DELAYED_PROB = 0.6
PRACTICE_CONTEXTS: tuple[str, ...] = ("mcq:practice", "essay:practice", "apply:practice")
STATE_ORDER = {state: index for index, state in enumerate(MASTERY_STATES)}

#: 参数敏感性网格（θ 的邻域与端点；延迟证据出现概率）
THETA_GRID: dict[str, tuple[float, ...]] = {
    "mastered": (0.70, 0.80, 0.90, 0.95),
    "learning": (0.45, 0.55, 0.65, 0.75),
    "unlearned": (0.20, 0.25, 0.35),
    "delayed_prob": (0.3, 0.6, 0.9),
}


@dataclass(frozen=True)
class SimDesign:
    theta: dict[str, float]
    delayed_prob: float
    fair: bool  # True=延迟/迁移作答机会对每类学习者一致，正确性由 θ 抽样


@dataclass(frozen=True)
class Learner:
    judged: str
    true_mastered: bool
    true_state: str
    had_delayed_evidence: bool


@dataclass(frozen=True)
class Metrics:
    auc: float
    sensitivity: float
    false_positive_rate: float
    false_positives: int
    non_mastered: int

    @property
    def balanced_accuracy(self) -> float:
        """(敏感度 + 特异度)/2——硬判定规则的平均正确率（比序数 AUC 更贴近「判定」语义）。"""
        return (self.sensitivity + 1 - self.false_positive_rate) / 2


def simulate(design: SimDesign, seed: int, n_learners: int = 400) -> list[Learner]:
    """生成学习者并过规则链。fair=False 时与审计脚本 consume RNG 的顺序逐调用一致（可对拍）。"""
    rng = random.Random(seed)
    learners: list[Learner] = []
    for index in range(n_learners):
        true_state = rng.choices(TRUE_STATES, weights=STATE_WEIGHTS)[0]
        theta = design.theta[true_state]
        contexts = PRACTICE_CONTEXTS[: rng.randint(2, 3)]
        evidence = [
            AttemptEvidence(
                f"sim{index}_{k}", "sim:concept", correct=rng.random() < theta,
                context=rng.choice(contexts),
            )
            for k in range(rng.randint(5, 9))
        ]
        if design.fair:
            gets_delayed = rng.random() < design.delayed_prob
        else:  # 审计设计：仅真掌握者有延迟证据（短路求值——非掌握者不消耗 RNG）
            gets_delayed = true_state == "mastered" and rng.random() < design.delayed_prob
        if gets_delayed:
            correct = rng.random() < theta if design.fair else True  # 审计设计强制答对
            evidence.append(
                AttemptEvidence(
                    f"sim{index}_d", "sim:concept", correct=correct, delayed=True,
                    context="mcq:delayed",
                )
            )
        learners.append(
            Learner(derive_mastery(evidence).state, true_state == "mastered", true_state, gets_delayed)
        )
    return learners


def auc_by_state(learners: list[Learner]) -> float:
    """Mann-Whitney AUC（并列记 0.5），以状态序号为分数——与审计脚本手算 AUC 等价、O(n)。"""
    negatives = [STATE_ORDER[l.judged] for l in learners if not l.true_mastered]
    positives = [STATE_ORDER[l.judged] for l in learners if l.true_mastered]
    if not positives or not negatives:
        return float("nan")
    counts = [0] * len(MASTERY_STATES)
    for score in negatives:
        counts[score] += 1
    below = [0] * (len(counts) + 1)
    for score, count in enumerate(counts):
        below[score + 1] = below[score] + count
    wins = sum(below[s] + 0.5 * counts[s] for s in positives)
    return wins / (len(positives) * len(negatives))


def classify(learners: list[Learner]) -> Metrics:
    positives = [l for l in learners if l.true_mastered]
    negatives = [l for l in learners if not l.true_mastered]
    true_positive = sum(1 for l in positives if l.judged == "mastered")
    false_positive = sum(1 for l in negatives if l.judged == "mastered")
    return Metrics(
        auc=auc_by_state(learners),
        sensitivity=true_positive / len(positives) if positives else float("nan"),
        false_positive_rate=false_positive / len(negatives) if negatives else float("nan"),
        false_positives=false_positive,
        non_mastered=len(negatives),
    )


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * fraction
    low, high = math.floor(position), math.ceil(position)
    if low == high:
        return ordered[low]
    return ordered[low] * (high - position) + ordered[high] * (position - low)


def distribution(values: list[float]) -> dict[str, float]:
    if not values:
        return {}
    return {
        "mean": round(statistics.mean(values), 3),
        "min": round(min(values), 3),
        "p2.5": round(percentile(values, 0.025), 3),
        "p97.5": round(percentile(values, 0.975), 3),
        "max": round(max(values), 3),
    }


def run_design(design: SimDesign, seeds: int) -> list[Metrics]:
    return [classify(simulate(design, seed)) for seed in range(seeds)]


def summarize_runs(runs: list[Metrics]) -> dict[str, object]:
    return {
        "seeds": len(runs),
        "auc": distribution([run.auc for run in runs]),
        "balanced_accuracy": distribution([run.balanced_accuracy for run in runs]),
        "sensitivity": distribution([run.sensitivity for run in runs]),
        "false_positive_rate": distribution([run.false_positive_rate for run in runs]),
        "false_positives_total": sum(run.false_positives for run in runs),
        "non_mastered_total": sum(run.non_mastered for run in runs),
    }


def grid_sensitivity(seeds: int) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    axes = [THETA_GRID[name] for name in ("mastered", "learning", "unlearned", "delayed_prob")]
    for mastered, learning, unlearned, delayed_prob in itertools.product(*axes):
        design = SimDesign(
            {"unlearned": unlearned, "learning": learning, "mastered": mastered}, delayed_prob, fair=False
        )
        runs = run_design(design, seeds)
        aucs = [run.auc for run in runs]
        rows.append({
            "theta": design.theta, "delayed_prob": delayed_prob,
            "separation": round(mastered - learning, 2),
            "auc_min": round(min(aucs), 3), "auc_mean": round(statistics.mean(aucs), 3),
            "sensitivity_mean": round(statistics.mean(run.sensitivity for run in runs), 3),
            "false_positives_total": sum(run.false_positives for run in runs),
        })
    rows.sort(key=lambda row: (row["auc_min"], row["auc_mean"]))
    return rows


def baseline_auc(seed: int, n_learners: int = 400) -> float:
    """平凡基线：真掌握与否仅由「答对条数」排序——规则链若不优于它，复杂度就没有回报。"""
    rng = random.Random(seed)
    positives: list[float] = []
    negatives: list[float] = []
    for _index in range(n_learners):
        true_state = rng.choices(TRUE_STATES, weights=STATE_WEIGHTS)[0]
        theta = AUDITED_THETA[true_state]
        correct = float(sum(rng.random() < theta for _ in range(rng.randint(5, 9))))
        (positives if true_state == "mastered" else negatives).append(correct)
    return audit.auc(positives, negatives)


def build_report(seeds: int, grid_seeds: int) -> dict[str, object]:
    audited = SimDesign(AUDITED_THETA, AUDITED_DELAYED_PROB, fair=False)
    audited_runs = run_design(audited, seeds)
    grid = grid_sensitivity(grid_seeds)
    fair_runs = {
        f"P(delayed)={prob}": summarize_runs(
            run_design(SimDesign(AUDITED_THETA, prob, fair=True), seeds)
        )
        for prob in (AUDITED_DELAYED_PROB, 1.0)
    }
    sample = simulate(SimDesign(AUDITED_THETA, 1.0, fair=True), audit.RANDOM_SEED)
    return {
        "audited_design": summarize_runs(audited_runs),
        "seed_gate_min_auc": {
            "value": round(min(run.auc for run in audited_runs), 3),
            "threshold": audit.MIN_MODEL_AUC,
            "pass": min(run.auc for run in audited_runs) >= audit.MIN_MODEL_AUC,
        },
        "grid": {
            "points": len(grid),
            "below_threshold": sum(1 for row in grid if row["auc_min"] < audit.MIN_MODEL_AUC),
            "worst": grid[:3],
            "false_positives_total": sum(int(row["false_positives_total"]) for row in grid),
        },
        "fair_design": fair_runs,
        "fair_breakdown_at_audited_seed": {
            state: {
                "judged_mastered": sum(1 for l in sample if l.true_state == state and l.judged == "mastered"),
                "total": sum(1 for l in sample if l.true_state == state),
            }
            for state in TRUE_STATES
        },
        "trivial_baseline_auc": distribution([baseline_auc(seed) for seed in range(seeds)]),
    }


def print_report(report: dict[str, object]) -> None:
    def show(title: str, values: dict[str, float]) -> None:
        if values:
            print(f"  {title:18s} mean={values['mean']:.3f}  min={values['min']:.3f}  "
                  f"[95% {values['p2.5']:.3f}, {values['p97.5']:.3f}]  max={values['max']:.3f}")

    audited = report["audited_design"]
    assert isinstance(audited, dict)
    print("[1] 审计设计·种子稳健性（原 θ，仅真掌握者有延迟证据）")
    show("AUC", audited["auc"])
    show("平衡正确率", audited["balanced_accuracy"])
    show("敏感度", audited["sensitivity"])
    print(f"  假阳性合计 {audited['false_positives_total']} / 非掌握学习者 {audited['non_mastered_total']}"
          "（按构造恒为 0）")
    gate = report["seed_gate_min_auc"]
    assert isinstance(gate, dict)
    print(f"  多 seed 门槛 min AUC {gate['value']} ≥ {gate['threshold']} → {'pass' if gate['pass'] else 'FAIL'}")

    grid = report["grid"]
    assert isinstance(grid, dict)
    print(f"\n[2] 参数敏感性网格（{grid['points']} 点 × 每点 seed 数见命令行）")
    print(f"  min AUC 低于 {audit.MIN_MODEL_AUC} 的格点：{grid['below_threshold']} / {grid['points']}")
    for row in grid["worst"]:
        assert isinstance(row, dict)
        print(f"  最差：θ={row['theta']} P(delayed)={row['delayed_prob']} "
              f"→ AUC min={row['auc_min']} mean={row['auc_mean']} 敏感度={row['sensitivity_mean']}")

    fair = report["fair_design"]
    assert isinstance(fair, dict)
    print("\n[3] 公平设计（延迟/迁移作答机会人人均等，正确性由 θ 抽样）")
    for label, summary in fair.items():
        assert isinstance(summary, dict)
        print(f"  {label}")
        show("AUC", summary["auc"])
        show("平衡正确率", summary["balanced_accuracy"])
        show("敏感度", summary["sensitivity"])
        show("假阳性率", summary["false_positive_rate"])
    breakdown = report["fair_breakdown_at_audited_seed"]
    assert isinstance(breakdown, dict)
    for state, counts in breakdown.items():
        assert isinstance(counts, dict)
        share = counts["judged_mastered"] / counts["total"] if counts["total"] else 0.0
        print(f"    真实态={state:9s} 被判 mastered {counts['judged_mastered']:3d}/{counts['total']:3d}（{share:.1%}）")

    print("\n[4] 平凡基线（仅按答对条数排序）")
    baseline = report["trivial_baseline_auc"]
    assert isinstance(baseline, dict)
    show("AUC", baseline)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=300, help="每组的 seed 数（默认 300）")
    parser.add_argument("--grid-seeds", type=int, default=40, help="网格每格点的 seed 数（默认 40）")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    args = parser.parse_args(argv)
    if args.seeds < 1 or args.grid_seeds < 1:
        parser.error("--seeds 与 --grid-seeds 必须 ≥ 1")
    report = build_report(args.seeds, args.grid_seeds)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1, default=asdict))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
