#!/usr/bin/env python3
"""掌握度判定规则的参数扫描（独立复核 2026-12 迭代 2，轨道 D 续篇——仅分析）。

learning_effect_robustness.py 已证明：在公平设计（延迟/迁移作答机会人人均等）下，
现行规则的 mastered 假阳性约 21%–36%。本脚本在同一模拟里比较若干候选判定规则，
回答「要同时满足假阳性 ≤ 5%，敏感度能到多少」——为规则重校准提供决策依据。

边界：只读分析，不改 services/api/app/domain/mastery.py；候选规则是本脚本内的纯函数，
与现行规则共用同一份证据输入（AttemptEvidence）。结论只对模拟假定的 θ 成立，
真实阈值必须在真实学习者数据上重新校准。

用法：python services/api/scripts/mastery_rule_sweep.py [--seeds 200]
输出：stdout 决策表（记录型，exit 0 恒定）。
"""
from __future__ import annotations

import argparse
import importlib.util
import random
import statistics
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

_API_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_API_DIR))

from app.domain.mastery import (
    AttemptEvidence,
    derive_mastery,
)

if "learning_effect_robustness" in sys.modules:
    robustness = sys.modules["learning_effect_robustness"]
else:
    _spec = importlib.util.spec_from_file_location(
        "learning_effect_robustness", _API_DIR / "scripts" / "learning_effect_robustness.py"
    )
    robustness = importlib.util.module_from_spec(_spec)
    sys.modules["learning_effect_robustness"] = robustness
    _spec.loader.exec_module(robustness)

#: 决策目标（预声明）：非掌握者被判 mastered 的比例上限
TARGET_FALSE_POSITIVE_RATE = 0.05


@dataclass(frozen=True)
class RuleStats:
    sensitivity: float
    false_positive_rate: float
    balanced_accuracy: float


Rule = Callable[[list[AttemptEvidence]], bool]


def _independent_graded(evidence: list[AttemptEvidence]) -> list[AttemptEvidence]:
    return [e for e in evidence if e.correct is not None and e.independent]


def _accuracy(evidence: list[AttemptEvidence]) -> float:
    graded = _independent_graded(evidence)
    return sum(1 for e in graded if e.correct) / len(graded) if graded else 0.0


def _has_delayed_or_transfer_pass(evidence: list[AttemptEvidence]) -> bool:
    return any(e.correct and (e.delayed or e.transfer) for e in _independent_graded(evidence))


def rule_current(evidence: list[AttemptEvidence]) -> bool:
    """V0：现行规则链（≥3 独立对 + ≥2 上下文 + 延迟/迁移对）。"""
    return derive_mastery(evidence).state == "mastered"


def rule_current_plus_accuracy(threshold: float) -> Rule:
    """V1：现行 + 独立作答总体正确率 ≥ threshold。"""

    def rule(evidence: list[AttemptEvidence]) -> bool:
        return rule_current(evidence) and _accuracy(evidence) >= threshold

    return rule


def rule_current_plus_recent(threshold: float, window: int = 3) -> Rule:
    """V2：V1 + 最近 window 条独立作答全部正确（近因性：掌握是「现在」的状态）。"""

    def rule(evidence: list[AttemptEvidence]) -> bool:
        if not rule_current_plus_accuracy(threshold)(evidence):
            return False
        recent = _independent_graded(evidence)[-window:]
        return len(recent) == window and all(e.correct for e in recent)

    return rule


def rule_accuracy_only(threshold: float, min_attempts: int = 5) -> Rule:
    """B1：平凡规则——≥min_attempts 条独立作答且正确率 ≥ threshold（不要求延迟/迁移）。"""

    def rule(evidence: list[AttemptEvidence]) -> bool:
        graded = _independent_graded(evidence)
        return len(graded) >= min_attempts and _accuracy(evidence) >= threshold

    return rule


#: 候选规则。注意：本模拟不生成信心值，涉及「高信心错误」的规则在此无法评估，故不列入。
CANDIDATE_RULES: dict[str, Rule] = {
    "V0 现行": rule_current,
    "V1 现行+正确率≥0.70": rule_current_plus_accuracy(0.70),
    "V1 现行+正确率≥0.80": rule_current_plus_accuracy(0.80),
    "V1 现行+正确率≥0.90": rule_current_plus_accuracy(0.90),
    "V2 V1(0.80)+最近3全对": rule_current_plus_recent(0.80),
    "V2 V1(0.70)+最近3全对": rule_current_plus_recent(0.70),
    "B1 正确率≥0.80(≥5条)": rule_accuracy_only(0.80),
    "B1 正确率≥0.90(≥5条)": rule_accuracy_only(0.90),
}


