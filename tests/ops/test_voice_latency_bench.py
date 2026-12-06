"""独立复核 2026-12：tools/voice/voice_latency_bench.py 的纯函数部分（无网络、无引擎）。

- wav_seconds：有效 WAV 取时长；非 WAV 抛错而不是返回 0（不冒充音频）；
- median：奇偶长度都取中位数；
- run 的编排逻辑经 opener 注入验证：预热一次、每档文本取 N 次、ASR 以整段 WAV 为输入。
"""
from __future__ import annotations

import importlib.util
import io
import json
import re
import wave
from pathlib import Path
from typing import ClassVar

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL = REPO_ROOT / "tools" / "voice" / "voice_latency_bench.py"


def _multipart_field(body: bytes, name: str) -> str | None:
    """从 multipart 正文里取普通表单字段的值；字段不存在返回 None（与服务端的缺省行为对得上）。"""
    match = re.search(rb'Content-Disposition: form-data; name="' + re.escape(name.encode()) + rb'"\r\n\r\n(.*?)\r\n', body, re.DOTALL)
    return match.group(1).decode() if match else None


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
    asr_models: list[str | None] = []

    class _Response(io.BytesIO):
        headers: ClassVar[dict[str, str]] = {"X-Sample-Rate": "24000"}

    def opener(request, timeout=180.0):
        url = request.full_url
        if url.endswith("/transcriptions"):
            calls.append(("<multipart>", "<multipart>"))  # multipart 正文是二进制 WAV，不按 JSON 解析
            # 与 funasr-server 一致：不带 model 的请求按 fun-asr-nano 处理
            model = _multipart_field(request.data, "model") or "fun-asr-nano"
            asr_models.append(_multipart_field(request.data, "model"))
            return _Response(json.dumps({"text": f"识别 by {model}"}, ensure_ascii=False).encode())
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
    assert short["stream_first_byte_ms"] >= 0
    # 每次 ASR 请求都显式带 model=sensevoice（2026-12-06 回归：不带的话服务端按 fun-asr-nano 处理）
    assert asr_models == [bench.DEFAULT_ASR_MODEL] * 2 * len(bench.TEXTS)
    assert report["asr"]["short"]["text"] == f"识别 by {bench.DEFAULT_ASR_MODEL}"
    assert report["asr_model"] == bench.DEFAULT_ASR_MODEL
    assert {entry["model"] for entry in report["asr"].values()} == {bench.DEFAULT_ASR_MODEL}


def test_asr_request_names_the_model_before_the_file_part(bench, monkeypatch) -> None:
    bodies: list[bytes] = []

    def opener(request, timeout=180.0):
        bodies.append(request.data)
        return io.BytesIO(json.dumps({"text": "识别"}).encode())

    monkeypatch.setattr(bench.urllib.request, "urlopen", opener)
    wav = b"RIFF....WAVEfmt "  # 假 WAV：本测试只看请求体
    assert bench.asr("http://asr/v1", wav)["model"] == bench.DEFAULT_ASR_MODEL
    assert bench.asr("http://asr/v1", wav, "paraformer")["model"] == "paraformer"
    for body, expected in zip(bodies, ["sensevoice", "paraformer"], strict=True):
        assert _multipart_field(body, "model") == expected
        assert body.index(b'name="model"') < body.index(b'name="file"') < body.index(wav)


def test_main_forwards_asr_model(bench, monkeypatch) -> None:
    seen: list[dict[str, object]] = []

    def fake_run(*args, **kwargs):
        seen.append(kwargs)
        return {"tts_endpoint": "x", "model": "m", "runs": 1, "tts": {}, "asr": {}}

    monkeypatch.setattr(bench, "run", fake_run)
    assert bench.main(["--json"]) == 0 and seen[0]["asr_model"] == bench.DEFAULT_ASR_MODEL
    assert bench.main(["--json", "--asr-model", "paraformer"]) == 0 and seen[1]["asr_model"] == "paraformer"
    seen.clear()
    assert bench.main(["--json", "--asr", ""]) == 0 and seen[0]["asr_model"] == bench.DEFAULT_ASR_MODEL


def test_main_rejects_zero_runs(bench) -> None:
    with pytest.raises(SystemExit):
        bench.main(["--runs", "0"])


# ---------- 流式到达节奏（--cadence）：播放器抖动缓冲阈值的客观依据 ----------


