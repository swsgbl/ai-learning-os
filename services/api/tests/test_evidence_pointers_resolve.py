"""独立复核 2026-12 轨道 B：证据文档指针必须机检可解析（CI 门禁）。

证据表里每个反引号路径/测试名指针都必须能解析到入库文件；只在某台机器上存在的
证据必须在同一行显式标注「不入库/本机」，否则第三方无法复核对应主张
（ISO 19011:2018 cl.4「Audit evidence should be verifiable」）。
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_evidence_pointers.py"
_spec = importlib.util.spec_from_file_location("check_evidence_pointers", _SCRIPT)
mod = importlib.util.module_from_spec(_spec)
sys.modules["check_evidence_pointers"] = mod
_spec.loader.exec_module(mod)

_TRACKED = mod.tracked_files()
_INDEX = mod.basename_index(_TRACKED)
_TOP_LEVEL = mod.top_level_directories(_TRACKED)


def test_default_evidence_docs_have_no_unresolvable_pointers() -> None:
    """门禁：证据文档 + docs/audit 零不可解析指针（悬空/未入库未声明/同名歧义/测试名缺失）。"""
    results = mod.check_docs(mod.default_docs(), _TRACKED, _INDEX)
    failing = {
        doc: [(pointer["line"], pointer["verdict"], pointer["path"]) for pointer in summary["failing"]]
        for doc, summary in results.items()
        if summary["failing"]
    }
    assert not failing, f"证据指针不可解析（第三方无法复核对应主张）：{failing}"


def test_every_default_doc_is_tracked_and_non_empty() -> None:
    """受检文档自身必须入库且至少含一个指针——空集合恒绿等于没有门禁。"""
    for doc in mod.default_docs():
        assert doc in _TRACKED, doc
    results = mod.check_docs(mod.default_docs(), _TRACKED, _INDEX)
    assert all(summary["total"] > 0 for summary in results.values())


def test_path_pointer_recognition_excludes_non_paths() -> None:
    """URL、API 路由、shell 片段、glob、环境变量名、版本串都不是路径指针。"""
    top_level = frozenset({"services", "docs", "infra"})
    for token in (
        "https://example.com/a.py", "/api/v1/learning", "://", "npm run test", "*.py", "a/…/b.py",
        "AIOS_PG_TEST_URL", "fsrs-py-6.3", "=/aios", "0→100", "$HOME/x.py", "M16-001",
    ):
        assert not mod.is_path_pointer(token, top_level), token
    for token in (
        "services/api/app/domain/mastery.py", "docs/audit/x.md", "test_x.py",
        "infra/env.production-recovery", ".verify/m14-1/", "services/api",
    ):
        assert mod.is_path_pointer(token, top_level), token


def test_normalize_strips_line_refs_and_splits_test_names() -> None:
    """尾部标点与行号引用被剥离；``file::test`` 拆出测试名（取最后一段）。"""
    assert mod.normalize("services/a.py:12") == ("services/a.py", None)
    assert mod.normalize("services/a.py#L3-L9,") == ("services/a.py", None)
    assert mod.normalize("./services/a.py") == ("services/a.py", None)
    assert mod.normalize("tests/t.py::TestX::test_y") == ("tests/t.py", "test_y")


def test_classify_verdicts(tmp_path, monkeypatch) -> None:
    """七种判定的最小复现：入库/唯一同名/同名歧义/悬空/未入库/已声明本机/测试名缺失。"""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "a.md").write_text("x", encoding="utf-8")
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "mod.py").write_text("def test_ok() -> None:\n    pass\n", encoding="utf-8")
    (tmp_path / "pkg" / "other").mkdir()
    (tmp_path / "pkg" / "other" / "dup.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "dup.py").write_text("", encoding="utf-8")
    (tmp_path / "pkg" / "local.png").write_bytes(b"")
    monkeypatch.setattr(mod, "REPO", tmp_path)
    tracked = {"docs/a.md", "pkg/mod.py", "pkg/other/dup.py", "pkg/dup.py"}
    index = mod.basename_index(tracked)
    top_level = mod.top_level_directories(tracked)

    def verdict(token: str, line_text: str | None = None) -> str:
        text = line_text or f"`{token}`"
        quoted = f"`{token}`"
        start = text.index(quoted)
        pointer = mod.classify(
            "docs/a.md", 1, token, text, tracked, index, top_level,
            before=text[:start], after=text[start + len(quoted):],
        )
        assert pointer is not None, token
        return pointer.verdict

    assert verdict("pkg/mod.py") == "ok-root"
    assert verdict("pkg/mod.py::test_ok") == "ok-root"
    assert verdict("pkg/mod.py::test_missing") == "test-missing"
    assert verdict("mod.py") == "ok-unique-basename"
    assert verdict("dup.py") == "ambiguous-basename"
    assert verdict("pkg/absent.py") == "dangling"
    assert verdict("generated.json") == "basename-untracked"
    assert verdict("pkg/local.png") == "untracked"
    assert verdict("pkg/local.png", "`pkg/local.png`（本机证据，不入库）") == "ok-declared-local"
    # 干净检出（CI）里本机文件不存在：已声明仍为本机证据，未声明即悬空
    assert verdict("pkg/gone.png", "`pkg/gone.png`（本机证据，不入库）") == "ok-declared-local"
    assert verdict("pkg/gone.png") == "dangling"
    # 声明必须与指针本身相邻：同行别处的「不入库」（包括上一个指针的尾注）不能替它背书
    assert verdict("pkg/gone.png", "`.verify/x/`（不入库）…… `pkg/gone.png`") == "dangling"
    assert verdict("pkg/gone.png", "`.verify/x/`（不入库）；`pkg/gone.png`") == "dangling"
    assert verdict("pkg/gone.png", "`.verify/x/` 不入库；`pkg/gone.png`") == "dangling"
    # 认两种约定：指针之后的括注，或紧邻其前的引导词
    assert verdict("pkg/gone.png", "gitignored `pkg/gone.png`") == "ok-declared-local"
    assert verdict("pkg/gone.png", "不入库：`pkg/gone.png`") == "ok-declared-local"
    # 邻近（本行或上一行）提到「分支」且无同名证据目录的 docs/… 是 git 分支名，不是路径
    branch_args = ("docs/m14-9-ledger-backfill", "docs/m14-9-ledger-backfill`，基于 main", tracked, index, top_level)
    assert mod.classify("docs/a.md", 1, branch_args[0], "分支 `docs/m14-9-ledger-backfill`", tracked, index,
                        top_level, before="分支 ", after="，基于 main") is None
    assert mod.classify("docs/a.md", 2, *branch_args, before="  ", after="`，基于 main",
                        previous="M14-9 docs-only 切片（分支") is None
    # 没有「分支」上下文、也没有同名证据目录的 docs/… 仍按悬空处理（防止把写错的证据目录当分支名放过）
    assert mod.classify("docs/a.md", 2, "docs/m14-9-ledger-backfill", "`docs/m14-9-ledger-backfill`",
                        tracked, index, top_level).verdict == "dangling"
    # 扩展名列表不是路径
    assert mod.is_path_pointer(".cer/.p7b/.p12", top_level) is False
    # 声明为外部仓库的路径
    assert verdict("cosyvoice/utils/onnx.py", "外部仓库 `cosyvoice/utils/onnx.py`") == "ok-external"
    assert verdict("pkg/") == "ok-root"
    assert verdict("pkg/absent/") == "dangling"