def generate_evidence(design: robustness.SimDesign, seed: int) -> list[tuple[list[AttemptEvidence], str]]:
    """公平设计下生成 (证据, 真实态)；RNG 消耗顺序与 robustness.simulate(fair=True) 逐调用一致。"""
    rng = random.Random(seed)
    rows = []
    for index in range(400):
        true_state = rng.choices(robustness.TRUE_STATES, weights=robustness.STATE_WEIGHTS)[0]
        theta = design.theta[true_state]
        contexts = robustness.PRACTICE_CONTEXTS[: rng.randint(2, 3)]
        evidence = [
            AttemptEvidence(
                f"sim{index}_{k}", "sim:concept", correct=rng.random() < theta,
                context=rng.choice(contexts),
            )
            for k in range(rng.randint(5, 9))
        ]
        if rng.random() < design.delayed_prob:
            evidence.append(
                AttemptEvidence(
                    f"sim{index}_d", "sim:concept", correct=rng.random() < theta, delayed=True,
                    context="mcq:delayed",
                )
            )
        rows.append((evidence, true_state))
    return rows


EvidenceSample = list[list[tuple[list[AttemptEvidence], str]]]


def sample(design: robustness.SimDesign, seeds: int) -> EvidenceSample:
    """同一组样本供全部规则共用（证据只生成一次）。"""
    return [generate_evidence(design, seed) for seed in range(seeds)]


def evaluate(rule: Rule, samples: EvidenceSample) -> list[RuleStats]:
    stats: list[RuleStats] = []
    for rows in samples:
        true_mastered = [state == "mastered" for _evidence, state in rows]
        judged = [rule(evidence) for evidence, _state in rows]
        positives = [j for j, t in zip(judged, true_mastered, strict=True) if t]
        negatives = [j for j, t in zip(judged, true_mastered, strict=True) if not t]
        sensitivity = sum(positives) / len(positives)
        false_positive_rate = sum(negatives) / len(negatives)
        stats.append(RuleStats(sensitivity, false_positive_rate, (sensitivity + 1 - false_positive_rate) / 2))
    return stats


def _interval(values: list[float]) -> str:
    low, high = robustness.percentile(values, 0.025), robustness.percentile(values, 0.975)
    return f"{statistics.mean(values):.3f} [{low:.3f}, {high:.3f}]"


def print_table(seeds: int) -> None:
    print(f"掌握度判定规则扫描（公平设计，每组 {seeds} seeds × 400 学习者；目标：假阳性 ≤ "
          f"{TARGET_FALSE_POSITIVE_RATE:.0%}）")
    for delayed_prob in (robustness.AUDITED_DELAYED_PROB, 1.0):
        design = robustness.SimDesign(robustness.AUDITED_THETA, delayed_prob, fair=True)
        samples = sample(design, seeds)
        print(f"\n== P(延迟/迁移作答) = {delayed_prob} ==")
        print(f"  {'规则':26s} {'敏感度':22s} {'假阳性率':22s} {'平衡正确率':22s} 达标")
        for name, rule in CANDIDATE_RULES.items():
            stats = evaluate(rule, samples)
            fp = [s.false_positive_rate for s in stats]
            meets = all(
                s.false_positive_rate <= TARGET_FALSE_POSITIVE_RATE for s in stats
            )
            print(f"  {name:26s} {_interval([s.sensitivity for s in stats]):22s} {_interval(fp):22s} "
                  f"{_interval([s.balanced_accuracy for s in stats]):22s} {'是' if meets else '否'}")
    print("\n== θ 网格稳健性（P(延迟)=0.6；每格点 seeds/4 个 seed 的最差情形） ==")
    print(f"  {'规则':26s} {'最差假阳性率':14s} {'最差敏感度':14s}")
    grid_samples: list[EvidenceSample] = []
    for mastered in (0.70, 0.80, 0.90, 0.95):
        for learning in (0.45, 0.55, 0.65, 0.75):
            for unlearned in (0.20, 0.25, 0.35):
                design = robustness.SimDesign(
                    {"unlearned": unlearned, "learning": learning, "mastered": mastered},
                    robustness.AUDITED_DELAYED_PROB, fair=True,
                )
                grid_samples.append(sample(design, max(1, seeds // 4)))
    for name, rule in CANDIDATE_RULES.items():
        worst_fp, worst_sens = 0.0, 1.0
        for grid in grid_samples:
            stats = evaluate(rule, grid)
            worst_fp = max(worst_fp, max(s.false_positive_rate for s in stats))
            worst_sens = min(worst_sens, min(s.sensitivity for s in stats))
        print(f"  {name:26s} {worst_fp:<14.3f} {worst_sens:<14.3f}")
    print("\n注：模拟假定的 θ（掌握 .90 / 学习中 .55 / 未学 .25）不是估计值；真实阈值须在真实学习者数据上"
          "重新校准。模拟里「真掌握」被定义为稳定的答对率，因此按构造偏向纯正确率规则（B1）；现行规则的"
          "上下文/延迟要求防的是「练熟原题」这类模拟无法表达的情形，不能仅凭本表删减。本脚本不修改任何判定逻辑。")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=200, help="每组的 seed 数（默认 200）")
    args = parser.parse_args(argv)
    if args.seeds < 4:
        parser.error("--seeds 必须 ≥ 4")
    print_table(args.seeds)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
