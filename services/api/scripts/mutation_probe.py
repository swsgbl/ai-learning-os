#!/usr/bin/env python3
"""学习引擎核心域模块的变异测试探针（独立复核 2026-12，轨道 C）。

行覆盖回答「代码被执行过吗」，变异测试回答「测试能发现代码被改坏吗」——两者不等价
（Inozemtseva & Holmes, ICSE 2014：覆盖不是测试有效性的良好指标；Just et al., FSE 2014：
变异检测与真实缺陷检测显著相关且独立于覆盖率）。本探针对模块 AST 施加标准算子族
（Offutt & Untch 2000 核心算子：ROR 边界/否定、LCR、AOR、UOI、常量替换 CR、语句删除
SDL、条件强制 DDD），每个变异体跑一遍该模块的专属测试，统计杀死/存活。

自检（缺一不可，否则结果不可信——审计工具自己也需要对照）：
1. 注入生效：pytest 必须从覆盖目录导入被测模块；
2. 阳性对照：被改坏的模块必须被判杀；
3. 基线为绿：未变异的覆盖目录下测试通过；
4. 存活者复核：存活的变异体串行再跑一次，仍通过才计入存活。

工作树零改动：变异体写入临时覆盖目录（仓库布局），经 pytest `-o pythonpath=` 注入。

用法：python services/api/scripts/mutation_probe.py [--modules mastery ...] [--workers N] [--json 路径]
退出码：0=全部模块完成；2=某个模块自检失败或基线为红（结果不可信）。
"""
from __future__ import annotations

import argparse
import ast
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
PACKAGE_DIR = Path("services/api/app")

#: 模块 → 专属单元测试（仓库根相对路径）。第一层=直接测该域模块的测试文件。
TARGETS: dict[str, tuple[str, ...]] = {
    "mastery": ("services/api/tests/test_mastery_rules.py",),
    "sprint_state": ("services/api/tests/test_sprint_state.py",),
    "review_schedule": (
        "services/api/tests/test_review_schedule.py",
        "services/api/tests/test_review_schedule_characterization.py",
    ),
    "assessment_blueprint": ("services/api/tests/test_assessment_blueprint.py",),
    "practice_loop": ("services/api/tests/test_practice_loop.py",),
    "concept_dag": ("services/api/tests/test_concept_dag.py",),
}
RUN_TIMEOUT_SECONDS = 120
POSITIVE_CONTROL = "raise RuntimeError('mutation probe positive control')\n"

OP_SYMBOL = {ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">=", ast.Eq: "==", ast.NotEq: "!=",
             ast.Is: "is", ast.IsNot: "is not", ast.In: "in", ast.NotIn: "not in"}
OP_CLASS = {symbol: cls for cls, symbol in OP_SYMBOL.items()}
CMP_BOUNDARY = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "=="}
CMP_NEGATION = {"<": ">=", "<=": ">", ">": "<=", ">=": "<", "==": "!=", "!=": "==",
                "is": "is not", "is not": "is", "in": "not in", "not in": "in"}
AOR = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Div, ast.Div: ast.Mult, ast.FloorDiv: ast.Mult}
AOR_SYMBOL = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//"}


@dataclass(frozen=True)
class Mutant:
    mutant_id: int
    kind: str
    line: int
    detail: str
    source: str


@dataclass(frozen=True)
class Candidate:
    walk_index: int
    kind: str
    field: str
    position: int | None
    value: object
    detail: str


