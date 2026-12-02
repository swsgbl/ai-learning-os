#!/usr/bin/env python3
"""证据指针可核性检查（独立复核 2026-12，轨道 B）。

证据文档里用反引号引用的仓库路径与测试名，是「主张 → 证据」的链路。指针若只能
靠猜前缀才能解析、或指向未入库/不存在的文件，第三方就无法复核对应主张
（ISO 19011:2018 cl.4「Audit evidence should be verifiable」）。本脚本把解析规则
显式化并机检：

- 路径指针：以仓库根相对路径命中入库文件 → ok-root；仅文件名唯一命中 →
  ok-unique-basename（机器可解析，但记数提示补全路径）；
- ``path.py::test_name``：文件入库且该测试函数/类确实存在于该文件；
- 未入库指针：所在行显式标注「不入库/本机/local-only」→ ok-declared-local，
  否则 untracked（只在某台机器上存在的证据不是第三方证据）；
- 「分支 `docs/...`」是 git 分支名、`.cer/.p7b` 是扩展名列表——都不是路径指针；
- 所在行声明「外部仓库/模型仓库」→ ok-external（别的仓库里的路径，不是本仓库证据）；
- 其余 → ambiguous-basename / dangling / basename-untracked。

用法：python services/api/scripts/check_evidence_pointers.py [--docs a.md ...] [--json]
退出码：0=全部可解析；1=存在不可解析指针。
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]

#: 默认受检文档——「实现 vs 验证」主张所在的证据文档、承载计划/状态/开发说明的大文档与 README；
#: docs/audit 下的审计记录由 default_docs() 追加。
#: 迭代 2 扩围：ROADMAP / PROJECT_STATUS / DEVELOPMENT / README 原有 301 个不可解析指针
#: （本机证据未声明、工具产物、证据目录简写、同名歧义），逐个标注或补全后纳入门禁。
DEFAULT_DOCS: tuple[str, ...] = (
    "docs/LEARNING_EVIDENCE_STATUS.md",
    "docs/LEARNING_EVAL_REPORT.md",
    "docs/LEARNING_EFFECT_AUDIT.md",
    "docs/ROADMAP.md",
    "docs/PROJECT_STATUS.md",
    "docs/DEVELOPMENT.md",
    "README.md",
)
AUDIT_DIR = "docs/audit"

#: 所在行含这些标记 = 如实声明的本机证据（不入库但未冒充第三方证据）
LOCAL_EVIDENCE_MARKERS: tuple[str, ...] = (
    "不入库", "未入库", "不入版本库", "仅本机", "本机证据", "local-only", "gitignored", "git-ignore",
    ".gitignore",
)
CODE_EXTENSIONS: tuple[str, ...] = (
    ".py", ".json", ".json5", ".md", ".png", ".yml", ".yaml", ".toml", ".ini", ".txt",
    ".cff", ".sh", ".ps1", ".csv", ".kt", ".ets", ".ts", ".tsx", ".xml", ".gradle",
    ".kts", ".properties", ".html", ".js",
)
_FAILING = (
    "untracked", "ambiguous-basename", "dangling", "basename-untracked", "test-missing", "unreadable",
)
_TOKEN_RE = re.compile(r"`([^`\n]+)`")
_EXTENSION_RE = re.compile(r"\.[A-Za-z0-9]{1,6}$")
_LINE_REF_RE = re.compile(r"(?::\d+(?:-\d+)?|#L\d+(?:-L\d+)?)$")
_TRAILING_PUNCTUATION = ".,;:，。；：、）)]】"
_NON_PATH_CHARACTERS = set("<>|={}()[]$@#\"'*\\")
#: 所在行含这些标记 = 声明为外部仓库（如语音模型仓库）里的路径——不是本仓库证据
EXTERNAL_MARKERS: tuple[str, ...] = ("外部仓库", "模型仓库")
_BRANCH_BEFORE_RE = re.compile(r"(?:分支|branch)\s*[:：]?\s*$", re.IGNORECASE)
_BRANCH_AFTER_RE = re.compile(r"\s*[:：]?\s*(?:分支|branch)", re.IGNORECASE)
#: 段落式长行里「分支」一词不一定紧邻：docs/… 开头且邻近窗口提到分支/branch 的，是 git 分支名
_BRANCH_WINDOW_RE = re.compile(r"分支|branch", re.IGNORECASE)
#: docs/<milestone-slice>（无扩展名）且仓库里没有同名证据目录 = 历史切片的 git 分支名
BRANCH_NAME_RE = re.compile(r"^docs/[a-z]{1,3}\d+[a-z]?-[a-z0-9-]+$")
#: 声明词必须与指针本身相邻——同行别处的声明（包括上一个指针的尾注）不能替它背书。
#: 认两种约定：指针之后的小窗口内有括注（`x`（本机证据，不入库））；或紧邻其前的引导词
#: （gitignored `x` / 不入库：`x`）。同行其他位置的一律不算。
_DECLARATION_AFTER_WINDOW = 40
_DECLARATION_BEFORE_RE = re.compile(
    r"(?:gitignored|git-ignored|本机证据|不入库|未入库)\s*[:：]?\s*$", re.IGNORECASE
)


@dataclass(frozen=True)
class Pointer:
    doc: str
    line: int
    raw: str
    path: str
    test: str | None
    verdict: str
    detail: str = ""


def tracked_files() -> set[str]:
    """仓库文件集合：已跟踪 + 未跟踪但未被 .gitignore 排除（即 `git add -A` 会纳入的文件）。

    被 .gitignore 排除的本机证据（artifacts/、.verify/、生产 env）不在其中——它们只在
    某台机器上存在，不是第三方可取得的证据。
    """
    result = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=REPO, capture_output=True, text=True, encoding="utf-8", check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git ls-files 失败（exit {result.returncode}）：{result.stderr.strip()}")
    return {entry for entry in result.stdout.split("\0") if entry}


def basename_index(tracked: set[str]) -> dict[str, list[str]]:
    index: dict[str, list[str]] = {}
    for path in tracked:
        index.setdefault(path.rsplit("/", 1)[-1], []).append(path)
    return index


def default_docs() -> list[str]:
    docs = list(DEFAULT_DOCS)
    audit_dir = REPO / AUDIT_DIR
    if audit_dir.is_dir():
        docs.extend(
            f"{AUDIT_DIR}/{entry.name}" for entry in sorted(audit_dir.glob("*.md"))
        )
    return docs


def top_level_directories(tracked: set[str]) -> frozenset[str]:
    return frozenset(path.split("/", 1)[0] for path in tracked if "/" in path)


def is_path_pointer(token: str, top_level: frozenset[str] = frozenset()) -> bool:
    """反引号片段是否形如仓库路径/文件（排除 URL、API 路由、shell 片段、glob）。"""
    if not token or token[0] in "-+:/":  # 命令行开关、API 路由、`://` 片段
        return False
    if any(ch in _NON_PATH_CHARACTERS for ch in token):
        return False
    if any(sep in token for sep in (" ", "\t", "…", "..")):
        return False
    segments = token.split("/")
    if len(segments) > 1 and all(seg.startswith(".") and len(seg) <= 7 for seg in segments):
        return False  # 扩展名列表（如 .cer/.p7b/.p12），不是路径
    lowered = token.lower()
    if lowered.startswith(("http", "www.", "github.com")) or re.match(r"^[a-z]:[\\/]", lowered):
        return False
    first_segment = token.split("/", 1)[0]
    if "/" in token and (first_segment in top_level or first_segment.startswith(".")):
        return True  # 仓库根相对路径（含无扩展名文件、目录、本机隐藏目录如 .verify/）
    return bool(
        _EXTENSION_RE.search(token)
        and token.rsplit(".", 1)[-1].lower() in {ext.lstrip(".") for ext in CODE_EXTENSIONS}
    )


def normalize(token: str) -> tuple[str, str | None]:
    """去尾部标点与行号引用；拆出 ``file::test`` 的测试名。"""
    cleaned = token.strip().rstrip(_TRAILING_PUNCTUATION)
    cleaned = _LINE_REF_RE.sub("", cleaned)
    test: str | None = None
    if "::" in cleaned:
        cleaned, _, test_part = cleaned.partition("::")
        if test_part:
            test = test_part.split("::")[-1]
    return cleaned.removeprefix("./"), test


def _file_defines(path: str, test: str) -> bool:
    source = (REPO / path).read_text(encoding="utf-8", errors="replace")
    return re.search(
        rf"^\s*(?:async\s+)?(?:def|class)\s+{re.escape(test)}\b", source, re.MULTILINE
    ) is not None


def classify(doc: str, line_no: int, token: str, line_text: str,
             tracked: set[str], index: dict[str, list[str]],
             top_level: frozenset[str] = frozenset(), *,
             before: str = "", after: str = "", previous: str = "") -> Pointer | None:
    """判定一个反引号片段。before/after 是片段前后的同行文本，previous 是上一个非空行（识别分支名）。"""
    if not is_path_pointer(token, top_level):
        return None
    path, test = normalize(token)
    if not path:
        return None
    if _BRANCH_BEFORE_RE.search(before) or _BRANCH_AFTER_RE.match(after):
        return None  # 「分支 `docs/...`」是 git 分支名，不是文件路径
    declared_local = any(marker in after[:_DECLARATION_AFTER_WINDOW] for marker in LOCAL_EVIDENCE_MARKERS) \
        or bool(_DECLARATION_BEFORE_RE.search(before))
    declared_external = any(marker in line_text for marker in EXTERNAL_MARKERS)
    if BRANCH_NAME_RE.match(path) and not any(
        entry.startswith("docs/evidence/" + path.removeprefix("docs/")) for entry in tracked
    ) and _BRANCH_WINDOW_RE.search(previous[-120:] + before[-80:] + after[:40]):
        return None  # 本行或上一行提到「分支」且无同名证据目录的 docs/… 是历史切片分支名，不是路径
    if declared_local and path not in tracked and not any(
        entry.startswith(path.rstrip("/") + "/") for entry in tracked
    ):
        # 紧邻声明「不入库」的指针不再追究：无论它是本机证据、已删除文件还是同名歧义
        return Pointer(doc, line_no, token, path, test, "ok-declared-local", "本机证据（未入库）")

    def verdict_for(resolved: str, kind: str) -> Pointer:
        detail = "" if resolved == path else f"解析为 {resolved}"
        if test and not _file_defines(resolved, test):
            return Pointer(doc, line_no, token, path, test, "test-missing", f"{resolved} 无 def/class {test}")
        return Pointer(doc, line_no, token, path, test, kind, detail)

    directory = path.rstrip("/") + "/"
    if path.endswith("/") or any(entry.startswith(directory) for entry in tracked):
        if any(entry.startswith(directory) for entry in tracked):
            return Pointer(doc, line_no, token, path, None, "ok-root")
        kind = "ok-declared-local" if declared_local else "dangling"
        return Pointer(doc, line_no, token, path, None, kind)
    if path in tracked:
        return verdict_for(path, "ok-root")
    if (REPO / path).exists():
        kind = "ok-declared-local" if declared_local else "untracked"
        return Pointer(doc, line_no, token, path, test, kind, "磁盘存在但未入库")
    candidates = index.get(path.rsplit("/", 1)[-1], [])
    if len(candidates) == 1:
        return verdict_for(candidates[0], "ok-unique-basename")
    if len(candidates) > 1:
        return Pointer(doc, line_no, token, path, test, "ambiguous-basename",
                       "同名入库文件：" + ", ".join(sorted(candidates)[:4]))
    # 干净检出里本机文件不存在：已在本行如实声明 = 本机证据，否则 = 悬空
    if declared_local:
        return Pointer(doc, line_no, token, path, test, "ok-declared-local", "本机证据（未入库）")
    if declared_external:
        return Pointer(doc, line_no, token, path, test, "ok-external", "声明为外部仓库路径")
    if "/" in path:
        return Pointer(doc, line_no, token, path, test, "dangling", "仓库内无此文件/目录")
    return Pointer(doc, line_no, token, path, test, "basename-untracked", "裸文件名，仓库内无入库同名文件")


def check_doc(doc: str, tracked: set[str], index: dict[str, list[str]]) -> list[Pointer]:
    lines = (REPO / doc).read_text(encoding="utf-8").splitlines()
    top_level = top_level_directories(tracked)
    pointers: list[Pointer] = []
    previous = ""
    for line_no, line_text in enumerate(lines, start=1):
        for match in _TOKEN_RE.finditer(line_text):
            pointer = classify(
                doc, line_no, match.group(1), line_text, tracked, index, top_level,
                before=line_text[: match.start()], after=line_text[match.end():], previous=previous,
            )
            if pointer:
                pointers.append(pointer)
        if line_text.strip():
            previous = line_text
    return pointers


def summarize(pointers: list[Pointer]) -> dict[str, object]:
    counts = Counter(pointer.verdict for pointer in pointers)
    return {
        "total": len(pointers),
        "verdicts": dict(sorted(counts.items())),
        "failing": [asdict(pointer) for pointer in pointers if pointer.verdict in _FAILING],
    }


def check_docs(docs: list[str], tracked: set[str], index: dict[str, list[str]]) -> dict[str, dict[str, object]]:
    """逐文档检查并汇总；不存在的文档记为 unreadable（计失败）。"""
    results: dict[str, dict[str, object]] = {}
    for doc in docs:
        if doc not in tracked:
            results[doc] = {"total": 0, "verdicts": {}, "failing": [
                {"verdict": "unreadable", "path": doc, "detail": "文档未入库或不存在"}]}
            continue
        results[doc] = summarize(check_doc(doc, tracked, index))
    return results


def print_report(results: dict[str, dict[str, object]]) -> None:
    for doc, summary in results.items():
        counts = summary["verdicts"]
        status = "FAIL" if summary["failing"] else "ok"
        print(f"[{status}] {doc}  指针 {summary['total']}  {counts}")
        for pointer in summary["failing"]:
            suffix = f"::{pointer['test']}" if pointer["test"] else ""
            print(f"    L{pointer['line']}  {pointer['verdict']:18s} {pointer['path']}{suffix}"
                  f"  {pointer['detail']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs", nargs="*", default=None, help="受检文档（缺省：证据文档 + docs/audit）")
    parser.add_argument("--json", action="store_true", help="输出 JSON（供门禁/报告引用）")
    args = parser.parse_args(argv)

    tracked = tracked_files()
    index = basename_index(tracked)
    results = check_docs(list(args.docs or default_docs()), tracked, index)
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=1))
    else:
        print_report(results)
    return 1 if any(entry["failing"] for entry in results.values()) else 0


if __name__ == "__main__":
    raise SystemExit(main())
