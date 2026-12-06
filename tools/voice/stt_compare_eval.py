#!/usr/bin/env python
"""STT 引擎对比评估：字错率、延迟、对同卡 TTS 首包的影响（纯标准库 + 仓库的 voice_latency_bench）。

  python tools/voice/stt_compare_eval.py prepare <输出目录> [--tts 端点]
  python tools/voice/stt_compare_eval.py run <输出目录> [--impact] [--tts 端点]
        [--engine 名字=端点=模型 ...] [--extra 名字=音频路径[=参考文本] ...]

样本集：生产 TTS 合成的 25 句已知文本（短句 / 长句 / 数字 / 中英混说），每句两版——原声
（synthetic-clean）与 16 kHz + 白噪声约 15 dB（synthetic-degraded，模拟手机麦克风）；另计
一段真实语音（仓库的 funasr_warmup_sample.wav，参考「预热完成」）与 --extra 追加的本机样本。
合成语音对识别器偏「容易」，所以结论以「各引擎在同一样本集上的相对比较」为准。

计分：字错率 CER = 归一化后的编辑距离 ÷ 参考字数。归一化对参考文本与各引擎输出一视同仁
（去标点与空白、NFKC、小写、中文数字 → 阿拉伯数字，保留数字之间的小数点）。

引擎用 --engine 名字=端点=模型 指定（给出则替换缺省）。缺省对比生产 SenseVoice（CPU，8010）
与评估实例 Fun-ASR-Nano（GPU，127.0.0.1:8012，需另行启动——见
docs/evidence/voice-upgrade-2026-12/README.md §10）。每个请求都显式带 model：funasr-server 对
不带 model 的请求一律按 fun-asr-nano 处理（与启动参数无关），并把它惰性加载进已在运行的
进程——2026-12-06 延迟基准工具因此把生产进程从 2.0 GB 撑到 5.6 GB，测出的也是错的模型。

--impact：候选引擎连续识别时，生产 TTS 的流式首包延迟相对空闲时的变化（两者共用一块显卡）。
"""

from __future__ import annotations

import argparse
import array
import concurrent.futures
import io
import json
import math
import random
import re
import statistics
import sys
import threading
import time
import unicodedata
import wave
from pathlib import Path

_TOOLS_VOICE = Path(__file__).resolve().parent
sys.path.insert(0, str(_TOOLS_VOICE))
import voice_latency_bench as bench  # 仓库自带的 TTS / WAV / multipart 工具

TTS_MODEL = bench.DEFAULT_MODEL
#: 缺省对比：生产 SenseVoice（CPU）vs 评估实例 Fun-ASR-Nano（GPU）
DEFAULT_ENGINES: dict[str, tuple[str, str]] = {
    "sensevoice-cpu": (bench.DEFAULT_ASR, bench.DEFAULT_ASR_MODEL),
    "funasr-nano-gpu": ("http://127.0.0.1:8012/v1", "fun-asr-nano"),
}
#: --impact 用哪个引擎制造显卡负载（不在本次对比里就跳过）；制造负载用第 06 句（长句，约 5 s）
IMPACT_ENGINE = "funasr-nano-gpu"
IMPACT_LOAD_SAMPLE = "06"
IMPACT_TTS_TEXT = "请听题。第一小题：GROUP BY 子句的作用是什么？"
IMPACT_RUNS = 5
WARMUP_SAMPLE = _TOOLS_VOICE / "funasr_warmup_sample.wav"
WARMUP_TEXT = "预热完成"
CONDITIONS = ("clean", "degraded")
SYNTHETIC = ("synthetic-clean", "synthetic-degraded")
TARGET_RATE = 16000