def enumerate_candidates(tree: ast.AST) -> list[Candidate]:
    """枚举变异点。算子族只作用于数值/布尔常量——字符串与 docstring 不变异。"""
    out: list[Candidate] = []
    for index, node in enumerate(ast.walk(tree)):
        if isinstance(node, ast.Compare):
            for position, op in enumerate(node.ops):
                symbol = OP_SYMBOL[type(op)]
                if symbol in CMP_BOUNDARY:
                    out.append(Candidate(index, "ROR-boundary", "ops", position,
                                         CMP_BOUNDARY[symbol], f"compare `{symbol}` -> `{CMP_BOUNDARY[symbol]}`"))
                out.append(Candidate(index, "ROR-negation", "ops", position,
                                     CMP_NEGATION[symbol], f"compare `{symbol}` -> `{CMP_NEGATION[symbol]}`"))
        elif isinstance(node, ast.BoolOp):
            other = "or" if isinstance(node.op, ast.And) else "and"
            out.append(Candidate(index, "LCR", "boolop", None, other, f"boolop `{other}`"))
        elif isinstance(node, ast.BinOp) and type(node.op) in AOR:
            new = AOR[type(node.op)]
            out.append(Candidate(index, "AOR", "binop", None, new,
                                 f"binop `{AOR_SYMBOL[type(node.op)]}` -> `{AOR_SYMBOL[new]}`"))
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not | ast.USub):
            out.append(Candidate(index, "UOI", "strip", None, None, f"remove `{type(node.op).__name__}`"))
        elif isinstance(node, ast.Constant):
            if isinstance(node.value, bool):
                out.append(Candidate(index, "CR", "value", None, not node.value, f"`{node.value}` -> `{not node.value}`"))
            elif type(node.value) is int:
                out.append(Candidate(index, "CR", "value", None, node.value + 1, f"`{node.value}` -> `{node.value + 1}`"))
        elif isinstance(node, ast.If | ast.While):
            for forced in (True, False):
                out.append(Candidate(index, "DDD", "test", None, forced, f"force condition {forced}"))
        elif isinstance(node, ast.Continue | ast.Break):
            out.append(Candidate(index, "SDL", "replace", None, ast.Pass(),
                                 f"`{type(node).__name__.lower()}` -> `pass`"))
        elif isinstance(node, ast.Raise):
            out.append(Candidate(index, "SDL", "replace", None, ast.Pass(), "`raise` -> `pass`"))
        elif isinstance(node, ast.Return) and node.value is not None:
            out.append(Candidate(index, "SDL", "replace", None, ast.Return(value=ast.Constant(value=None)),
                                 "`return <value>` -> `return None`"))
    return out


def _replace_node(tree: ast.AST, target: ast.AST, new: ast.AST) -> None:
    for parent in ast.walk(tree):
        for name, value in ast.iter_fields(parent):
            if value is target:
                setattr(parent, name, copy.deepcopy(new))
                return
            if isinstance(value, list) and target in value:
                value[value.index(target)] = copy.deepcopy(new)
                return


def _apply(tree: ast.AST, walk: list[ast.AST], candidate: Candidate) -> None:
    node = walk[candidate.walk_index]
    if candidate.field == "ops":
        node.ops[candidate.position or 0] = OP_CLASS[candidate.value]()
    elif candidate.field == "boolop":
        node.op = ast.And() if candidate.value == "and" else ast.Or()
    elif candidate.field == "binop":
        node.op = candidate.value()
    elif candidate.field == "value":
        node.value = candidate.value
    elif candidate.field == "test":
        node.test = ast.Constant(value=candidate.value)
    elif candidate.field == "strip":
        _replace_node(tree, node, node.operand)
    else:
        _replace_node(tree, node, candidate.value)


def enumerate_mutants(source: str) -> tuple[list[Mutant], str]:
    """每个变异体 = 模块 AST 恰好改一个节点后的源码；返回 (变异体列表, 未变异的 unparse 源码)。"""
    tree = ast.parse(source)
    plain = ast.unparse(tree)
    walk = list(ast.walk(tree))
    mutants: list[Mutant] = []
    for mutant_id, candidate in enumerate(enumerate_candidates(tree)):
        mutated = copy.deepcopy(tree)
        mutated_walk = list(ast.walk(mutated))
        assert type(mutated_walk[candidate.walk_index]) is type(walk[candidate.walk_index])
        _apply(mutated, mutated_walk, candidate)
        ast.fix_missing_locations(mutated)
        line = getattr(walk[candidate.walk_index], "lineno", 0)
        mutants.append(Mutant(mutant_id, candidate.kind, line, candidate.detail, ast.unparse(mutated) + "\n"))
    return mutants, plain


class Overlay:
    """仓库布局的临时覆盖目录：services/api/app 的副本 + VERSION（应用启动会定位它）。"""

    def __init__(self, root: Path) -> None:
        self.root = root
        (root / "services/api").mkdir(parents=True)
        shutil.copytree(REPO / PACKAGE_DIR, root / PACKAGE_DIR)
        shutil.copy(REPO / "VERSION", root / "VERSION")

    def run_pytest(self, module_file: str, content: str, tests: tuple[str, ...]) -> int:
        (self.root / PACKAGE_DIR / module_file).write_text(content, encoding="utf-8")
        command = [
            sys.executable, "-m", "pytest", *tests, "-q", "-x", "-p", "no:cacheprovider",
            "--no-header", "--tb=no", "-o", f"pythonpath={(self.root / 'services/api').as_posix()} services/api",
        ]
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
        try:
            completed = subprocess.run(command, cwd=REPO, env=env, capture_output=True, text=True,
                                       encoding="utf-8", errors="replace", timeout=RUN_TIMEOUT_SECONDS, check=False)
        except subprocess.TimeoutExpired:
            return -999  # 超时（死循环变异体）计为杀死
        return completed.returncode

    def imports_from_overlay(self, module: str) -> bool:
        probe = (
            "import sys, importlib; sys.path[:0] = [sys.argv[1], 'services/api']; "
            "m = importlib.import_module('app.domain.' + sys.argv[2]); print(m.__file__)"
        )
        completed = subprocess.run(
            [sys.executable, "-c", probe, (self.root / "services/api").as_posix(), module],
            cwd=REPO, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        )
        return completed.stdout.strip().replace("\\", "/").lower().startswith(self.root.as_posix().lower())


