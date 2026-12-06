"""音频内容自检（标准库，无 numpy）：合成出来的字节像不像语音。

「接口 200、有音频流」不等于「读出来的是话」。2026-12-07 之前，流式朗读在真机上一直是
沙沙的噪音，而冒烟只查了 RIFF 头和非空——写检查的人听不到声音，就只能量。
这里给一个不依赖模型的波形指标（早失败、给数字）；硬门仍然是
「合成 → ASR 听写 → 与输入文本比对」（tools/voice/smoke_local_voice.py）。
"""
from __future__ import annotations

import array
import io
import itertools
import sys
import unicodedata
import wave
from difflib import SequenceMatcher

#: 相邻样本跳变超过这个幅度（16 位满量程 32768）算「乱跳」。24 kHz 下的语音很平滑：
#: 实测正常朗读的乱跳占比是 0.00%–0.14%；16 位样本高低字节错位后是 61%
JUMP_THRESHOLD = 8000
#: 乱跳占比超过它就不像语音（正常值的几十倍）
JUMP_RATIO_LIMIT = 0.05


def pcm16_samples(pcm: bytes) -> array.array:
    """16 位小端单声道字节 → 样本；末尾孤立的半个样本忽略。"""
    samples = array.array("h")
    samples.frombytes(pcm[: len(pcm) // 2 * 2])
    if sys.byteorder != "little":  # pragma: no cover —— 部署面只有小端机器
        samples.byteswap()
    return samples


def large_jump_ratio(pcm: bytes, threshold: int = JUMP_THRESHOLD) -> float:
    """相邻样本跳变超过 threshold 的占比。字节错位 / 把压缩数据当 PCM 播都会让它飙升。"""
    samples = pcm16_samples(pcm)
    if len(samples) < 2:
        return 0.0
    jumps = sum(1 for previous, current in itertools.pairwise(samples) if abs(current - previous) > threshold)
    return jumps / (len(samples) - 1)


def waveform_verdict(pcm: bytes) -> tuple[bool, str]:
    """波形层面的粗判：返回 (像不像语音, 说明)。不像时不猜原因，只给数字。"""
    if len(pcm) < 2:
        return False, "音频为空"
    ratio = large_jump_ratio(pcm)
    if ratio > JUMP_RATIO_LIMIT:
        return False, (
            f"样本乱跳占比 {ratio:.1%}（上限 {JUMP_RATIO_LIMIT:.0%}）：不像语音，"
            "多半是样本字节错位或把别的格式当成了 PCM"
        )
    return True, f"样本乱跳占比 {ratio:.2%}"


def wrap_pcm16_wav(pcm: bytes, sample_rate: int) -> bytes:
    """裸 PCM16/mono 包成 WAV（给只收 WAV 的听写接口用）。"""
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(sample_rate)
        writer.writeframes(pcm[: len(pcm) // 2 * 2])
    return buffer.getvalue()


def _comparable(text: str) -> str:
    """忽略大小写、空白与标点：听写常丢句末标点，或换一种逗号。"""
    return "".join(
        char for char in text.casefold()
        if not char.isspace() and not unicodedata.category(char).startswith("P")
    )


#: 听写与输入文本的相似度下限（字符级，按去掉大小写、空白与标点之后的文本算）。
#: 实测：字节错位的音频听写出来是残句，0.67 / 0.77；正常朗读逐字一致（1.00），
#: 偶尔听错一两个字也在 0.93 以上
TRANSCRIPT_SIMILARITY_LIMIT = 0.9


def transcript_similarity(expected: str, transcript: str) -> float:
    """听写与输入文本有多像（0–1）；期望文本为空记 0（防空过）。"""
    wanted = _comparable(expected)
    if not wanted:
        return 0.0
    return SequenceMatcher(None, wanted, _comparable(transcript), autojunk=False).ratio()


def transcript_matches(expected: str, transcript: str) -> bool:
    """听写与输入文本对得上：听写里能找到输入文本，或者两者足够像（都忽略大小写、空白与标点）。

    听写偶尔听错一两个字不算失败；字节错位的音频听出来的残句（缺字、多字）对不上。
    期望文本为空不算（防空过）。
    """
    wanted = _comparable(expected)
    return bool(wanted) and (
        wanted in _comparable(transcript)
        or transcript_similarity(wanted, transcript) >= TRANSCRIPT_SIMILARITY_LIMIT
    )
