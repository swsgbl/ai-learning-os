"""tools/voice/stt_compare_eval.py 的纯函数与请求形状（无网络、无引擎）。

- 归一化与字错率：标点 / 全半角 / 中文数字不扣分，数字间的小数点保留；
- degrade：16 kHz、同 seed 可复现、信噪比落在设定值附近；
- transcribe：每个请求显式带 model，且排在文件部分之前（服务端对不带 model 的请求按 fun-asr-nano 处理）；
- summarize / build_items / main：汇总口径、缺失样本跳过、非法参数在联网前报错。
"""

from __future__ import annotations

import importlib.util
import io
import json
import math
import re
import wave
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOL = REPO_ROOT / "tools" / "voice" / "stt_compare_eval.py"


@pytest.fixture()
def tool():
    spec = importlib.util.spec_from_file_location("stt_compare_eval", TOOL)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sine(
    seconds: float, rate: int, amplitude: int = 8000, frequency: int = 440
) -> list[int]:
    return [
        round(amplitude * math.sin(2 * math.pi * frequency * index / rate))
        for index in range(int(seconds * rate))
    ]


def _stereo_wav() -> bytes:
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(2)
        writer.setsampwidth(2)
        writer.setframerate(16000)
        writer.writeframes(b"\x00\x00" * 8)
    return out.getvalue()


def test_normalize_ignores_punctuation_width_and_case(tool) -> None:
    assert tool.normalize("先复习，再看错音报告。") == "先复习再看错音报告"
    assert tool.normalize("ＡＰＫ apk\tAPK") == "apkapkapk"
    assert tool.normalize("句末的点不算.1.5") == "句末的点不算1.5"  # 数字间的小数点保留


def test_normalize_converts_chinese_numerals(tool) -> None:
    assert tool.normalize("今天是二零二六年十二月三日") == "今天是2026年12月3日"
    assert tool.normalize("错了十二道") == "错了12道"
    assert tool.normalize("百分之八十七点五") == "87.5"
    assert tool.normalize("这次考了92.5分") == "这次考了92.5分"
    # 单个数字也转：参考说「第三题」、引擎写成「第3题」不算错（两边同一套规则，比较保持对称）
    assert tool.normalize("第三题选什么") == "第3题选什么"
    assert tool.character_error_rate("第三题选什么？", "第3题选什么") == 0.0


def test_character_error_rate_counts_only_substitutions(tool) -> None:
    assert tool.character_error_rate("你好世界", "你好世界") == 0.0
    assert tool.character_error_rate("你好世界", "你好时间") == 0.5
    assert tool.character_error_rate("你好世界", "你好") == 0.5
    # 标点与数字写法的差异不扣分：这是归一化的本意
    assert (
        tool.character_error_rate("先复习，再看错因报告。", "先复习再看错因报告") == 0.0
    )
    assert tool.character_error_rate("正确率是百分之八十七点五", "正确率是87.5%") == 0.0
    assert (
        tool.character_error_rate("", "多出来的字") == 5.0
    )  # 参考为空：分母记 1，错字数如实计入


def test_levenshtein(tool) -> None:
    assert tool.levenshtein("", "") == 0 and tool.levenshtein("", "abc") == 3
    assert tool.levenshtein("kitten", "sitting") == 3


def test_resample_linear_scales_length_and_keeps_flat_signal(tool) -> None:
    flat = tool.resample_linear([1000] * 24000, 24000, 16000)
    assert len(flat) == 16000 and set(flat) == {1000}
    ramp = tool.resample_linear(list(range(24000)), 24000, 16000)  # 每个样本升 1
    assert len(ramp) == 16000 and abs(ramp[8000] - ramp[0] - 12000) <= 1  # 中点约为半程
    source = [1, 2, 3]
    same = tool.resample_linear(source, 16000, 16000)
    assert same == source and same is not source  # 采样率相同：原样复制，不动输入