#: 25 句：短句 / 长句 / 数字 / 中英混说（学习场景里真实会说的话）
TEXTS: list[tuple[str, str]] = [
    ("short", "这道题我不会。"),
    ("short", "第三题选什么？"),
    ("short", "先复习，再看错因报告。"),
    ("short", "帮我讲讲这个知识点。"),
    ("short", "再来一遍。"),
    ("short", "我读完了。"),
    ("sentence", "说出学习目标即可定制专属课程，练完看错因报告。"),
    ("sentence", "今天的学习计划是先做二十道错题，再朗读一篇课文。"),
    ("sentence", "我想在考试前把函数这一章重新过一遍。"),
    ("sentence", "请把这篇课文的第三段读给我听。"),
    ("sentence", "老师，这道题的第二步为什么要用换元法？"),
    ("sentence", "连接服务器之后，在设置页面注册或登录账号。"),
    ("sentence", "练完看错因报告，哪里不会就点开看讲解。"),
    ("number", "今天是2026年12月3日，星期四。"),
    ("number", "这次考了92.5分，比上次高了6.5分。"),
    ("number", "第3章第18页第2题。"),
    ("number", "一共错了12道，正确率是百分之八十七点五。"),
    ("number", "会议从上午9点40分开始，持续一个半小时。"),
    ("number", "还剩15分钟交卷。"),
    ("mixed", "请帮我把这段话翻译成English。"),
    ("mixed", "更新Kotlin到2.4.21版本之后重新构建APK。"),
    ("mixed", "打开设置页面，点击API地址，填入服务器地址。"),
    ("mixed", "TTS的首包延迟是2.13秒。"),
    ("mixed", "这个bug只在iOS上出现，Android没问题。"),
    ("mixed", "我先看一下README，再运行npm install。"),
]

_CN_DIGIT = {
    "零": 0,
    "〇": 0,
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
}
_CN_UNIT = {"十": 10, "百": 100, "千": 1000, "万": 10000}
_NUM_RUN = re.compile(
    r"[零〇一二两三四五六七八九十百千万]+(?:点[零〇一二两三四五六七八九十百千万]+)*"
)


def _cn_segment(segment: str) -> str:
    if not segment:
        return ""
    if not any(char in _CN_UNIT for char in segment):
        return "".join(
            str(_CN_DIGIT[char]) for char in segment
        )  # 逐位：二零二六 → 2026
    total = section = number = 0
    for char in segment:
        if char in _CN_DIGIT:
            number = _CN_DIGIT[char]
        elif char == "万":
            total = (total + section + number) * 10000
            section = number = 0
        else:
            section += (number or 1) * _CN_UNIT[char]  # 「十五」「十二」开头的十
            number = 0
    return str(total + section + number)


def normalize(text: str) -> str:
    """参考文本与引擎输出共用的归一化：只比「说了什么」（数字间的小数点保留：87.5 不能变成 875）。"""
    value = (
        unicodedata.normalize("NFKC", text or "")
        .lower()
        .replace("百分之", "")
        .replace("%", "")
    )
    value = _NUM_RUN.sub(
        lambda match: ".".join(
            _cn_segment(part) for part in match.group(0).split("点")
        ),
        value,
    )
    value = re.sub(r"(\d)[点](\d)", r"\1.\2", value)  # 漏网的「数字点数字」
    kept = []
    for index, char in enumerate(value):
        decimal_point = (
            char == "."
            and 0 < index < len(value) - 1
            and value[index - 1].isdigit()
            and value[index + 1].isdigit()
        )
        if decimal_point or (
            not unicodedata.category(char).startswith(("P", "Z")) and not char.isspace()
        ):
            kept.append(char)
    return "".join(kept)


def levenshtein(a: str, b: str) -> int:
    previous = list(range(len(b) + 1))
    for i, char_a in enumerate(a, 1):
        current = [i]
        for j, char_b in enumerate(b, 1):
            current.append(
                min(
                    previous[j] + 1,
                    current[j - 1] + 1,
                    previous[j - 1] + (char_a != char_b),
                )
            )
        previous = current
    return previous[-1]


def character_error_rate(reference: str, hypothesis: str) -> float:
    """归一化后的编辑距离 ÷ 参考字数（参考归一化后为空时分母记 1）。"""
    ref, hyp = normalize(reference), normalize(hypothesis)
    return round(levenshtein(ref, hyp) / max(1, len(ref)), 4)


def decode_wav(wav_bytes: bytes) -> tuple[int, list[int]]:
    """单声道 16 位 WAV → (采样率, 样本)；其他形状直接报错，不猜。"""
    with wave.open(io.BytesIO(wav_bytes)) as reader:
        if reader.getnchannels() != 1 or reader.getsampwidth() != 2:
            raise ValueError(
                f"期望单声道 16 位 WAV，收到 {reader.getnchannels()} 声道 / {reader.getsampwidth() * 8} 位"
            )
        samples = array.array("h", reader.readframes(reader.getnframes()))
        if sys.byteorder != "little":
            samples.byteswap()
        return reader.getframerate(), samples.tolist()