def _run_chunk(overlay: Overlay, module_file: str, tests: tuple[str, ...], part: list[Mutant]) -> list[bool]:
    return [overlay.run_pytest(module_file, mutant.source, tests) != 0 for mutant in part]


def probe_module(module: str, tests: tuple[str, ...], workers: int, scratch: Path) -> dict[str, object]:
    module_file = f"domain/{module}.py"
    original = (REPO / PACKAGE_DIR / module_file).read_text(encoding="utf-8")
    source_lines = original.splitlines()
    mutants, plain = enumerate_mutants(original)
    overlays = [Overlay(scratch / module / f"repo{index}") for index in range(workers)]
    first = overlays[0]
    if not first.imports_from_overlay(module):
        return {"module": module, "error": "自检 1 失败：pytest 未从覆盖目录导入被测模块"}
    if first.run_pytest(module_file, POSITIVE_CONTROL, tests) == 0:
        return {"module": module, "error": "自检 2 失败：阳性对照（import 即抛错）未被判杀"}
    if first.run_pytest(module_file, plain, tests) != 0:
        return {"module": module, "error": "自检 3 失败：未变异的覆盖目录下基线为红"}

    parts = [mutants[index::workers] for index in range(workers)]
    started = time.perf_counter()
    killed: list[bool] = [False] * len(mutants)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        for worker, results in enumerate(executor.map(
            lambda args: _run_chunk(args[0], module_file, tests, args[1]), list(zip(overlays, parts, strict=True))
        )):
            for offset, is_killed in enumerate(results):
                killed[parts[worker][offset].mutant_id] = is_killed
    # 自检 4：存活者串行复核（排除并发/时序导致的假存活）
    for index, is_killed in enumerate(killed):
        if not is_killed:
            killed[index] = first.run_pytest(module_file, mutants[index].source, tests) != 0
    by_kind: dict[str, list[int]] = {}
    survivors = []
    for mutant, is_killed in zip(mutants, killed, strict=True):
        bucket = by_kind.setdefault(mutant.kind, [0, 0])
        bucket[0] += 1
        bucket[1] += int(is_killed)
        if not is_killed:
            survivors.append({**asdict(mutant), "source": source_lines[mutant.line - 1].strip() if mutant.line else ""})
    killed_count = sum(killed)
    return {
        "module": module, "tests": list(tests), "mutants": len(mutants), "killed": killed_count,
        "score": round(killed_count / len(mutants), 3) if mutants else 0.0,
        "seconds": round(time.perf_counter() - started, 1),
        "by_kind": {kind: f"{value[1]}/{value[0]}" for kind, value in sorted(by_kind.items())},
        "survivors": survivors,
    }


def print_report(results: list[dict[str, object]]) -> None:
    for entry in results:
        if "error" in entry:
            print(f"[UNRELIABLE] {entry['module']}: {entry['error']}")
            continue
        print(f"{entry['module']:22s} mutants={entry['mutants']:3d} killed={entry['killed']:3d} "
              f"score={entry['score']:.3f} ({entry['seconds']}s)  {entry['by_kind']}")
        for survivor in entry["survivors"]:
            print(f"    #{survivor['mutant_id']:<3d} L{survivor['line']:<4d} {survivor['kind']:13s} "
                  f"{survivor['detail']:32s} | {survivor['source'][:90]}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modules", nargs="*", default=list(TARGETS), help="受检模块（缺省：TARGETS 全部）")
    parser.add_argument("--workers", type=int, default=min(8, os.cpu_count() or 1))
    parser.add_argument("--json", default=None, help="结果 JSON 输出路径")
    args = parser.parse_args(argv)
    unknown = [name for name in args.modules if name not in TARGETS]
    if unknown:
        parser.error(f"未知模块：{unknown}（可选：{list(TARGETS)}）")
    if args.workers < 1:
        parser.error("--workers 必须 ≥ 1")
    scratch = Path(tempfile.mkdtemp(prefix="aios-mutation-"))
    try:
        results = [probe_module(name, TARGETS[name], args.workers, scratch) for name in args.modules]
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    print_report(results)
    if args.json:
        Path(args.json).write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    return 2 if any("error" in entry for entry in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
