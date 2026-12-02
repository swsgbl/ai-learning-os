"""M7-04 License report: four-section license report tests.

- dependencies: requirements parsing + real environment license metadata
  (uninstalled/missing metadata -> UNKNOWN honestly; PEP 639 License-Expression
  read first, as the license of every declared package must be known);
- web: package.json declared + node_modules measured (honest when absent);
- models: Settings slot provenance (not_configured honestly);
- content sources / derived objects: source license_state, resource license
  snapshot, import-draft admission snapshot.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from app.ops.license_report import (
    UNKNOWN,
    _is_spdx_expression,
    build_license_report,
    collect_api_dependencies,
    collect_model_slots,
    collect_web_dependencies,
    license_of,
    parse_requirements,
)

SQLITE_URL = "sqlite+aiosqlite:///:memory:"

_REAL_REQUIREMENTS = Path(__file__).resolve().parents[1] / "requirements.txt"


def _write_dist_info(folder: Path, name: str, version: str, fields: dict[str, object]) -> None:
    """在 folder 下放一个只有 METADATA 的裸 dist-info 目录（真实 wheel 的元数据就是这个格式）。"""
    lines = ["Metadata-Version: 2.4", f"Name: {name}", f"Version: {version}"]
    for key, value in fields.items():
        values = value if isinstance(value, list) else [value]
        lines.extend(f"{key}: {item}" for item in values)
    info = folder / f"{name.replace('-', '_')}-{version}.dist-info"
    info.mkdir(parents=True)
    (info / "METADATA").write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_parse_requirements_strips_noise() -> None:
    text = (
        "# comment\n"
        "fastapi>=0.118,<0.119  # inline comment\n"
        "-r other.txt\n"
        "boto3>=1.35\n"
        "python_multipart>=0.0.20\n"
    )
    assert parse_requirements(text) == ["fastapi", "boto3", "python-multipart"]


def test_license_of_real_and_missing_package() -> None:
    version, lic = license_of("fastapi")
    assert version is not None
    assert lic and lic != UNKNOWN
    # uninstalled -> (None, None), caller marks UNKNOWN honestly
    assert license_of("not-a-real-package-xyz") == (None, None)


@pytest.mark.parametrize("expression", [
    "MIT", "Apache-2.0", "Apache-2.0 OR BSD-3-Clause",
    "GPL-3.0-only WITH GCC-exception-3.1",
    "(MIT OR Apache-2.0) AND ISC", "((MIT))", "LicenseRef-Something",
    "MIT AND (Apache-2.0 OR LicenseRef-Proprietary WITH Vendor-exception-1.0)",
    "mit or apache-2.0",  # PEP 639：运算符读的时候不分大小写
])
def test_is_spdx_expression_accepts_valid_expressions(expression: str) -> None:
    assert _is_spdx_expression(expression)


@pytest.mark.parametrize("text", [
    "", "   ", "MIT OR", "AND MIT", "MIT MIT", "(MIT", "MIT)", "MIT AND (Apache-2.0",
    ")", "MIT WITH", "MIT (Apache-2.0)",
    # 自由文本：没有运算符的并列词、说明性文字都不是表达式
    "see LICENSE file", "Dual licensed", "Proprietary. All rights reserved.",
    "MIT License (see LICENSE.txt)", "MIT/", "MIT\nOR", "MIT ✔",
    # 非法字符出现在该放标识符的位置（开头 / 运算符之后 / 括号里）
    "?", "MIT OR ©", "Apache-2.0 AND (℗)", "©",
])
def test_is_spdx_expression_rejects_free_text_and_broken_syntax(text: str) -> None:
    assert not _is_spdx_expression(text)


def test_license_of_reads_pep639_expression_without_legacy_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    """pydantic / sqlalchemy / asyncpg / alembic / livekit / pyjwt 的 wheel 就是这种元数据：
    只有 License-Expression，没有 License 字段也没有 License 分类器。"""
    _write_dist_info(tmp_path, "pep639-demo", "1.0", {"License-Expression": "MIT OR Apache-2.0"})
    monkeypatch.syspath_prepend(str(tmp_path))
    assert license_of("pep639-demo") == ("1.0", "MIT OR Apache-2.0")


def test_license_expression_wins_over_legacy_fields_and_unfolds(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    _write_dist_info(tmp_path, "expr-first", "2.0", {
        "License-Expression": "GPL-3.0-only WITH\n  GCC-exception-3.1",
        "License": "GPL, see LICENSE file",
        "Classifier": ["License :: OSI Approved :: GNU General Public License v3 (GPLv3)"],
    })
    monkeypatch.syspath_prepend(str(tmp_path))
    # 邮件头折行（续行以空白开头）要还原成单行表达式
    assert license_of("expr-first") == ("2.0", "GPL-3.0-only WITH GCC-exception-3.1")


@pytest.mark.parametrize("legacy, expected", [
    ({"Classifier": ["License :: OSI Approved :: MIT License"]}, "MIT License"),
    ({"License": "Something custom"}, "Something custom"),
    ({}, UNKNOWN),
])
def test_invalid_license_expression_falls_back_to_legacy_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, legacy: dict[str, object], expected: str,
) -> None:
    _write_dist_info(tmp_path, "expr-bad", "3.0", {"License-Expression": "see the LICENSE file", **legacy})
    monkeypatch.syspath_prepend(str(tmp_path))
    assert license_of("expr-bad") == ("3.0", expected)


def test_collect_api_dependencies_real_requirements() -> None:
    requirements = Path(__file__).resolve().parents[1] / "requirements.txt"
    deps = collect_api_dependencies(requirements.read_text(encoding="utf-8"))
    assert deps, "no dependencies parsed from requirements.txt"
    fastapi = next(d for d in deps if d["name"] == "fastapi")
    assert fastapi["installed"] is True
    assert fastapi["version"] is not None
    assert fastapi["license"] != UNKNOWN
    # structure complete for every declared package; packages whose wheel metadata
    # carries no license at all are honestly UNKNOWN
    assert all(set(d) == {"name", "version", "license", "installed"} for d in deps)
    assert all(d["installed"] is True for d in deps)


def test_collect_api_dependencies_real_requirements_licenses_all_known() -> None:
    """声明的依赖，许可证必须全部读得到。M7-04 上线起 pydantic 等包就因为工具只读
    License 字段/分类器而被记成 UNKNOWN（2026-12 生产 7/20）；再有包的许可证读不到，
    要在这里显式决定是修工具还是登记例外，而不是让清单悄悄少报。"""
    deps = collect_api_dependencies(_REAL_REQUIREMENTS.read_text(encoding="utf-8"))
    unknown = [d["name"] for d in deps if d["license"] == UNKNOWN]
    assert unknown == [], f"许可证未知的依赖: {unknown}"


def test_collect_web_dependencies(tmp_path: Path) -> None:
    web = tmp_path / "web"
    (web / "node_modules" / "left-pad").mkdir(parents=True)
    (web / "node_modules" / "left-pad" / "package.json").write_text(
        json.dumps({"license": "MIT"}), encoding="utf-8"
    )
    (web / "node_modules" / "no-meta").mkdir(parents=True)
    (web / "package.json").write_text(json.dumps({
        "dependencies": {"left-pad": "^1.0.0"},
        "devDependencies": {"no-meta": "^2.0.0"},
    }), encoding="utf-8")
    result = collect_web_dependencies(web)
    assert result["status"] == "ok"
    by_name = {p["name"]: p for p in result["packages"]}
    assert by_name["left-pad"] == {
        "name": "left-pad", "declared_range": "^1.0.0",
        "license": "MIT", "installed": True,
    }
    assert by_name["no-meta"]["installed"] is False
    assert by_name["no-meta"]["license"] == UNKNOWN


def test_collect_web_dependencies_missing_dir(tmp_path: Path) -> None:
    result = collect_web_dependencies(tmp_path / "nope")
    assert result["status"] == "unavailable"
    assert result["packages"] == []


def test_collect_model_slots_not_configured_honest() -> None:
    s = Settings(_env_file=None)
    slots = {r["slot"]: r["value"] for r in collect_model_slots(s)}
    assert slots["llm"] == "not_configured"
    assert slots["asr_cloud_model"] == "not_configured"
    assert slots["rubric_judge"] == "keyword"


def test_build_license_report_structure() -> None:
    report = build_license_report(
        dependencies=[{"name": "fastapi", "version": "0.118.3", "license": "MIT", "installed": True}],
        web={"status": "ok", "note": None, "packages": []},
        model_slots=[{"slot": "rubric_judge", "value": "keyword"}],
        content_sources=[{"id": "src_x", "license_state": "OPEN_LICENSE"}],
        resources=[{"id": "res_x", "license_state": "OPEN_LICENSE"}],
        course_import_drafts=[{
            "id": "d1", "status": "approved",
            "source_license_state": "OPEN_LICENSE",
            "reuse_admission": "ATTRIBUTION_REQUIRED",
        }],
    )
    assert set(report) >= {"dependencies", "models", "content_sources", "derived_objects"}
    draft = report["derived_objects"]["course_import_drafts"][0]
    assert draft["reuse_admission"] == "ATTRIBUTION_REQUIRED"


def test_license_report_endpoint_requires_database() -> None:
    with TestClient(create_app(None)) as client:
        assert client.get("/api/v1/license/report").status_code == 503


def test_license_report_endpoint_end_to_end() -> None:
    with TestClient(create_app(SQLITE_URL)) as client:
        src = client.post("/api/v1/sources", json={
            "id": "src_lr_e2e",
            "name": "license report e2e",
            "source_type": "oer",
            "license_state": "OPEN_LICENSE",
            "homepage": "https://example.edu/lr",
        })
        assert src.status_code == 201, src.text
        up = client.post(
            "/api/v1/resources/upload",
            files={"file": ("doc.json", b"license report e2e content", "application/json")},
            data={"source_id": "src_lr_e2e", "title": "e2e doc"},
        )
        assert up.status_code == 201, up.text
        rid = up.json()["id"]
        draft = client.post("/api/v1/courses/import-drafts", json={"resource_id": rid})
        assert draft.status_code == 201, draft.text

        resp = client.get("/api/v1/license/report")
        assert resp.status_code == 200, resp.text
        body = resp.json()
        assert set(body) >= {"dependencies", "models", "content_sources", "derived_objects"}
        assert body["dependencies"]["api"], "api deps empty"
        assert body["dependencies"]["web"]["status"] == "ok"
        assert body["models"]
        src_row = next(s for s in body["content_sources"] if s["id"] == "src_lr_e2e")
        assert src_row["license_state"] == "OPEN_LICENSE"
        res_row = next(r for r in body["derived_objects"]["resources"] if r["id"] == rid)
        assert res_row["license_state"] == "OPEN_LICENSE"
        assert res_row["source_id"] == "src_lr_e2e"
        d_row = next(d for d in body["derived_objects"]["course_import_drafts"]
                     if d["id"] == draft.json()["id"])
        assert d_row["source_license_state"] == "OPEN_LICENSE"
        assert d_row["reuse_admission"] == "ATTRIBUTION_REQUIRED"