def encode_wav(samples: list[int], rate: int = TARGET_RATE) -> bytes:
    data = array.array("h", samples)
    if sys.byteorder != "little":
        data.byteswap()
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(data.tobytes())
    return out.getvalue()


def resample_linear(samples: list[int], src_rate: int, dst_rate: int) -> list[int]:
    """线性插值重采样。只用来造「手机麦克风」样本，不做抗混叠——16 kHz 以上本就要丢。"""
    if src_rate == dst_rate:
        return list(samples)
    ratio = src_rate / dst_rate
    last = len(samples) - 1
    resampled = []
    for index in range(int(len(samples) / ratio)):
        position = index * ratio
        left = int(position)
        right = min(left + 1, last)
        resampled.append(
            round(samples[left] + (samples[right] - samples[left]) * (position - left))
        )
    return resampled


def degrade(wav_bytes: bytes, snr_db: float = 15.0, seed: int = 7) -> bytes:
    """单声道 16 位 WAV → 16 kHz 线性重采样 + 高斯白噪声（按整段信号 RMS 定信噪比；同 seed 结果相同）。"""
    rate, samples = decode_wav(wav_bytes)
    samples = resample_linear(samples, rate, TARGET_RATE)
    rms = (
        math.sqrt(sum(value * value for value in samples) / max(1, len(samples))) or 1.0
    )
    sigma = rms / 10 ** (snr_db / 20)
    rng = random.Random(seed)
    noisy = [
        max(-32768, min(32767, value + round(rng.gauss(0, sigma)))) for value in samples
    ]
    return encode_wav(noisy)


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]


def parse_engine(value: str) -> tuple[str, tuple[str, str]]:
    """--engine 名字=端点=模型"""
    name, has_eq, rest = value.partition("=")
    endpoint, has_eq2, model = rest.partition("=")
    if not (has_eq and has_eq2 and name and endpoint and model):
        raise ValueError(f"--engine 形如 名字=端点=模型，收到 {value!r}")
    return name, (endpoint.rstrip("/"), model)


def parse_extra(value: str) -> tuple[str, Path, str | None]:
    """--extra 名字=音频路径[=参考文本]"""
    parts = value.split("=", 2)
    if len(parts) < 2 or not parts[0] or not parts[1]:
        raise ValueError(f"--extra 形如 名字=音频路径[=参考文本]，收到 {value!r}")
    return parts[0], Path(parts[1]), parts[2] if len(parts) == 3 and parts[2] else None


def synthesize(text: str, tts_endpoint: str) -> bytes:
    _ms, data, _response = bench._post_json(  # 借用基准工具的 TTS 整段请求
        f"{tts_endpoint}/audio/speech",
        {"input": text, "model": TTS_MODEL, "response_format": "wav"},
    )
    return data


def transcribe(engine: tuple[str, str], wav_bytes: bytes) -> dict[str, object]:
    """一次转写：显式带 model（engine = (端点, 模型)），返回延迟与归一化文本。"""
    endpoint, model = engine
    ms, data = bench._post_multipart(
        f"{endpoint}/audio/transcriptions", wav_bytes, fields={"model": model}
    )
    text = str(json.loads(data).get("text", ""))
    return {"model": model, "ms": round(ms, 1), "raw": text, "norm": normalize(text)}


def prepare(out: Path, tts_endpoint: str = bench.DEFAULT_TTS) -> list[dict]:
    for condition in CONDITIONS:
        (out / condition).mkdir(parents=True, exist_ok=True)
    manifest = []
    for index, (category, text) in enumerate(TEXTS):
        data = synthesize(text, tts_endpoint)
        (out / "clean" / f"{index:02d}.wav").write_bytes(data)
        (out / "degraded" / f"{index:02d}.wav").write_bytes(degrade(data, seed=index))
        manifest.append(
            {
                "id": f"{index:02d}",
                "category": category,
                "text": text,
                "audio_s": round(bench.wav_seconds(data), 2),
            }
        )
        print(f"synth {index:02d} {category:9} {bench.wav_seconds(data):5.2f}s {text}")
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    print(
        f"prepared {len(manifest)} texts × {len(CONDITIONS)} conditions + warmup sample -> {out}"
    )
    return manifest


