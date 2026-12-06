#!/usr/bin/env python
"""M14-01 本地真实语音引擎冒烟：探测 FunASR ASR 与 CosyVoice bridge TTS（真实 HTTP）。

用途（仅运维/开发显式执行，本仓库测试套件不运行本脚本）：确认本地部署的
local-funasr / local-cosyvoice 引擎真实可用——走主 API 同款 adapter
（app.voice.providers 的 LocalFunAsrAsrProvider / LocalCosyVoiceTtsProvider），
不做任何 mock，绝不虚构「通过」。

查的是「读出来的是不是这句话」，不只是「接口通、有字节」（2026-12-07 补——此前流式
朗读在真机上一直是沙沙的噪音，而这支冒烟只查整段 WAV 的 RIFF 头和非空，所以没拦住）：
- TTS 整段（/audio/speech，WAV）与 TTS 流式（/audio/speech/stream，PCM16，App 与网页
  实际走的那条）：每块长度为偶数、字节流像语音（样本不乱跳，见 app/voice/audio_checks.py）；
- 「合成 → ASR 听写 → 与输入文本比对」：听写里找不到输入文本即 FAIL。

输入（全部经环境变量，均可选覆盖）：
- ASR_LOCAL_ENDPOINT   默认 http://127.0.0.1:8010/v1（bootstrap_funasr_wsl.sh）
- TTS_LOCAL_ENDPOINT   默认 http://127.0.0.1:8011/v1（bootstrap_cosyvoice_wsl.sh）
- ASR_LOCAL_MODEL / TTS_LOCAL_MODEL / ASR_LOCAL_API_KEY / TTS_LOCAL_API_KEY
  （与主 API 同名设置；key 可选——本地服务默认无鉴权，注入后不回显）
- ASR_SMOKE_AUDIO      真实短语音 WAV 路径；缺省时下载官方样例到
                       gitignored artifacts（FunAudioLLM/CosyVoice 仓库 asset，
                       中文短句），已存在则复用（离线时请显式指定路径）
- ASR_SMOKE_EXPECTED_TEXT  设置时要求其 casefold 出现在 casefold 转写中
- VOICE_SMOKE_TEXT     TTS 合成文本（默认一句中文）
- VOICE_SMOKE_EXPECTED_TEXT  听写比对用的期望文本；缺省用合成文本本身（听写对英文、
                       数字、标点有出入时，把它设成句子里稳定的一段）

输出：每步 latency_ms / bytes / RIFF/WAV / 文本结果与 PASS/FAIL；任一 FAIL
则 exit 1。输出不包含任何 key；endpoint 为本机 loopback，可打印。
loopback 健康探测与 provider 调用均绕过系统/环境代理（trust_env=False，
M14-106——Windows 注册表/环境系统代理不得劫持 127.0.0.1 探测造成假失败）。

用法（Windows/PowerShell，先启动两个 bootstrap 脚本的 WSL 服务）：
  python tools/voice/smoke_local_voice.py
"""
from __future__ import annotations

import asyncio
import io
import os
import sys
import time
import urllib.request
import wave
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _locate_api_package_root() -> Path:
    """定位含 ``app`` 包的目录：源码 checkout（仓库根/services/api）与
    容器 /app 布局（M14-211 打包面，探针位于 /app/tools/voice）双兼容——
    按 ``app/voice/providers.py`` 标记探测，两个候选都落空时明确报错，
    不允许 ModuleNotFoundError 含混失败。"""
    for candidate in (REPO_ROOT / "services" / "api", REPO_ROOT):
        if (candidate / "app" / "voice" / "providers.py").is_file():
            return candidate
    raise RuntimeError(
        "app.voice.providers 未找到：期望位于源码仓库 services/api 或容器"
        " /app（services/api Dockerfile 需打包 app 包）"
    )


sys.path.insert(0, str(_locate_api_package_root()))

from app.voice.audio_checks import transcript_matches, waveform_verdict, wrap_pcm16_wav
from app.voice.providers import (
    LocalCosyVoiceTtsProvider,
    LocalFunAsrAsrProvider,
    ProviderUnavailable,
)

TAG = "[smoke-local-voice]"
#: 官方中文样例（FunAudioLLM/CosyVoice 仓库 asset；与 TTS zero-shot prompt 同源）
DEFAULT_SAMPLE_URL = "https://raw.githubusercontent.com/FunAudioLLM/CosyVoice/main/asset/zero_shot_prompt.wav"
#: 纯中文短句：本地 ASR 对它的听写稳定（镜像冒烟与现网验证里合成并听写了 10 次，全部对得上）。
#: 此前用的「AI Learning OS 本地语音链路冒烟检查。」里夹着英文，听写有时把那几个字母
#: 听成别的词（相似度 0.57），冒烟会时过时不过
DEFAULT_SMOKE_TEXT = "二分查找在一个已排序数组的平均时间复杂度是对数。"


