"""独立复核 2026-12 轨道 C：学习引擎核心域模块的变异分数棘轮。

「测试存在并通过」不等于「测试能发现代码被改坏」——本门禁用
services/api/scripts/mutation_probe.py 度量每个模块的专属测试能杀死多少标准变异体，
并以棘轮方式守住：分数只许升不许降；下调须在 docs/audit/ 记录理由。

- 算子单元测试恒跑（纯 AST，无子进程）；
- 探针本体较慢，仅当 AIOS_MUTATION_RATCHET=1 时运行（CI 专用 job 设置该变量；
  主 API job 里本测试显式跳过，不拖慢既有门禁）。
"""
from __future__ import annotations

import ast
import importlib.util
import json
import os
import sys
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "mutation_probe.py"
_spec = importlib.util.spec_from_file_location("mutation_probe", _SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules["mutation_probe"] = mod
_spec.loader.exec_module(mod)

#: 棘轮下限 = 独立复核实测分数向下留约 0.02 余量（吸收 CI 时序差异）。
#: 2026-12-02 迭代 2：六个模块全部分诊完毕——实测 mastery 0.928 / sprint_state 1.000 /
#: review_schedule 0.967 / assessment_blueprint 0.913 / practice_loop 0.917 / concept_dag 1.000；
#: 剩余 20 个存活变异体均为等价变异（死分支、防御性冗余），见审计记录。
RATCHET_FLOORS: dict[str, float] = {
    "mastery": 0.90,
    "sprint_state": 0.98,
    "assessment_blueprint": 0.89,
    "review_schedule": 0.94,
    "practice_loop": 0.89,
    "concept_dag": 0.98,
}

SAMPLE = '''\
def clamp(value, low=0, high=10):
    """Clamp value into [low, high]."""
    if not isinstance(value, (int, float)) or value < low:
        return low
    if value >= high:
        return high
    return value
'''


def test_every_mutant_changes_one_node_and_still_compiles() -> None:
    """每个变异体都是合法 Python、与未变异源码不同、id 连续；docstring/字符串不变异。"""
    mutants, plain = mod.enumerate_mutants(SAMPLE)
    assert plain == ast.unparse(ast.parse(SAMPLE))
    assert [mutant.mutant_id for mutant in mutants] == list(range(len(mutants)))
    for mutant in mutants:
        assert mutant.source != plain
        compile(mutant.source, f"<mutant {mutant.mutant_id}>", "exec")
        assert "Clamp value into [low, high]." in mutant.source


def test_operators_hit_the_documented_families() -> None:
    """算子族齐全：ROR 边界/否定、LCR、UOI、CR、SDL、DDD。"""
    details = {mutant.detail for mutant in mod.enumerate_mutants(SAMPLE)[0]}
    assert {"compare `<` -> `<=`", "compare `>=` -> `<`"} <= details  # ROR 边界 + 否定
    assert "boolop `and`" in details  # LCR：or -> and
    assert "remove `Not`" in details  # UOI
    assert {"`0` -> `1`", "`10` -> `11`"} <= details  # CR
    assert "`return <value>` -> `return None`" in details  # SDL
    assert {"force condition True", "force condition False"} <= details  # DDD


def test_ratchet_floors_cover_every_target_module() -> None:
    """新增受检模块必须同时登记棘轮下限——没有下限的模块等于没有棘轮。"""
    assert set(RATCHET_FLOORS) == set(mod.TARGETS)


@pytest.mark.skipif(
    os.environ.get("AIOS_MUTATION_RATCHET") != "1",
    reason="变异探针较慢：仅 CI 专用 job（AIOS_MUTATION_RATCHET=1）运行",
)
def test_core_domain_mutation_scores_meet_ratchet_floors(tmp_path: Path) -> None:
    """棘轮：每个模块的变异分数不低于登记下限。"""
    report_path = tmp_path / "mutation.json"
    assert mod.main(["--json", str(report_path)]) == 0, "探针自检失败或基线为红——结果不可信"
    results = {
        entry["module"]: entry for entry in json.loads(report_path.read_text(encoding="utf-8"))
    }
    shortfalls = {
        name: (results[name]["score"], floor)
        for name, floor in RATCHET_FLOORS.items()
        if results[name]["score"] < floor
    }
    assert not shortfalls, f"变异分数跌破棘轮下限（专属测试的检测力下降）：{shortfalls}"