def build_items(
    out: Path, extras: list[tuple[str, Path, str | None]] = ()
) -> list[dict]:
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    items = []
    for entry in manifest:
        for condition in CONDITIONS:
            items.append(
                {
                    "id": entry["id"],
                    "condition": f"synthetic-{condition}",
                    "category": entry["category"],
                    "ref": entry["text"],
                    "file": out / condition / f"{entry['id']}.wav",
                }
            )
    if WARMUP_SAMPLE.exists():
        items.append(
            {
                "id": "warmup",
                "condition": "real",
                "category": "real",
                "ref": WARMUP_TEXT,
                "file": WARMUP_SAMPLE,
            }
        )
    for name, path, reference in extras:
        if path.exists():
            items.append(
                {
                    "id": name,
                    "condition": "real",
                    "category": "real",
                    "ref": reference,
                    "file": path,
                }
            )
        else:
            print(f"skip extra {name!r}: {path} not found")
    return items


def summarize(
    results: list[dict], engines: dict[str, tuple[str, str]]
) -> dict[str, dict]:
    """按 条件 × 引擎 汇总：整段 / 句均 CER、全对句数、延迟分位、RTF 中位。"""
    summary: dict[str, dict] = {}
    for condition in (*SYNTHETIC, "real"):
        rows = [row for row in results if row["condition"] == condition]
        if not rows:
            continue
        for name in engines:
            scored = [row for row in rows if row[name]["cer"] is not None]
            latencies = [row[name]["ms"] for row in rows]
            reference_length = sum(len(normalize(row["ref"])) for row in scored)
            summary[f"{condition}/{name}"] = {
                "n": len(rows),
                "scored": len(scored),
                "corpus_cer": round(
                    sum(
                        levenshtein(normalize(row["ref"]), row[name]["norm"])
                        for row in scored
                    )
                    / max(1, reference_length),
                    4,
                ),
                "mean_cer": round(
                    statistics.fmean(row[name]["cer"] for row in scored), 4
                )
                if scored
                else None,
                "exact": sum(1 for row in scored if row[name]["cer"] == 0),
                "latency_p50_ms": round(percentile(latencies, 0.5)),
                "latency_p90_ms": round(percentile(latencies, 0.9)),
                "latency_max_ms": round(max(latencies)),
                "rtf_median": round(
                    statistics.median(
                        row[name]["ms"] / 1000 / row["audio_s"] for row in rows
                    ),
                    3,
                ),
            }
    return summary


def measure_impact(
    out: Path, engines: dict[str, tuple[str, str]], tts_endpoint: str
) -> dict[str, list[int]]:
    """候选引擎连续识别时，生产 TTS 的流式首包延迟（对照：引擎空闲时）。"""
    candidate = engines.get(IMPACT_ENGINE)
    if candidate is None:
        print(f"--impact 跳过：本次对比里没有 {IMPACT_ENGINE} 引擎")
        return {}
    rows: dict[str, list[int]] = {}

    def first_packet() -> int:
        return round(
            float(
                bench.tts_stream(tts_endpoint, IMPACT_TTS_TEXT, TTS_MODEL)[
                    "first_byte_ms"
                ]
            )
        )

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
        rows["tts_first_packet_idle_ms"] = [first_packet() for _ in range(IMPACT_RUNS)]
        stop = threading.Event()

        def load() -> None:
            wav = (out / "clean" / f"{IMPACT_LOAD_SAMPLE}.wav").read_bytes()
            while not stop.is_set():
                transcribe(candidate, wav)

        worker = pool.submit(load)
        time.sleep(2)
        rows["tts_first_packet_asr_busy_ms"] = [
            first_packet() for _ in range(IMPACT_RUNS)
        ]
        stop.set()
        worker.result()
    return rows


