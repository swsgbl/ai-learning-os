"""音频内容自检（app/voice/audio_checks.py）：合成出来的字节像不像语音。

背景：2026-12-07 之前流式朗读在真机上一直是沙沙的噪音，而冒烟只查了
「接口 200 / RIFF 头 / 非空」。这里守住两件事——波形层面能认出字节错位，
听写比对的判定不会空过。
"""
from __future__ import annotations

import io
import math
import random
import struct
import wave

import pytest

from app.voice.audio_checks import (
    JUMP_RATIO_LIMIT,
    JUMP_THRESHOLD,
    TRANSCRIPT_SIMILARITY_LIMIT,
    large_jump_ratio,
    pcm16_samples,
    transcript_matches,
    transcript_similarity,
    waveform_verdict,
    wrap_pcm16_wav,
)

RATE = 24000
SENTENCE = "二分查找在一个已排序数组的平均时间复杂度是对数。"


def _smooth_pcm(seconds: float = 0.5, rate: int = RATE) -> bytes:
    """平滑信号：两个低频正弦叠加、带慢包络——和真实语音一样，相邻样本差很小。"""
    out = bytearray()
    for n in range(int(seconds * rate)):
        value = 8000 * math.sin(2 * math.pi * 220 * n / rate) + 3000 * math.sin(2 * math.pi * 570 * n / rate)
        value *= 0.6 + 0.4 * math.sin(2 * math.pi * 3 * n / rate)
        out += struct.pack("<h", int(value))
    return bytes(out)


def test_smooth_signal_passes_with_a_wide_margin() -> None:
    speech_like, why = waveform_verdict(_smooth_pcm())
    assert speech_like, why
    assert large_jump_ratio(_smooth_pcm()) < JUMP_RATIO_LIMIT / 10


@pytest.mark.parametrize("shift", [1, 3])
def test_byte_misaligned_signal_is_recognized_as_not_speech(shift: int) -> None:
    """16 位样本的高低字节错位（流式适配器丢奇数块后的真实形态）：每个样本在正负几万之间乱跳。"""
    misaligned = b"\x00" * shift + _smooth_pcm()
    speech_like, why = waveform_verdict(misaligned)
    assert not speech_like
    assert "不像语音" in why
    assert large_jump_ratio(misaligned) > JUMP_RATIO_LIMIT * 5


def test_random_bytes_are_not_speech() -> None:
    rng = random.Random(20261207)
    noise = bytes(rng.getrandbits(8) for _ in range(24000))
    assert waveform_verdict(noise)[0] is False


def test_only_whole_samples_are_decoded() -> None:
    assert pcm16_samples(b"\x01\x02\xff\xff\x03").tolist() == [0x0201, -1]  # 末尾半个样本忽略
    assert pcm16_samples(b"").tolist() == []


def test_empty_or_tiny_audio_is_not_speech() -> None:
    assert waveform_verdict(b"") == (False, "音频为空")
    assert waveform_verdict(b"\x01")[0] is False
    assert large_jump_ratio(b"\x01\x02") == 0.0  # 只有一个样本：没有相邻跳变


def test_wrap_pcm16_wav_round_trips_samples_and_drops_half_sample() -> None:
    pcm = _smooth_pcm(0.1) + b"\x7f"
    wav = wrap_pcm16_wav(pcm, RATE)
    with wave.open(io.BytesIO(wav)) as reader:
        assert (reader.getnchannels(), reader.getsampwidth(), reader.getframerate()) == (1, 2, RATE)
        assert reader.readframes(reader.getnframes()) == pcm[:-1]
    assert wav[:4] == b"RIFF" and wav[8:12] == b"WAVE"


def test_thresholds_match_the_measurements_that_motivated_them() -> None:
    """正常朗读的乱跳占比 0.00%–0.14%，字节错位后 61%：上限取在两者之间且都差一个数量级以上。"""
    assert 10 * 0.0014 < JUMP_RATIO_LIMIT < 0.61 / 5
    assert JUMP_THRESHOLD == 8000


@pytest.mark.parametrize(
    ("expected", "transcript", "matches"),
    [
        (SENTENCE, SENTENCE, True),
        (SENTENCE, SENTENCE.rstrip("。"), True),  # 听写常丢句末标点
        ("AI Learning OS 本地语音链路", "ai learning os 本地语音链路冒烟检查", True),  # 忽略大小写
        ("", "随便什么", False),  # 期望为空：不算对得上（防空过）
        ("   ", "随便什么", False),
        # 听错一两个字不算失败
        (SENTENCE, "二分查找在一个已排序数组的平均时间复杂度是导数", True),  # 换一个字
        (SENTENCE, "二分查找在一个已排序数组的平均时间复杂度对数", True),  # 漏一个字
        # 字节错位的音频听写出来是残句（2026-12-07 实测的两条）：不算对得上
        (SENTENCE, "二分查找据数组的平均时间度是对数", False),
        (SENTENCE, "二分查找据数组其平均时间度弐对数", False),
        (SENTENCE, "二分查找在一个已排序数组", False),  # 只有前半句
        (SENTENCE, "今天天气不错", False),
    ],
)
def test_transcript_matches(expected: str, transcript: str, matches: bool) -> None:
    assert transcript_matches(expected, transcript) is matches


def test_similarity_limit_sits_between_real_speech_and_misaligned_audio() -> None:
    """下限取在两者之间：残句 0.77 不过（差 0.13），听错两个字 0.94 过（差 0.04）。"""
    two_wrong = transcript_similarity(SENTENCE, "二分查找在一个已排序数组的平均时间复杂度是导数嗯")
    residue = transcript_similarity(SENTENCE, "二分查找据数组的平均时间度是对数")
    assert residue + 0.1 <= TRANSCRIPT_SIMILARITY_LIMIT <= two_wrong - 0.03
    # 落在下限上算对得上（含等号）；差一个字就不算
    assert transcript_matches("abcdefghij", "abcdefgxij") is True  # 相似度恰为 0.9
    assert transcript_similarity("", "随便什么") == 0.0  # 期望为空：不给出相似度
