#!/usr/bin/env python
"""本地语音引擎延迟基准（独立复核 2026-12；纯标准库，在 WSL 内对 127.0.0.1 端点计时）。

复现 `docs/evidence/voice-upgrade-2026-12/README.md` 的数字：
- TTS 整段：POST <tts>/audio/speech（WAV）——延迟、音频时长、RTF；
- TTS 流式：POST <tts>/audio/speech/stream（逐块 PCM16）——首字节、总时长、字节数；
- 流式到达节奏（--cadence）：各爆发块的时长/到达间隔、不断续所需的起播提前量——
  播放器抖动缓冲阈值与桥接块长（COSYVOICE_BRIDGE_STREAM_HOP_TOKENS）的客观依据；
- ASR：POST <asr>/audio/transcriptions（multipart WAV，显式 model=sensevoice）——延迟、转写文本。

每种文本预热一次后取 N 次中位数。只做只读请求，不改变任何引擎状态——ASR 请求因此
必须显式带 model（见 DEFAULT_ASR_MODEL）。

用法（WSL 内，仓库根）：
  python3 tools/voice/voice_latency_bench.py --json
  python3 tools/voice/voice_latency_bench.py --tts http://127.0.0.1:8011/v1 --runs 4 --no-stream
"""
from __future__ import annotations

import argparse
import io
import json
import sys
import time
import urllib.request
import uuid
import wave
from collections.abc import Callable

DEFAULT_TTS = "http://127.0.0.1:8011/v1"
DEFAULT_ASR = "http://127.0.0.1:8010/v1"
DEFAULT_MODEL = "Fun-CosyVoice3-0.5B-2512"
#: ASR 请求必须显式带的模型 = 生产 funasr-server 启动时预加载的那个（单元的 --model）。
#: funasr 1.4.15 的 /v1/audio/transcriptions 对不带 model 的请求一律按 fun-asr-nano 处理
#: （与启动参数无关），并把它惰性加载进已在运行的进程——2026-12-06 本工具因此把生产进程
#: 从 2.0 GB 撑到 5.6 GB，测出来的「SenseVoice」也是错的模型。
DEFAULT_ASR_MODEL = "sensevoice"
#: 三档文本：一道选择题 / 一段题干 / 三道小题（覆盖短、中、长）
TEXTS: dict[str, str] = {
    "short": "请听题：下列关于 SELECT 语句的说法，哪一项是正确的？",
    "medium": "请听题。查询订单表中金额大于一千元的所有订单，并按金额从高到低排列，应该使用哪一条 SQL 语句？请从四个选项中选择一个正确答案。",
    "long": "请听题。第一小题：GROUP BY 子句的作用是什么？第二小题：HAVING 与 WHERE 的区别是什么？第三小题：JOIN 有哪几种类型？请依次作答，每题作答后有五秒钟的思考时间。",
}


def wav_seconds(wav_bytes: bytes) -> float:
    """WAV 字节 → 音频时长（秒）；非法 WAV 抛 wave.Error / EOFError（不冒充 0）。"""
    with wave.open(io.BytesIO(wav_bytes)) as reader:
        return reader.getnframes() / reader.getframerate()


def median(values: list[float]) -> float:
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


def _post_json(url: str, payload: dict[str, object], *, opener: Callable[..., object] | None = None,
               timeout: float = 180.0) -> tuple[float, bytes, object]:
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    with (opener or urllib.request.urlopen)(request, timeout=timeout) as response:  # type: ignore[operator]
        data = response.read()
    return (time.perf_counter() - started) * 1000, data, response