def write_report(out: Path, report: dict) -> None:
    summary, impact_rows, results = report["summary"], report["impact"], report["rows"]
    names = list(report["engines"])
    (out / "results.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    lines = [
        "| 条件 / 引擎 | 计分句数 | 整段 CER | 句均 CER | 全对 | p50 | p90 | max | RTF 中位 |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for key, value in summary.items():
        mean = value["mean_cer"]
        lines.append(
            f"| {key} | {value['scored']}/{value['n']} | {value['corpus_cer']:.4f} | {mean if mean is not None else '-'} "
            f"| {value['exact']} | {value['latency_p50_ms']} | {value['latency_p90_ms']} | {value['latency_max_ms']} | {value['rtf_median']} |"
        )
    lines += ["", "## 各引擎结果不同（或有误）的样本", ""]
    for row in results:
        if row["ref"] is not None and all(row[name]["cer"] == 0 for name in names):
            continue
        lines.append(
            f"- **{row['condition']} {row['id']}**（{row['category']}，{row['audio_s']}s）参考：{row['ref']}"
        )
        for name in names:
            lines.append(
                f"  - {name}（{row[name]['model']}）: {row[name]['raw']!r}（{row[name]['ms']} ms，CER {row[name]['cer']}）"
            )
    if impact_rows:
        idle, busy = (
            impact_rows["tts_first_packet_idle_ms"],
            impact_rows["tts_first_packet_asr_busy_ms"],
        )
        lines += [
            "",
            f"## {IMPACT_ENGINE} 连续识别时，生产 TTS 的流式首包延迟",
            "",
            f"- ASR 空闲时：{idle} ms（中位 {statistics.median(idle):.0f}）",
            f"- ASR 连续识别时：{busy} ms（中位 {statistics.median(busy):.0f}）",
        ]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written {out / 'results.json'} / report.md")


def run(
    out: Path,
    engines: dict[str, tuple[str, str]],
    extras: list[tuple[str, Path, str | None]] = (),
    impact: bool = False,
    tts_endpoint: str = bench.DEFAULT_TTS,
) -> dict:
    items = build_items(out, extras)
    for engine in engines.values():  # 预热：首个请求含一次性初始化，不计入延迟
        for item in items[:2]:
            transcribe(engine, item["file"].read_bytes())
    names = list(engines)
    results = []
    for index, item in enumerate(items):
        wav = item["file"].read_bytes()
        seconds = bench.wav_seconds(wav)
        order = names if index % 2 == 0 else names[::-1]  # 交错先后，抵消机器状态漂移
        row: dict = {
            "id": item["id"],
            "condition": item["condition"],
            "category": item["category"],
            "ref": item["ref"],
            "file": item["file"].name,
            "audio_s": round(seconds, 2),
        }
        for name in order:
            row[name] = transcribe(engines[name], wav)
            row[name]["cer"] = (
                None
                if item["ref"] is None
                else character_error_rate(item["ref"], row[name]["raw"])
            )
        results.append(row)
        differs = item["ref"] is not None and any(row[name]["cer"] for name in names)
        print(
            f"{item['condition']:19} {item['id']:12} {seconds:5.2f}s "
            + " | ".join(
                f"{name}: {row[name]['ms']:7.1f}ms cer={row[name]['cer']}"
                for name in names
            )
            + ("  <-- DIFF" if differs else "")
        )
    report = {
        "engines": {
            name: {"endpoint": endpoint, "model": model}
            for name, (endpoint, model) in engines.items()
        },
        "summary": summarize(results, engines),
        "impact": measure_impact(out, engines, tts_endpoint) if impact else {},
        "rows": results,
    }
    write_report(out, report)
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("prepare", "run"):
        sub = commands.add_parser(name)
        sub.add_argument("out", type=Path)
        sub.add_argument("--tts", default=bench.DEFAULT_TTS)
        if name == "run":
            sub.add_argument("--impact", action="store_true")
            sub.add_argument(
                "--engine", action="append", default=[], metavar="名字=端点=模型"
            )
            sub.add_argument(
                "--extra",
                action="append",
                default=[],
                metavar="名字=音频路径[=参考文本]",
            )
    args = parser.parse_args(argv)
    try:
        engines = dict(
            parse_engine(value) for value in getattr(args, "engine", [])
        ) or dict(DEFAULT_ENGINES)
        extras = [parse_extra(value) for value in getattr(args, "extra", [])]
    except ValueError as error:
        parser.error(str(error))
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.command == "prepare":
        prepare(args.out, args.tts)
        return 0
    run(args.out, engines, extras, impact=args.impact, tts_endpoint=args.tts)
    return 0


if __name__ == "__main__":
    sys.exit(main())