def _say(message: str) -> None:
    print(f"{TAG} {message}", flush=True)


def _fail(message: str) -> None:
    print(f"{TAG} FAIL: {message}", file=sys.stderr, flush=True)


def _health_url(endpoint: str) -> str:
    """{endpoint}/health——endpoint 含 /v1 前缀时挂在服务根上。"""
    base = endpoint.rstrip("/")
    base = base.removesuffix("/v1")
    return f"{base}/health"


def _prepare_sample_audio() -> Path | None:
    """ASR 样例：ASR_SMOKE_AUDIO 显式路径优先；否则下载官方样例到 gitignored artifacts。"""
    explicit = os.environ.get("ASR_SMOKE_AUDIO", "").strip()
    if explicit:
        path = Path(explicit)
        if not path.is_file():
            _fail(f"ASR_SMOKE_AUDIO 指向的文件不存在: {explicit}")
            return None
        return path
    target = REPO_ROOT / "artifacts" / "voice" / "smoke" / "asr_sample_zh.wav"
    if target.is_file() and target.stat().st_size > 0:
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    _say(f"下载官方中文样例到 gitignored artifacts（{DEFAULT_SAMPLE_URL.rsplit('/', 1)[-1]}）")
    try:
        with urllib.request.urlopen(DEFAULT_SAMPLE_URL, timeout=60) as response:
            data = response.read()
    except OSError as cause:
        _fail(f"样例下载失败（离线时请用 ASR_SMOKE_AUDIO= 指定本地 WAV）: {type(cause).__name__}")
        return None
    if not data:
        _fail("样例下载内容为空")
        return None
    target.write_bytes(data)
    return target


def _probe_health(endpoint: str, label: str) -> bool:
    import httpx

    try:
        # M14-106：loopback 健康探测绕过系统/环境代理——Windows 注册表代理会连
        # 127.0.0.1 一起劫持，造成引擎在线却探测不可达的假失败；与本地 provider
        # 的 trust_env=False 同口径，10s 超时契约不变。
        response = httpx.get(_health_url(endpoint), timeout=10.0, trust_env=False)
    except httpx.HTTPError:
        _say(f"{label} health: 不可达（服务未启动？）")
        return False
    _say(f"{label} health: HTTP {response.status_code}")
    return response.status_code == 200


def _asr_settings() -> tuple[str, str, str]:
    endpoint = os.environ.get("ASR_LOCAL_ENDPOINT", "http://127.0.0.1:8010/v1").strip()
    model = os.environ.get("ASR_LOCAL_MODEL", "sensevoice").strip() or "sensevoice"
    return endpoint, model, os.environ.get("ASR_LOCAL_API_KEY", "").strip()


def _tts_settings() -> tuple[str, str, str, str]:
    endpoint = os.environ.get("TTS_LOCAL_ENDPOINT", "http://127.0.0.1:8011/v1").strip()
    model = os.environ.get("TTS_LOCAL_MODEL", "Fun-CosyVoice3-0.5B-2512").strip() or "Fun-CosyVoice3-0.5B-2512"
    api_key = os.environ.get("TTS_LOCAL_API_KEY", "").strip()
    text = os.environ.get("VOICE_SMOKE_TEXT", "").strip() or DEFAULT_SMOKE_TEXT
    return endpoint, model, api_key, text


def probe_asr(audio: bytes) -> bool:
    endpoint, model, api_key = _asr_settings()
    if not _probe_health(endpoint, "asr"):
        return False
    provider = LocalFunAsrAsrProvider(endpoint, api_key, model)
    try:
        result = asyncio.run(provider.transcribe(audio))
    except ProviderUnavailable as cause:
        # cause 文案为 provider 固定脱敏消息（不含 endpoint/key）
        _fail(f"本地 ASR 不可用: {cause}")
        return False
    _say(f"asr provider={result.provider} latency_ms={result.latency_ms} "
         f"confidence={result.confidence:.3f} transcript_bytes={len(result.text.encode('utf-8'))}")
    _say(f"asr 文本结果: {result.text!r}")
    if not result.text.strip():
        _fail("ASR 转写为空（PASS 需要非空转写文本）")
        return False
    expected = os.environ.get("ASR_SMOKE_EXPECTED_TEXT", "").strip()
    if expected and expected.casefold() not in result.text.casefold():
        _fail("ASR 转写未包含期望文本（ASR_SMOKE_EXPECTED_TEXT 的 casefold 包含比对失败）")
        return False
    return True


def _roundtrip(label: str, wav: bytes, expected: str, asr: LocalFunAsrAsrProvider) -> bool:
    """合成 → 听写 → 比对：听写里找不到输入文本，就不能说「读出来的是这句话」。"""
    try:
        result = asyncio.run(asr.transcribe(wav))
    except ProviderUnavailable as cause:
        _fail(f"{label} 听写失败，无法证明读出来的是话: {cause}")
        return False
    _say(f"{label} 听写: {result.text!r}")
    if not transcript_matches(expected, result.text):
        _fail(f"{label} 听写与输入文本对不上（期望包含 {expected!r}）——读出来的多半不是这句话")
        return False
    return True


