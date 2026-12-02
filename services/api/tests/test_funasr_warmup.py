r"""tools/voice/funasr_warmup.py 契约测试：FunASR 启动预热的全部判定分支（不触网）。

aios-funasr.service 的 ExecStartPost 调用它：等 /health 200 → 用仓库自带的语音样本
发一次转写 → 核对文本（判据是「已知音频 → 已知文本」，不只是 HTTP 200）。

覆盖：HTTP 经可注入 opener 伪造（就绪 / 连接拒绝 / 503 / 超时 / 500 / 文本不符），
时间经假时钟注入（轮询次数、超时判定均为确定性）；样本文件的格式与内容指纹；
零代理 opener 契约；CLI 参数拒绝。
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import threading
import urllib.error
import urllib.request
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Self

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
WARMUP = REPO_ROOT / "tools" / "voice" / "funasr_warmup.py"
SAMPLE = REPO_ROOT / "tools" / "voice" / "funasr_warmup_sample.wav"
#: 样本内容指纹：本机 CosyVoice 合成的「预热完成。」（16 kHz 单声道 16-bit，1.76 s）。
#: 换样本必须同步改 SAMPLE_TEXT 并重新实证识别结果——这里是防无意替换的闸。
SAMPLE_SHA256 = "bc73bdef73aebfb01dd8feeafd0faad65a841c3e975e2471597d80437cfc5d0f"


def _load_warmup():
    spec = importlib.util.spec_from_file_location("funasr_warmup_under_test", WARMUP)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


fw = _load_warmup()


#: 轮询上限：被测代码若丢了超时判定，假时钟下的循环永远不会自己停——到这里直接判失败，
#: 而不是让整个测试会话挂死（突变检查实证：去掉 deadline 判定会让用例死循环）
MAX_FAKE_SLEEPS = 5000


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        assert len(self.sleeps) < MAX_FAKE_SLEEPS, "被测代码在假时钟下轮询不止——超时判定丢失？"
        self.sleeps.append(seconds)
        self.now += seconds


class FakeResponse:
    def __init__(self, code: int, body: object) -> None:
        self.status = code
        self._body = json.dumps(body).encode() if body is not None else b"not-json"

    def read(self, size: int = -1) -> bytes:
        return self._body

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        return None


REFUSED = urllib.error.URLError(ConnectionRefusedError(111, "Connection refused"))
HEALTH_OK = (200, {"status": "ok", "device": "cpu", "models_loaded": ["sensevoice"]})
TEXT_OK = (200, {"text": "预热完成"})
SAMPLE_BYTES = SAMPLE.read_bytes()


class FakeOpener:
    """health 按脚本逐次出结果（用尽后重复最后一项）；transcribe 固定一种结果。

    每项是 (code, body) 或要抛的异常。
    """

    def __init__(self, health: list[object], transcribe: object = TEXT_OK) -> None:
        self.health = list(health)
        self.transcribe = transcribe
        self.calls: list[tuple[str, str, bytes | None, float]] = []

    def open(self, request: urllib.request.Request, timeout: float = 0.0) -> FakeResponse:
        self.calls.append((request.get_method(), request.full_url, request.data, timeout))
        outcome = self.health.pop(0) if len(self.health) > 1 else self.health[0]
        if request.full_url.endswith("/v1/audio/transcriptions"):
            outcome = self.transcribe
        if isinstance(outcome, BaseException):
            raise outcome
        code, body = outcome  # type: ignore[misc]
        if code >= 400:
            raise urllib.error.HTTPError(request.full_url, code, "err", None, fp=io.BytesIO(json.dumps(body).encode()))
        return FakeResponse(code, body)


def run(opener: FakeOpener, **overrides) -> tuple[int, FakeClock, str]:
    out = io.StringIO()
    clock = FakeClock()
    kwargs = {"opener": opener, "clock": clock, "sleep": clock.sleep, "out": out}
    kwargs.update(overrides)
    code = fw.warmup("http://127.0.0.1:8010/", **kwargs)
    return code, clock, out.getvalue()


def posts(opener: FakeOpener) -> list[tuple[str, str, bytes | None, float]]:
    return [call for call in opener.calls if call[0] == "POST"]


# ---------- 样本与归一 ----------


def test_sample_file_is_sixteen_khz_mono_speech_with_pinned_fingerprint() -> None:
    assert hashlib.sha256(SAMPLE_BYTES).hexdigest() == SAMPLE_SHA256
    with wave.open(io.BytesIO(SAMPLE_BYTES)) as handle:
        assert (handle.getframerate(), handle.getnchannels(), handle.getsampwidth()) == (16000, 1, 2)
        frames = handle.readframes(handle.getnframes())
        duration = handle.getnframes() / handle.getframerate()
    assert 1.0 <= duration <= 3.0
    # 必须是真实语音：静音会被 fsmn-vad 整段跳过，ASR 模型根本不执行（预热等于没做）
    peak = max(abs(int.from_bytes(frames[i:i + 2], "little", signed=True)) for i in range(0, len(frames), 2))
    assert peak > 8000, peak


@pytest.mark.parametrize(
    "value, expected",
    [
        ("预热完成。", "预热完成"),
        (" 预热 完成 ", "预热完成"),
        ("预热完成!", "预热完成"),
        ("预热完成，", "预热完成"),
        ("", ""),
        (None, ""),
        (123, ""),
        ("ABC, def.", "abcdef"),
    ],
)
def test_normalize_text(value: object, expected: str) -> None:
    assert fw.normalize_text(value) == expected


# ---------- 真实回环端到端（仅 127.0.0.1 空闲端口；不触 8010/8011） ----------

PRODUCTION_PORTS = {8010, 8011}


class _FakeFunAsrHandler(BaseHTTPRequestHandler):
    """假 funasr-server：/health 前两次 503（模拟加载），之后 200；转写端点校验请求体后回固定文本。"""

    health_calls = 0
    last_transcribe_body: bytes | None = None

    def do_GET(self) -> None:  # 大写方法名为 BaseHTTPRequestHandler 分发约定
        type(self).health_calls += 1
        self._reply(503 if type(self).health_calls <= 2 else 200,
                    {"detail": "loading"} if type(self).health_calls <= 2 else {"status": "ok", "device": "cpu", "models_loaded": ["sensevoice"]})

    def do_POST(self) -> None:  # 大写方法名为 BaseHTTPRequestHandler 分发约定
        length = int(self.headers.get("Content-Length", "0"))
        type(self).last_transcribe_body = self.rfile.read(length)
        if self.headers.get("Content-Type", "").startswith("multipart/form-data") and SAMPLE_BYTES in type(self).last_transcribe_body:
            self._reply(200, {"text": "预热完成"})
        else:
            self._reply(400, {"detail": "bad multipart"})

    def _reply(self, code: int, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args: object) -> None:  # 测试静音
        return None


@pytest.fixture()
def fake_funasr_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _FakeFunAsrHandler)
    port = server.server_address[1]
    assert port not in PRODUCTION_PORTS, "假端点不得占用生产语音端口"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    _FakeFunAsrHandler.health_calls = 0
    _FakeFunAsrHandler.last_transcribe_body = None
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_real_loopback_end_to_end_ignores_proxy_environment(fake_funasr_server, monkeypatch) -> None:
    """真实 HTTP 全链路：503→503→200 轮询、multipart 被真实服务端收下、样本字节原样到达；
    且继承的代理环境变量不得劫持回环探测（本机实证过代答回环端口返回 502/RST）。"""
    port = fake_funasr_server.server_address[1]
    # 一个没人监听的回环端口当「代理」：走代理的 opener 会立刻连接被拒
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")
    monkeypatch.setenv("http_proxy", "http://127.0.0.1:9")
    url = f"http://127.0.0.1:{port}/health"
    # 对照组：同样的环境下，缺省 opener 确实会被代理劫持（否则下面的断言没有牙齿）
    with pytest.raises(OSError):
        urllib.request.build_opener().open(url, timeout=5)
    # opener 是在模块导入时构建的——必须在这个敌对环境里**重新加载**模块再测，
    # 否则拿的是导入时（无代理环境）建好的 opener，突变「改成读环境代理的缺省 opener」测不出来。
    # 不注入 opener（要测的正是模块自己的缺省 opener）；时钟注入，免得被代理劫持时真等 900 s。
    # --timeout 也收窄：正常路径 2 次轮询就绪；若 opener 被代理劫持，每次尝试都是一次真实的
    # 被拒连接（Windows 回环约 2 s），时限收窄后几十秒内就判失败而不是挂住
    hostile = _load_warmup()
    out = io.StringIO()
    clock = FakeClock()
    code = hostile.main(["--endpoint", f"http://127.0.0.1:{port}", "--timeout", "30"],
                        clock=clock, sleep=clock.sleep, stdout=out)
    assert code == hostile.EXIT_OK, out.getvalue()
    assert clock.sleeps == [hostile.HEALTH_POLL_SECONDS] * 2  # 503、503、200：真实服务端的状态序列
    log = out.getvalue()
    assert "health=HTTP 503; t+0s" in log and "ok: ready after" in log
    assert "[funasr-warmup] ok:" in log and "text='预热完成'" in log
    body = _FakeFunAsrHandler.last_transcribe_body
    assert body is not None and b'name="model"\r\n\r\nsensevoice\r\n' in body


# ---------- 主路径 ----------


def test_ready_immediately_then_warmup_transcription_passes() -> None:
    opener = FakeOpener([HEALTH_OK])
    code, clock, log = run(opener)
    assert code == fw.EXIT_OK
    get_calls = [call for call in opener.calls if call[0] == "GET"]
    assert [call[1] for call in get_calls] == ["http://127.0.0.1:8010/health"]
    (method, url, body, timeout), = posts(opener)
    assert method == "POST" and url == "http://127.0.0.1:8010/v1/audio/transcriptions"
    assert timeout == fw.WARMUP_REQUEST_TIMEOUT_SECONDS
    assert SAMPLE_BYTES in body
    assert b'name="model"\r\n\r\nsensevoice\r\n' in body
    assert b'name="file"; filename="warmup.wav"\r\nContent-Type: audio/wav\r\n\r\n' in body
    assert body.rstrip().endswith(b"--")  # 以 boundary 结束符收尾
    assert clock.sleeps == []  # 一次就绪，不轮询
    assert "[funasr-warmup] ok: ready after 0.0s, warmup request 0.00s, text='预热完成'" in log
    assert "device=cpu models_loaded=sensevoice" in log


def test_polls_until_ready_and_logs_state_changes_once() -> None:
    opener = FakeOpener([REFUSED, REFUSED, (503, {"detail": "loading"}), (503, {"detail": "loading"}), HEALTH_OK])
    code, clock, log = run(opener)
    assert code == fw.EXIT_OK
    assert clock.sleeps == [fw.HEALTH_POLL_SECONDS] * 4
    assert log.count("health unreachable (URLError)") == 1  # 同一状态不重复刷屏
    assert log.count("health=HTTP 503") == 1
    assert log.count("t+") == 2
    assert "ok:" in log


def test_gives_up_after_timeout_without_sending_transcription() -> None:
    opener = FakeOpener([REFUSED])
    code, clock, log = run(opener, timeout=60.0)
    assert code == fw.EXIT_FAILED
    assert posts(opener) == []
    # 时限 60 s、步长 2 s：每轮先探测、到点即判超时，再睡——共睡 30 次
    assert clock.sleeps == [fw.HEALTH_POLL_SECONDS] * 30
    assert "FAILED: not ready within 60s (health unreachable (URLError))" in log


# ---------- 预热请求失败 ----------


@pytest.mark.parametrize(
    "transcribe, needle",
    [
        ((500, {"detail": "boom"}), "FAILED: warmup transcription returned HTTP 500 after"),
        ((503, {"detail": "loading"}), "FAILED: warmup transcription returned HTTP 503 after"),
        (urllib.error.URLError(TimeoutError("timed out")), "FAILED: warmup transcription returned URLError after"),
        ((200, None), "FAILED: transcription mismatch"),  # 200 但响应体不是 JSON → 文本缺失，按不符处理
    ],
    ids=["http-500", "http-503", "network", "non-json-body"],
)
def test_transcription_failure_is_reported(transcribe: object, needle: str) -> None:
    code, _, log = run(FakeOpener([HEALTH_OK], transcribe=transcribe))
    assert code == fw.EXIT_FAILED
    assert needle in log
    assert "ok:" not in log


@pytest.mark.parametrize(
    "text",
    ["预热完毕", "", "今天天气不错", None],
    ids=["wrong", "empty", "unrelated", "missing"],
)
def test_transcription_mismatch_fails(text: object) -> None:
    """HTTP 200 但文本不对 = 模型没真正就绪——必须判失败，不能冒充预热成功。"""
    code, _, log = run(FakeOpener([HEALTH_OK], transcribe=(200, {"text": text})))
    assert code == fw.EXIT_FAILED
    assert "FAILED: transcription mismatch" in log and "expected '预热完成'" in log


def test_text_punctuation_and_whitespace_do_not_cause_false_failure() -> None:
    code, _, _ = run(FakeOpener([HEALTH_OK], transcribe=(200, {"text": "预热 完成。"})))
    assert code == fw.EXIT_OK


def test_missing_sample_fails_cleanly() -> None:
    opener = FakeOpener([HEALTH_OK])
    code, _, log = run(opener, sample_path=REPO_ROOT / "tools" / "voice" / "does-not-exist.wav")
    assert code == fw.EXIT_FAILED
    assert "FAILED: cannot read sample does-not-exist.wav: FileNotFoundError" in log
    assert posts(opener) == []


# ---------- CLI ----------


@pytest.mark.parametrize(
    "argv, needle",
    [
        (["--endpoint", "ftp://127.0.0.1:8010"], "invalid --endpoint"),
        (["--endpoint", "127.0.0.1:8010"], "invalid --endpoint"),
        (["--timeout", "0"], "--timeout must be positive"),
        (["--timeout", "-5"], "--timeout must be positive"),
    ],
    ids=["bad-scheme", "no-scheme", "zero-timeout", "negative-timeout"],
)
def test_cli_rejects_bad_arguments(argv: list[str], needle: str) -> None:
    out = io.StringIO()
    assert fw.main(argv, stdout=out) == fw.EXIT_USAGE
    assert needle in out.getvalue()


def test_cli_wires_dependencies_and_endpoint() -> None:
    """main → warmup：opener/时钟/输出原样透传；endpoint 尾部斜杠不影响 URL。"""
    opener = FakeOpener([HEALTH_OK])
    out = io.StringIO()
    clock = FakeClock()
    code = fw.main(["--endpoint", "http://127.0.0.1:18100/", "--model", "sensevoice", "--timeout", "30"],
                   opener=opener, clock=clock, sleep=clock.sleep, stdout=out)
    assert code == fw.EXIT_OK
    assert posts(opener)[0][1] == "http://127.0.0.1:18100/v1/audio/transcriptions"
    assert "ok:" in out.getvalue()


def test_cli_default_timeout_is_long_but_bounded() -> None:
    """缺省等待时限：要扛得住 /mnt/d 上数分钟的冷启动，又不能是「无限等」。"""
    assert 600.0 <= fw.DEFAULT_TIMEOUT_SECONDS <= 1200.0
    assert fw.DEFAULT_ENDPOINT == "http://127.0.0.1:8010"
