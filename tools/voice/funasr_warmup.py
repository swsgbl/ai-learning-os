#!/usr/bin/env python
"""FunASR 启动预热（aios-funasr.service 的 ExecStartPost 调用；纯标准库）。

为什么需要（2026-12-02 实证）：funasr-server 的模型是按需加载的。单元以缺省
``--model auto`` 启动时，启动期预加载的是 Fun-ASR-Nano，而 API 实际使用的
sensevoice 要等**首个请求**才加载——WSL 每次重启后第一次识别要等 ~15 s（模型
加载 14.8 s，稳态 0.25 s）。单元改为 ``--model sensevoice --device cpu`` 后，
sensevoice 在监听端口之前就已加载；本脚本把余下的事补齐：

- 等 ``/health`` 200（启动期可达数分钟：venv 在 /mnt/d 上，导入 torch/funasr 很慢）；
- 用仓库自带的语音样本发一次转写并核对文本——判据不是「HTTP 200」，而是
  「模型对已知音频给出已知文本」。首帧的一次性开销（线程池、惰性导入）也一并
  在启动期吃掉，之后第一个真实请求直接是稳态延迟。

样本必须是真实语音：sensevoice 挂了 fsmn-vad，纯静音会被 VAD 整段跳过，ASR 模型
根本不执行（实测：静音 1.5 s 只耗 0.02–0.05 s CPU，语音 0.34–0.79 s）——拿静音
预热等于没预热。``funasr_warmup_sample.wav`` 是本机 CosyVoice
（Fun-CosyVoice3-0.5B-2512）合成的「预热完成。」，16 kHz 单声道 16-bit，1.76 s。

单元里以 ``ExecStartPost=-`` 调用：预热失败只进 journal，不判启动失败——服务照常
可用，只是首个真实请求可能慢或结果不对。

退出码：0 就绪且识别文本正确；1 超时 / 请求失败 / 文本不符；2 参数错误。

用法：
  python3 tools/voice/funasr_warmup.py [--endpoint http://127.0.0.1:8010]
                                       [--model sensevoice] [--timeout 900]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import unicodedata
import uuid
from collections.abc import Callable
from pathlib import Path
from typing import IO
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2

SAMPLE_PATH = Path(__file__).resolve().with_name("funasr_warmup_sample.wav")
#: 样本的已知识别结果（生成时本机 sensevoice 三次识别均为此文本）
SAMPLE_TEXT = "预热完成"
DEFAULT_ENDPOINT = "http://127.0.0.1:8010"
DEFAULT_MODEL = "sensevoice"
#: 等 /health 的总时限（秒）：须小于单元的 TimeoutStartSec，否则预热还没放弃，
#: systemd 已先判启动超时并把服务重启
DEFAULT_TIMEOUT_SECONDS = 900.0
HEALTH_POLL_SECONDS = 2.0
HEALTH_REQUEST_TIMEOUT_SECONDS = 5.0
#: 预热请求自身的时限（秒）：模型已加载，正常不到 1 s；放宽只为异常时不至于卡死
WARMUP_REQUEST_TIMEOUT_SECONDS = 120.0
TAG = "[funasr-warmup]"

#: 回环探测专用 opener：显式零代理（与 voice_service_control / 主 API 的本机语音
#: 调用同口径——继承的 HTTP_PROXY 或系统代理不得劫持 127.0.0.1）
_OPENER = urllib_request.build_opener(urllib_request.ProxyHandler({}))

Clock = Callable[[], float]


def say(out: IO[str], message: str) -> None:
    out.write(f"{TAG} {message}\n")
    out.flush()


def normalize_text(value: object) -> str:
    """识别文本归一：去空白与标点、转小写——「预热完成。」「预热 完成」都算对上。"""
    if not isinstance(value, str):
        return ""
    kept = [char for char in value if not char.isspace() and not unicodedata.category(char).startswith("P")]
    return "".join(kept).lower()


def build_multipart(wav: bytes, model: str) -> tuple[bytes, str]:
    """OpenAI 兼容转写请求体：multipart（file + model）→ (body, Content-Type)。"""
    boundary = uuid.uuid4().hex
    head = (
        f'--{boundary}\r\nContent-Disposition: form-data; name="model"\r\n\r\n{model}\r\n'
        f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="warmup.wav"\r\n'
        "Content-Type: audio/wav\r\n\r\n"
    ).encode()
    return head + wav + f"\r\n--{boundary}--\r\n".encode(), f"multipart/form-data; boundary={boundary}"


def _parse_json(raw: bytes) -> dict | None:
    try:
        payload = json.loads(raw.decode("utf-8", "replace"))
    except ValueError:
        return None
    return payload if isinstance(payload, dict) else None


def http_json(opener, url: str, *, data: bytes | None = None, headers: dict[str, str] | None = None,
              timeout: float) -> tuple[int | None, dict | None, str]:
    """GET/POST → (状态码, JSON 或 None, 错误类别名)。连不上 → (None, None, 异常类名)。"""
    request = urllib_request.Request(
        url, data=data, headers=headers or {}, method="POST" if data is not None else "GET",
    )
    try:
        with opener.open(request, timeout=timeout) as response:
            return int(response.status), _parse_json(response.read()), ""
    except urllib_error.HTTPError as cause:
        body = cause.read(4096) if cause.fp else b""
        return int(cause.code), _parse_json(body), "http-error"
    except OSError as cause:  # URLError 亦属 OSError（连接层失败统一口径）
        return None, None, type(cause).__name__


def warmup(endpoint: str, *, model: str = DEFAULT_MODEL, timeout: float = DEFAULT_TIMEOUT_SECONDS,
           opener=_OPENER, clock: Clock = time.monotonic, sleep: Callable[[float], None] = time.sleep,
           out: IO[str] = sys.stdout, sample_path: Path = SAMPLE_PATH, expected_text: str = SAMPLE_TEXT) -> int:
    """等就绪 → 发样本转写 → 核对文本。只打 loopback；不读 env、不写文件。"""
    endpoint = endpoint.rstrip("/")
    started = clock()
    deadline = started + timeout
    health_url = f"{endpoint}/health"
    say(out, f"waiting for {health_url} (timeout {timeout:.0f}s)")
    last_note: str | None = None
    while True:
        code, payload, error = http_json(opener, health_url, timeout=HEALTH_REQUEST_TIMEOUT_SECONDS)
        if code == 200:
            break
        note = f"health=HTTP {code}" if code is not None else f"health unreachable ({error})"
        if note != last_note:  # 状态变化才记一行，不刷屏
            say(out, f"{note}; t+{clock() - started:.0f}s")
            last_note = note
        if clock() >= deadline:
            say(out, f"FAILED: not ready within {timeout:.0f}s ({note})")
            return EXIT_FAILED
        sleep(HEALTH_POLL_SECONDS)
    ready_after = clock() - started
    payload = payload or {}
    loaded = payload.get("models_loaded")
    loaded_note = ",".join(str(item) for item in loaded)[:80] if isinstance(loaded, list) else "n/a"
    say(out, f"ready after {ready_after:.1f}s (device={payload.get('device')} models_loaded={loaded_note})")

    try:
        wav = sample_path.read_bytes()
    except OSError as cause:
        say(out, f"FAILED: cannot read sample {sample_path.name}: {type(cause).__name__}")
        return EXIT_FAILED
    body, content_type = build_multipart(wav, model)
    request_started = clock()
    code, payload, error = http_json(
        opener, f"{endpoint}/v1/audio/transcriptions", data=body,
        headers={"Content-Type": content_type}, timeout=WARMUP_REQUEST_TIMEOUT_SECONDS,
    )
    elapsed = clock() - request_started
    if code != 200:
        detail = f"HTTP {code}" if code is not None else error
        say(out, f"FAILED: warmup transcription returned {detail} after {elapsed:.2f}s")
        return EXIT_FAILED
    text = (payload or {}).get("text")
    if normalize_text(text) != normalize_text(expected_text):
        say(out, f"FAILED: transcription mismatch after {elapsed:.2f}s: "
                 f"got {str(text)[:60]!r}, expected {expected_text!r}")
        return EXIT_FAILED
    say(out, f"ok: ready after {ready_after:.1f}s, warmup request {elapsed:.2f}s, text={text!r}")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="funasr_warmup.py",
        description="FunASR 启动预热：等 /health 200 后用已知语音样本转写并核对文本（只打 loopback）",
    )
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT, help="funasr-server 根地址（不含 /v1）")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS,
                        help="等 /health 的总时限（秒）")
    return parser


def main(argv: list[str] | None = None, *, opener=_OPENER, clock: Clock = time.monotonic,
         sleep: Callable[[float], None] = time.sleep, stdout: IO[str] | None = None) -> int:
    out = stdout if stdout is not None else sys.stdout
    if out is sys.stdout and sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):  # pragma: no cover —— 非 Windows 控制台
            pass
    args = build_parser().parse_args(argv)
    parsed = urllib_parse.urlparse(args.endpoint)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        say(out, f"invalid --endpoint {args.endpoint!r}: need http(s)://host[:port]")
        return EXIT_USAGE
    if args.timeout <= 0:
        say(out, "--timeout must be positive")
        return EXIT_USAGE
    return warmup(args.endpoint, model=args.model, timeout=args.timeout, opener=opener, clock=clock,
                  sleep=sleep, out=out)


if __name__ == "__main__":
    raise SystemExit(main())