def test_analyse_cadence_groups_bursts_and_computes_required_lead(bench) -> None:
    rate = 24000
    second = 2 * rate
    # 块 1：1.36 s 音频（同一次产出被拆成两次读，间隔 1 ms → 合并为一个爆发块）
    # 块 2：2.0 s，到达时块 1 还剩 50 ms 没播完（余量）；块 3：4.0 s，到达时已欠载 240 ms
    arrivals = [
        (1.000, 0.085 * second), (1.001, 1.275 * second),
        (2.310, 2.0 * second),
        (4.600, 4.0 * second),
    ]
    cadence = bench.analyse_cadence(arrivals, rate)
    assert cadence["first_byte_ms"] == 1000 and cadence["total_ms"] == 4600
    assert cadence["bursts_s"] == [1.36, 2.0, 4.0] and cadence["gaps_ms"] == [1310, 2290]
    assert cadence["audio_s"] == pytest.approx(7.36, abs=0.01)
    # max(2.31 − 1.0 − 1.36, 4.6 − 1.0 − 3.36) = max(−0.05, +0.24)
    assert cadence["required_lead_ms"] == 240


def test_analyse_cadence_reports_margin_when_every_burst_arrives_early(bench) -> None:
    # 恒定 2 s 块、每块 1.3 s 产出：全程领先播放期限 → 无需任何起播提前量
    arrivals = [(1.9, 2.36 * 48000)] + [(1.9 + 1.3 * index, 2.0 * 48000) for index in range(1, 6)]
    cadence = bench.analyse_cadence(arrivals, 24000)
    assert cadence["required_lead_ms"] < 0
    assert cadence["bursts_s"] == [2.36, 2.0, 2.0, 2.0, 2.0, 2.0]


def test_analyse_cadence_handles_empty_stream(bench) -> None:
    assert bench.analyse_cadence([], 24000) == {
        "first_byte_ms": 0, "total_ms": 0, "audio_s": 0.0, "bursts_s": [], "gaps_ms": [], "required_lead_ms": 0,
    }


def test_run_cadence_adds_stream_passes_and_reports(bench, monkeypatch) -> None:
    calls: list[str] = []

    class _Response(io.BytesIO):
        headers: ClassVar[dict[str, str]] = {"X-Sample-Rate": "24000"}

    def opener(request, timeout=180.0):
        url = request.full_url
        if url.endswith("/stream"):
            calls.append(json.loads(request.data)["input"])
            return _Response(b"\x00\x00" * 48000)  # 一次读全部到达：单个爆发块（2 s @24kHz）
        return _Response(_wav(1.0))

    monkeypatch.setattr(bench.urllib.request, "urlopen", opener)
    texts = {"tiny": "短句"}
    report = bench.run("http://tts/v1", None, runs=3, model="m", stream=True, cadence=True, texts=texts)
    assert calls.count("短句") == 3 + 3  # 常规流式 3 次 + 节奏测量 3 次
    cadence = report["tts"]["tiny"]["stream_cadence"]
    assert cadence["required_lead_ms_max"] == 0 and cadence["required_lead_ms_median"] == 0
    assert cadence["bursts_s_run1"] == [2.0] and cadence["gaps_ms_run1"] == []
    assert report["texts"] == texts  # 文本入档，数字可对回原文
    assert "stream_cadence" not in bench.run("http://tts/v1", None, runs=1, model="m", stream=True, texts=texts)["tts"]["tiny"]


def test_main_cadence_requires_stream_and_parses_texts(bench, monkeypatch, capsys) -> None:
    with pytest.raises(SystemExit):
        bench.main(["--cadence", "--no-stream"])
    with pytest.raises(SystemExit):
        bench.main(["--text", "没有等号"])
    seen: list[dict[str, object]] = []

    def fake_run(*args, **kwargs):
        seen.append(kwargs)
        return {"tts_endpoint": "x", "model": "m", "runs": 1, "tts": {}, "asr": {}}

    monkeypatch.setattr(bench, "run", fake_run)
    assert bench.main(["--json", "--cadence", "--text", "xlong=很长的一句", "--asr", ""]) == 0
    assert seen[0]["cadence"] is True
    assert seen[0]["texts"]["xlong"] == "很长的一句" and set(bench.TEXTS) <= set(seen[0]["texts"])  # 追加而非替换
    assert capsys.readouterr().out.strip().startswith("{")


def test_bench_is_stdlib_only() -> None:
    source = TOOL.read_text(encoding="utf-8")
    for third_party in ("import requests", "import httpx", "import torch", "from fastapi"):
        assert third_party not in source
