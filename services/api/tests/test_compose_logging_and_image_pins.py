r"""compose 容器日志轮转 + 镜像引用固定（静态/渲染双面契约，零容器改动）。

- 日志轮转：主 compose 每个服务都带 json-file 轮转上限（max-size / max-file）。
  json-file 默认不限大小，长驻服务会把宿主磁盘慢慢写满。
- 镜像引用：主 compose 不允许浮动 tag ``:latest``；livekit 按 digest 固定
  （固定的是当时生产在跑的 v1.13.6），与 restore preflight 的
  REGISTRY_IMAGE_ANCHORS 精确匹配（交叉锁定）。

有 Docker CLI 时经 ``docker compose config`` 渲染断言（不启动任何容器）；
没有时回退 PyYAML 静态解析（CI 可跑）。
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
COMPOSE_FILE = REPO_ROOT / "infra" / "docker-compose.yml"
LONG_RUNNING_SERVICES = ("postgres", "redis", "minio", "api", "livekit", "web", "searxng")
ROTATION = {"driver": "json-file", "options": {"max-size": "20m", "max-file": "5"}}
LIVEKIT_DIGEST = "sha256:e37d68f172556d02aa77968b9fc55ef481468c0315fa38e4fa6c56ce72e3a815"
LIVEKIT_IMAGE = f"livekit/livekit-server@{LIVEKIT_DIGEST}"
DIGEST_REFERENCE = re.compile(r"^[a-z0-9._/-]+@sha256:[0-9a-f]{64}$")


def _compose_available() -> bool:
    return shutil.which("docker") is not None and COMPOSE_FILE.is_file()


def _render(profile: str | None) -> dict:
    cmd = ["docker", "compose", "-f", str(COMPOSE_FILE)]
    if profile:
        cmd += ["--profile", profile]
    cmd += ["config", "--format", "json"]
    result = subprocess.run(
        cmd, check=False, capture_output=True, text=True, encoding="utf-8", timeout=120,
    )
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def _static_yaml_services() -> dict[str, dict]:
    yaml = pytest.importorskip("yaml", reason="PyYAML 不可用——跳过静态回退断言")
    model = yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8"))
    assert isinstance(model, dict) and isinstance(model.get("services"), dict)
    return model["services"]


@pytest.mark.skipif(not _compose_available(), reason="需要 docker compose CLI")
@pytest.mark.parametrize("profile", [None, "local", "hybrid", "cloud", "search"])
def test_rendered_every_service_has_bounded_logs(profile) -> None:
    """docker compose config 渲染：每个服务 json-file 且 20m × 5（五形态全覆盖）。"""
    services = _render(profile)["services"]
    assert services, "渲染结果没有服务"
    for name, body in services.items():
        assert body.get("logging") == ROTATION, f"服务 {name} logging={body.get('logging')!r}"


def test_static_yaml_every_service_has_bounded_logs() -> None:
    """无 Docker CLI 的静态回退：七个长驻服务的 logging（YAML 锚点展开后）都是 20m × 5。"""
    services = _static_yaml_services()
    assert set(services) == set(LONG_RUNNING_SERVICES)
    for name, body in services.items():
        assert body.get("logging") == ROTATION, f"服务 {name} logging={body.get('logging')!r}"


def test_static_yaml_logging_anchor_is_bounded_json_file() -> None:
    """锚点本体：json-file 驱动 + 有上限的 max-size / max-file（不是「写了但没限」）。"""
    yaml = pytest.importorskip("yaml", reason="PyYAML 不可用")
    model = yaml.safe_load(COMPOSE_FILE.read_text(encoding="utf-8"))
    logging = model["x-logging"]
    assert logging["driver"] == "json-file"
    assert logging["options"]["max-file"] == "5"
    size = logging["options"]["max-size"]
    match = re.fullmatch(r"(\d+)([kmg])", size.lower())
    assert match, f"max-size 形状非法: {size!r}"
    per_file_mb = int(match.group(1)) * {"k": 1 / 1024, "m": 1, "g": 1024}[match.group(2)]
    files = int(logging["options"]["max-file"])
    total_mb = len(LONG_RUNNING_SERVICES) * files * per_file_mb
    assert per_file_mb > 0 and files > 0, "轮转上限必须为正"
    assert total_mb <= 2048, f"七个服务日志合计上限 {total_mb:.0f}MB 超出 2GB 预算"


def test_static_yaml_no_floating_latest_tag() -> None:
    """主 compose 的镜像引用不允许 `:latest`——一次 pull 就可能悄悄换掉生产组件。"""
    services = _static_yaml_services()
    for name, body in services.items():
        image = body.get("image")
        if image is None:  # 仅 build 的服务由构建产出，不在此约束内
            continue
        assert not image.endswith(":latest"), f"服务 {name} 使用浮动 tag: {image}"


def test_static_yaml_livekit_is_digest_pinned() -> None:
    """livekit 镜像 = 仓库 + digest（固定时生产在跑的 v1.13.6）；升级 = 显式改 digest。"""
    services = _static_yaml_services()
    image = services["livekit"]["image"]
    assert image == LIVEKIT_IMAGE
    assert DIGEST_REFERENCE.match(image), image


def test_livekit_pin_cross_locked_with_restore_preflight_and_drift_watch_fixture() -> None:
    """restore preflight 的 registry 锚点与 drift-watch 测试夹具都精确等于 compose 的 livekit 引用
    （preflight 用 `docker image inspect <引用>` 判本地缺失——字符串不一致就会误报）。"""
    import importlib.util

    script = REPO_ROOT / "tools" / "ops" / "production_restore_preflight.py"
    spec = importlib.util.spec_from_file_location("restore_preflight_for_pin_xlock", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    assert LIVEKIT_IMAGE in module.REGISTRY_IMAGE_ANCHORS
    assert not any(ref.endswith(":latest") for ref in module.REGISTRY_IMAGE_ANCHORS)

    fixture = (REPO_ROOT / "services" / "api" / "tests" / "test_production_drift_watch.py").read_text(
        encoding="utf-8"
    )
    assert f'"livekit": "{LIVEKIT_IMAGE}"' in fixture
    assert "livekit/livekit-server:latest" not in fixture