def _post_multipart(url: str, wav_bytes: bytes, *, opener: Callable[..., object] | None = None,
                    timeout: float = 180.0, fields: dict[str, str] | None = None) -> tuple[float, bytes]:
    """multipart：先写普通表单字段（fields，如 model），再写 WAV 文件部分。"""
    boundary = "----aios" + uuid.uuid4().hex
    head = "".join(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n"
                   for name, value in (fields or {}).items())
    head += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.wav\"\r\n"
             "Content-Type: audio/wav\r\n\r\n")
    request = urllib.request.Request(url, data=head.encode() + wav_bytes + f"\r\n--{boundary}--\r\n".encode(),
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    started = time.perf_counter()
    with (opener or urllib.request.urlopen)(request, timeout=timeout) as response:  # type: ignore[operator]
        data = response.read()
    return (time.perf_counter() - started) * 1000, data


def tts_whole(endpoint: str, text: str, model: str) -> dict[str, float]:
    ms, data, _response = _post_json(f"{endpoint}/audio/speech", {"input": text, "model": model, "response_format": "wav"})
    return {"ms": ms, "audio_s": wav_seconds(data), "bytes": len(data)}


def tts_stream(endpoint: str, text: str, model: str, sample_rate: int = 24000) -> dict[str, float]:
    """流式：首字节 = 响应头 + 第一段正文到达；总时长 = 读到 EOF。"""
    request = urllib.request.Request(f"{endpoint}/audio/speech/stream", data=json.dumps({"input": text, "model": model}).encode(),
                                     headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    with urllib.request.urlopen(request, timeout=180) as response:
        if response.headers.get("X-Sample-Rate"):            sample_rate = int(response.headers["X-Sample-Rate"])
        first = response.read(2)
        first_byte_ms = (time.perf_counter() - started) * 1000
        total_bytes = len(first)
        while True:
            chunk = response.read(8192)
            if not chunk:
                break
            total_bytes += len(chunk)
    return {"first_byte_ms": first_byte_ms, "total_ms": (time.perf_counter() - started) * 1000,
            "audio_s": total_bytes / 2 / sample_rate, "bytes": total_bytes}


#: 两次读到达间隔小于此值视为同一个「爆发块」（引擎一次产出的音频经网络拆成多次读）
BURST_GAP_SECONDS = 0.002


def analyse_cadence(arrivals: list[tuple[float, int]], sample_rate: int) -> dict[str, object]:
    """流式到达节奏（纯函数）：arrivals = [(到达时刻 s, 字节数)]，按请求发出计时。

    - bursts_s：各爆发块的音频时长（秒）；gaps_ms：相邻爆发块的到达间隔；
    - required_lead_ms：边到边播、各块首尾相接时最薄的一个播放期限的盈亏
      = max(第 k 块到达时刻 − 首块到达时刻 − 前面各块总时长)。正值 = 不提前起播就会
      欠载这么多（可听断续）；负值 = 不提前起播也有这么多余量。这是播放器抖动缓冲
      阈值与桥接块长的客观依据。
    """
    if not arrivals:
        return {"first_byte_ms": 0, "total_ms": 0, "audio_s": 0.0, "bursts_s": [], "gaps_ms": [], "required_lead_ms": 0}
    bursts: list[list[float]] = []  # [到达时刻, 音频时长]
    for arrived, size in arrivals:
        seconds = size / 2 / sample_rate
        if bursts and arrived - bursts[-1][0] < BURST_GAP_SECONDS:
            bursts[-1][1] += seconds
        else:
            bursts.append([arrived, seconds])
    if len(bursts) == 1:
        slack = 0.0  # 只有首块：没有第二个播放期限
    else:
        slack = -float("inf")
    played = bursts[0][1]  # 首块到达即起播：它的时长就是第二块的播放期限
    for arrived, seconds in bursts[1:]:
        slack = max(slack, arrived - bursts[0][0] - played)
        played += seconds
    return {
        "first_byte_ms": round(bursts[0][0] * 1000),
        "total_ms": round(arrivals[-1][0] * 1000),
        "audio_s": round(sum(seconds for _t, seconds in bursts), 2),
        "bursts_s": [round(seconds, 2) for _t, seconds in bursts],
        "gaps_ms": [round((bursts[index + 1][0] - bursts[index][0]) * 1000) for index in range(len(bursts) - 1)],
        # 最薄的一个播放期限的盈亏：正 = 不提前起播就会断续这么多；负 = 不提前也有这么多余量
        "required_lead_ms": round(slack * 1000),
    }


def tts_stream_cadence(endpoint: str, text: str, model: str, sample_rate: int = 24000) -> dict[str, object]:
    """流式：记录每次读的到达时刻与字节数（read1 = 至多一次底层读，到多少记多少）。"""
    request = urllib.request.Request(f"{endpoint}/audio/speech/stream", data=json.dumps({"input": text, "model": model}).encode(),
                                     headers={"Content-Type": "application/json"})
    started = time.perf_counter()
    arrivals: list[tuple[float, int]] = []
    with urllib.request.urlopen(request, timeout=180) as response:
        if response.headers.get("X-Sample-Rate"):
            sample_rate = int(response.headers["X-Sample-Rate"])
        read1 = getattr(response, "read1", None)
        while True:
            chunk = read1(65536) if read1 else response.read(65536)
            if not chunk:
                break
            arrivals.append((time.perf_counter() - started, len(chunk)))
    return analyse_cadence(arrivals, sample_rate)


def asr(endpoint: str, wav_bytes: bytes, model: str = DEFAULT_ASR_MODEL) -> dict[str, object]:
    """转写请求：永远显式带 model（不带的话服务端按 fun-asr-nano 处理，见 DEFAULT_ASR_MODEL）。"""
    ms, data = _post_multipart(f"{endpoint}/audio/transcriptions", wav_bytes, fields={"model": model})
    return {"ms": ms, "text": json.loads(data).get("text", ""), "model": model}


def run(tts: str, asr_endpoint: str | None, *, runs: int, model: str, stream: bool,
        cadence: bool = False, texts: dict[str, str] | None = None, asr_model: str = DEFAULT_ASR_MODEL) -> dict[str, object]:
    report: dict[str, object] = {"tts_endpoint": tts, "model": model, "runs": runs, "tts": {}, "asr": {}}
    if asr_endpoint:
        report["asr_model"] = asr_model  # 证据归档：ASR 数字对应哪个模型
    texts = texts or TEXTS
    report["texts"] = texts  # 证据归档：数字对应的文本原样入档
    tts_whole(tts, "预热。", model)
    if stream:
        tts_stream(tts, "预热。", model)
    for name, text in texts.items():
        rows = [tts_whole(tts, text, model) for _ in range(runs)]
        entry: dict[str, object] = {
            "chars": len(text),
            "whole_ms": round(median([r["ms"] for r in rows])),
            "audio_s": round(rows[0]["audio_s"], 2),
            "whole_rtf": round(median([r["ms"] for r in rows]) / 1000 / rows[0]["audio_s"], 2),
        }
        if stream:
            streams = [tts_stream(tts, text, model) for _ in range(runs)]
            entry["stream_first_byte_ms"] = round(median([s["first_byte_ms"] for s in streams]))
            entry["stream_total_ms"] = round(median([s["total_ms"] for s in streams]))
        if cadence:
            cadences = [tts_stream_cadence(tts, text, model) for _ in range(runs)]
            leads = [float(c["required_lead_ms"]) for c in cadences]
            entry["stream_cadence"] = {  # type: ignore[index]
                "required_lead_ms_max": max(leads),
                "required_lead_ms_median": median(leads),
                "bursts_s_run1": cadences[0]["bursts_s"],
                "gaps_ms_run1": cadences[0]["gaps_ms"],
            }
        report["tts"][name] = entry  # type: ignore[index]
        if asr_endpoint:
            # 用整段 WAV 作为 ASR 输入（与证据文档同口径）
            _ms, wav_data, _r = _post_json(f"{tts}/audio/speech", {"input": text, "model": model, "response_format": "wav"})
            asr_rows = [asr(asr_endpoint, wav_data, asr_model) for _ in range(runs)]
            audio_s = wav_seconds(wav_data)
            report["asr"][name] = {  # type: ignore[index]
                "audio_s": round(audio_s, 2),
                "ms": round(median([float(r["ms"]) for r in asr_rows])),
                "rtf": round(median([float(r["ms"]) for r in asr_rows]) / 1000 / audio_s, 2),
                "text": asr_rows[0]["text"],
                "model": asr_model,
            }
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tts", default=DEFAULT_TTS)
    parser.add_argument("--asr", default=DEFAULT_ASR, help="置空字符串可跳过 ASR")
    parser.add_argument("--asr-model", default=DEFAULT_ASR_MODEL,
                        help="ASR 请求显式带的模型（须是服务端已预加载的那个；默认 sensevoice）")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--runs", type=int, default=4)
    parser.add_argument("--no-stream", action="store_true", help="只测整段 WAV（旧版 bridge 没有 /stream）")
    parser.add_argument("--cadence", action="store_true",
                        help="流式到达节奏：爆发块时长/间隔、不断续所需起播提前量（需流式；每档文本另跑 N 次）")
    parser.add_argument("--text", action="append", default=[], metavar="NAME=TEXT",
                        help="追加/覆盖一档文本（可重复）；用于复现特定证据")
    parser.add_argument("--json", action="store_true", help="只输出 JSON（供证据归档）")
    args = parser.parse_args(argv)
    if args.runs < 1:
        parser.error("--runs 必须 ≥ 1")
    if args.cadence and args.no_stream:
        parser.error("--cadence 需要流式端点（不能与 --no-stream 同用）")
    texts = dict(TEXTS)
    for item in args.text:
        name, separator, text = item.partition("=")
        if not separator or not name or not text:
            parser.error(f"--text 形如 名字=文本，收到 {item!r}")
        texts[name] = text
    sys.stdout.reconfigure(encoding="utf-8")
    report = run(args.tts, args.asr or None, runs=args.runs, model=args.model, stream=not args.no_stream,
                 cadence=args.cadence, texts=texts or None, asr_model=args.asr_model)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return 0
    print(f"TTS {args.tts}  model={args.model}  runs={args.runs}")
    for name, entry in report["tts"].items():  # type: ignore[union-attr]
        stream_note = (f" | stream first-byte {entry['stream_first_byte_ms']:.0f} ms, total {entry['stream_total_ms']:.0f} ms"
                       if "stream_first_byte_ms" in entry else "")
        cadence_note = ""
        if "stream_cadence" in entry:
            cadence = entry["stream_cadence"]
            lead = cadence["required_lead_ms_max"]
            cadence_note = (f" | bursts {cadence['bursts_s_run1']} s | 不断续所需提前量 max {lead:+.0f} ms"
                            f"（{'无需提前' if lead <= 0 else '不提前会断续'}）")
        print(f"  {name:6s} chars={entry['chars']:3d} audio={entry['audio_s']:5.2f}s | whole {entry['whole_ms']:6.0f} ms (RTF {entry['whole_rtf']:.2f}){stream_note}{cadence_note}")
    if report["asr"]:
        print(f"ASR {args.asr}  model={args.asr_model}")
        for name, entry in report["asr"].items():  # type: ignore[union-attr]
            print(f"  ASR {name:6s} audio={entry['audio_s']:5.2f}s | {entry['ms']:6.0f} ms (RTF {entry['rtf']:.2f}) | {entry['text'][:40]!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