def test_degrade_is_reproducible_16k_noise_at_the_target_snr(tool) -> None:
    clean = tool.encode_wav(_sine(1.0, 24000), 24000)
    degraded = tool.degrade(clean, snr_db=15.0, seed=3)
    assert degraded == tool.degrade(clean, snr_db=15.0, seed=3)  # 同 seed 可复现
    assert degraded != tool.degrade(clean, snr_db=15.0, seed=4)
    rate, noisy = tool.decode_wav(degraded)
    assert rate == 16000 and len(noisy) == 16000
    reference = tool.resample_linear(_sine(1.0, 24000), 24000, 16000)
    noise = [noisy[index] - reference[index] for index in range(16000)]
    signal_power = sum(value * value for value in reference)
    noise_power = sum(value * value for value in noise)
    assert 10 * math.log10(signal_power / noise_power) == pytest.approx(15.0, abs=1.0)


def test_decode_wav_rejects_shapes_it_does_not_understand(tool) -> None:
    with pytest.raises(ValueError, match="单声道 16 位"):
        tool.decode_wav(_stereo_wav())
    with pytest.raises(wave.Error):
        tool.decode_wav(b"not a wav at all")


def test_parse_engine_and_extra(tool) -> None:
    assert tool.parse_engine("nano=http://127.0.0.1:8012/v1/=fun-asr-nano") == (
        "nano",
        ("http://127.0.0.1:8012/v1", "fun-asr-nano"),
    )
    for bad in ("nano", "nano=endpoint", "=endpoint=model", "a=b="):
        with pytest.raises(ValueError):
            tool.parse_engine(bad)
    assert tool.parse_extra("m14=/tmp/a.wav") == ("m14", Path("/tmp/a.wav"), None)
    assert tool.parse_extra("m14=/tmp/a.wav=参考 文本") == (
        "m14",
        Path("/tmp/a.wav"),
        "参考 文本",
    )
    for bad in ("m14", "=a.wav", "m14="):
        with pytest.raises(ValueError):
            tool.parse_extra(bad)


def test_transcribe_always_names_the_model_before_the_file_part(
    tool, monkeypatch
) -> None:
    bodies: list[bytes] = []

    def opener(request, timeout=180.0):
        bodies.append(request.data)
        return io.BytesIO(json.dumps({"text": "先复习，再看错音报告。"}).encode())

    monkeypatch.setattr(tool.bench.urllib.request, "urlopen", opener)
    result = tool.transcribe(("http://asr/v1", "sensevoice"), b"RIFF-fake")
    assert (
        result["model"] == "sensevoice"
        and result["norm"] == "先复习再看错音报告"
        and result["ms"] >= 0
    )
    body = bodies[0]
    assert re.search(rb'name="model"\r\n\r\n(.*?)\r\n', body).group(1) == b"sensevoice"
    assert (
        body.index(b'name="model"')
        < body.index(b'name="file"')
        < body.index(b"RIFF-fake")
    )


def test_summarize_reports_scored_rows_separately_from_unscored(tool) -> None:
    engines = {"a": ("http://a/v1", "m"), "b": ("http://b/v1", "m")}

    def row(
        condition: str,
        reference,
        audio_s: float,
        wrong_a: bool,
        wrong_b: bool,
        ms_a: float,
        ms_b: float,
    ) -> dict:
        """wrong_*：该引擎把最后一个字认错（True）或全对（False）。"""

        def engine(wrong: bool, ms: float) -> dict:
            hypothesis = (reference[:-1] + "Z" if wrong else reference) or ""
            return {
                "cer": None if reference is None else 0.25 if wrong else 0.0,
                "norm": hypothesis,
                "ms": ms,
            }

        return {
            "condition": condition,
            "ref": reference,
            "audio_s": audio_s,
            "a": engine(wrong_a, ms_a),
            "b": engine(wrong_b, ms_b),
        }

    results = [  # norm 是引擎输出的归一化文本（小写），与 transcribe() 的返回一致
        row("synthetic-clean", "abcd", 2.0, False, True, 100.0, 300.0),
        row("synthetic-clean", "efgh", 4.0, True, False, 200.0, 500.0),
        row("real", None, 1.0, False, False, 90.0, 110.0),
    ]
    summary = tool.summarize(results, engines)
    assert set(summary) == {
        "synthetic-clean/a",
        "synthetic-clean/b",
        "real/a",
        "real/b",
    }
    a, b = summary["synthetic-clean/a"], summary["synthetic-clean/b"]
    assert (
        a["n"] == 2
        and a["scored"] == 2
        and a["corpus_cer"] == 0.125
        and a["mean_cer"] == 0.125
        and a["exact"] == 1
    )
    assert (a["latency_p50_ms"], a["latency_p90_ms"], a["latency_max_ms"]) == (
        100,
        200,
        200,
    )  # 最近秩分位
    assert a["rtf_median"] == 0.05 and b["exact"] == 1 and b["corpus_cer"] == 0.125
    # 没有参考文本的样本只计延迟，不计 CER
    assert summary["real/a"]["n"] == 1 and summary["real/a"]["scored"] == 0
    assert (
        summary["real/a"]["mean_cer"] is None and summary["real/a"]["corpus_cer"] == 0.0
    )