def _check_speech_like(label: str, pcm: bytes) -> bool:
    speech_like, why = waveform_verdict(pcm)
    _say(f"{label} {why}")
    if not speech_like:
        _fail(f"{label} {why}")
    return speech_like


def probe_tts(asr: LocalFunAsrAsrProvider | None) -> bool:
    endpoint, model, api_key, text = _tts_settings()
    expected = os.environ.get("VOICE_SMOKE_EXPECTED_TEXT", "").strip() or text
    if not _probe_health(endpoint, "tts"):
        return False
    provider = LocalCosyVoiceTtsProvider(endpoint, api_key, model)
    try:
        result = asyncio.run(provider.synthesize(text))
    except ProviderUnavailable as cause:
        _fail(f"本地 TTS 不可用: {cause}")
        return False
    is_riff = result.audio[:4] == b"RIFF" and result.audio[8:12] == b"WAVE"
    _say(f"tts provider={result.provider} latency_ms={result.latency_ms} "
         f"audio_bytes={len(result.audio)} riff_wav={'yes' if is_riff else 'NO'}")
    if not result.audio:
        _fail("TTS 响应音频为空")
        return False
    if not is_riff:
        _fail("TTS 响应不带 RIFF/WAV 头（请求了 response_format=wav）")
        return False
    with wave.open(io.BytesIO(result.audio)) as reader:
        pcm = reader.readframes(reader.getnframes())
    if not _check_speech_like("tts", pcm):
        return False
    if asr is None:
        _say("tts 听写比对跳过：ASR 探针未通过")
        return True
    return _roundtrip("tts", result.audio, expected, asr)


def probe_tts_stream(asr: LocalFunAsrAsrProvider | None) -> bool:
    """流式合成（App 与网页实际走的那条）：PCM16 分块 → 字节流像语音 → 听写比对。"""
    endpoint, model, api_key, text = _tts_settings()
    expected = os.environ.get("VOICE_SMOKE_EXPECTED_TEXT", "").strip() or text
    if not _probe_health(endpoint, "tts"):
        return False
    provider = LocalCosyVoiceTtsProvider(endpoint, api_key, model)

    async def collect() -> tuple[list[bytes], int]:
        chunks: list[bytes] = []
        first_ms = -1
        started = time.perf_counter()
        async for chunk in provider.synthesize_stream(text):
            if first_ms < 0:
                first_ms = int((time.perf_counter() - started) * 1000)
            chunks.append(chunk)
        return chunks, first_ms

    try:
        chunks, first_ms = asyncio.run(collect())
    except ProviderUnavailable as cause:
        _fail(f"本地 TTS 流式不可用: {cause}")
        return False
    pcm = b"".join(chunks)
    rate = provider.stream_sample_rate
    _say(f"tts_stream first_chunk_ms={first_ms} chunks={len(chunks)} pcm_bytes={len(pcm)} "
         f"sample_rate={rate} seconds={len(pcm) / 2 / rate:.2f}")
    if not chunks:
        _fail("TTS 流式响应为空")
        return False
    if any(len(chunk) % 2 for chunk in chunks):
        _fail("TTS 流式出现了奇数长度的块（不是完整的 16 位样本）")
        return False
    if not _check_speech_like("tts_stream", pcm):
        return False
    if asr is None:
        _say("tts_stream 听写比对跳过：ASR 探针未通过")
        return True
    return _roundtrip("tts_stream", wrap_pcm16_wav(pcm, rate), expected, asr)


def main() -> int:
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
        except (AttributeError, ValueError):  # pragma: no cover —— 非 Windows 控制台
            pass
    ok_asr = ok_tts = ok_stream = False
    sample = _prepare_sample_audio()
    if sample is None:
        _fail("ASR 样例不可用（ASR 探针无法执行）")
    else:
        audio = sample.read_bytes()
        if not audio:
            _fail("ASR 样例文件为空")
        else:
            _say(f"asr 样例: {sample.name} ({len(audio)} bytes)")
            ok_asr = probe_asr(audio)
    asr = None
    if ok_asr:
        endpoint, model, api_key = _asr_settings()
        asr = LocalFunAsrAsrProvider(endpoint, api_key, model)
    ok_tts = probe_tts(asr)
    ok_stream = probe_tts_stream(asr)
    _say(f"asr={'PASS' if ok_asr else 'FAIL'} tts={'PASS' if ok_tts else 'FAIL'} "
         f"tts_stream={'PASS' if ok_stream else 'FAIL'}")
    if not (ok_asr and ok_tts and ok_stream):
        _fail("本地语音引擎冒烟未全部通过（见上方 FAIL 明细）")
        return 1
    print(f"{TAG} ALL LOCAL VOICE SMOKE CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
