"""独立复核 2026-12：tools/voice/voice_latency_bench.py 的纯函数部分（无网络、无引擎）。

- wav_seconds：有效 WAV 取时长；非 WAV 抛错而不是返回 0（不冒充音频）；
- median：奇偶长度都取中位数；
- run 的编排逻辑经 opener 注入验证：预热一次、每档文本取 N 次、ASR 以整段 WAV 为输入。
"""
from __future__ import annotations

import importlib.util
import io
import json
import wave
from pathlib import Path
from typing import ClassVar

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL = REPO_ROOT / "tools" / "voice" / "voice_latency_bench.py"


@pytest.fixture()
def bench():
    spec = importlib.util.spec_from_file_location("voice_latency_bench", TOOL)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _wav(seconds: float, sample_rate: int = 24000) -> bytes:
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(sample_rate)
        writer.writeframes(b"\x00\x00" * int(seconds * sample_rate))
    return buffer.getvalue()


def test_wav_seconds_reads_duration(bench) -> None:
    assert bench.wav_seconds(_wav(1.5)) == pytest.approx(1.5)
    assert bench.wav_seconds(_wav(0.25, sample_rate=8000)) == pytest.approx(0.25)


def test_wav_seconds_rejects_non_wav(bench) -> None:
    with pytest.raises(wave.Error):
        bench.wav_seconds(b"\x00\x01\x02not-a-wav")


def test_median_handles_odd_and_even_lengths(bench) -> None:
    assert bench.median([3.0, 1.0, 2.0]) == 2.0
    assert bench.median([4.0, 1.0, 3.0, 2.0]) == 2.5


def test_run_orchestration_with_injected_opener(bench, monkeypatch) -> None:
    calls: list[tuple[str, str]] = []

    class _Response(io.BytesIO):
        headers: ClassVar[dict[str, str]] = {"X-Sample-Rate": "24000"}

    def opener(request, timeout=180.0):
        url = request.full_url
        if url.endswith("/transcriptions"):
            calls.append(("<multipart>", "<multipart>"))  # multipart 正文是二进制 WAV，不按 JSON 解析
            return _Response(json.dumps({"text": "识别"}).encode())
        calls.append((url.rsplit("/", 1)[-1], json.loads(request.data)["input"]))
        if url.endswith("/stream"):
            return _Response(b"\x00\x00" * 48000)  # 1 s @24kHz
        return _Response(_wav(1.0))

    monkeypatch.setattr(bench.urllib.request, "urlopen", opener)
    report = bench.run("http://tts/v1", "http://asr/v1", runs=2, model="m", stream=True)
    # 预热：整段 1 次 + 流式 1 次；随后每档：整段 2 次、流式 2 次、整段 1 次（作 ASR 输入）、ASR 2 次
    assert calls.count(("speech", "预热。")) == 1 and calls.count(("stream", "预热。")) == 1
    for text in bench.TEXTS.values():
        assert calls.count(("speech", text)) == 3 and calls.count(("stream", text)) == 2
    assert calls.count(("<multipart>", "<multipart>")) == 2 * len(bench.TEXTS)
    short = report["tts"]["short"]
    assert short["whole_ms"] == pytest.approx(0.0, abs=50.0) and short["audio_s"] == 1.0
    assert short["stream_first_byte_ms"] >= 0 and report["asr"]["short"]["text"] == "识别"


def test_main_rejects_zero_runs(bench) -> None:
    with pytest.raises(SystemExit):
        bench.main(["--runs", "0"])


def test_bench_is_stdlib_only() -> None:
    source = TOOL.read_text(encoding="utf-8")
    for third_party in ("import requests", "import httpx", "import torch", "from fastapi"):
        assert third_party not in source