def test_build_items_follows_manifest_and_skips_missing_extras(
    tool, tmp_path, capsys
) -> None:
    for condition in ("clean", "degraded"):
        (tmp_path / condition).mkdir()
        for sample in ("00", "01"):
            (tmp_path / condition / f"{sample}.wav").write_bytes(b"RIFF")
    (tmp_path / "manifest.json").write_text(
        json.dumps(
            [
                {
                    "id": "00",
                    "category": "short",
                    "text": "这道题我不会。",
                    "audio_s": 1.0,
                },
                {
                    "id": "01",
                    "category": "number",
                    "text": "第三题选什么？",
                    "audio_s": 1.0,
                },
            ]
        ),
        encoding="utf-8",
    )
    present = tmp_path / "extra.wav"
    present.write_bytes(b"RIFF")
    items = tool.build_items(
        tmp_path,
        [("gone", tmp_path / "missing.wav", None), ("kept", present, "已知文本")],
    )
    assert [(item["condition"], item["id"]) for item in items[:4]] == [
        ("synthetic-clean", "00"),
        ("synthetic-degraded", "00"),
        ("synthetic-clean", "01"),
        ("synthetic-degraded", "01"),
    ]
    assert items[-1] == {
        "id": "kept",
        "condition": "real",
        "category": "real",
        "ref": "已知文本",
        "file": present,
    }
    expected_real = (
        2 if tool.WARMUP_SAMPLE.exists() else 1
    )  # 仓库自带的预热样本在则计入
    assert len([item for item in items if item["condition"] == "real"]) == expected_real
    assert "skip extra 'gone'" in capsys.readouterr().out


def test_main_rejects_bad_arguments_before_touching_any_endpoint(
    tool, tmp_path
) -> None:
    with pytest.raises(SystemExit) as missing:
        tool.main(["run"])
    with pytest.raises(SystemExit) as bad_engine:
        tool.main(["run", str(tmp_path), "--engine", "sensevoice"])
    with pytest.raises(SystemExit) as bad_extra:
        tool.main(["run", str(tmp_path), "--extra", "x"])
    with pytest.raises(SystemExit) as unknown:
        tool.main(["fly"])
    assert {
        missing.value.code,
        bad_engine.value.code,
        bad_extra.value.code,
        unknown.value.code,
    } == {2}
    assert not (tmp_path / "results.json").exists()


def test_default_engines_pin_each_model_explicitly(tool) -> None:
    # 生产端点配生产预加载的模型；评估实例只听回环地址
    assert tool.DEFAULT_ENGINES["sensevoice-cpu"] == (
        tool.bench.DEFAULT_ASR,
        tool.bench.DEFAULT_ASR_MODEL,
    )
    assert tool.DEFAULT_ENGINES["funasr-nano-gpu"] == (
        "http://127.0.0.1:8012/v1",
        "fun-asr-nano",
    )
    assert tool.IMPACT_ENGINE in tool.DEFAULT_ENGINES


def test_sample_texts_cover_every_category(tool) -> None:
    assert len(tool.TEXTS) == 25 and len({text for _category, text in tool.TEXTS}) == 25
    assert {category for category, _text in tool.TEXTS} == {
        "short",
        "sentence",
        "number",
        "mixed",
    }


def test_tool_is_stdlib_only_and_avoids_removed_modules() -> None:
    source = TOOL.read_text(encoding="utf-8")
    for forbidden in (
        "import requests",
        "import httpx",
        "import torch",
        "import audioop",
        "from fastapi",
    ):
        assert forbidden not in source  # audioop 在 Python 3.13 已移除
