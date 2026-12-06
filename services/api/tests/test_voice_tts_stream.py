"""独立复核 2026-12（语音升级）：TTS 流式 provider 与 `/voice/synthesize/stream` 路由。

- provider（httpx.MockTransport，无网络）：请求形状与整段路径同源（model/input）、
  HTTP 分块按样本重新切分（一个字节都不丢、每块偶数长度——分块边界与采样边界无关）、
  采样率取自 bridge 响应头、可选 Bearer、失败固定脱敏文案；
- 路由：线格式/首块耗时/provider 响应头、不支持的 provider → 404（客户端回落整段
  WAV）、首块之前失败 → 502、空流 → 502、流开始后失败 → 只收到首块。
"""
from __future__ import annotations

import asyncio
from typing import ClassVar

import httpx
import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app
from app.voice.providers import (
    TTS_STREAM_END_MARKER,
    TTS_STREAM_FORMAT,
    LocalCosyVoiceTtsProvider,
    ProviderUnavailable,
    SynthesisResult,
)

LOCAL_TTS_ENDPOINT = "http://127.0.0.1:8011/v1"
MODEL = "Fun-CosyVoice3-0.5B-2512"
_VOICE_ENV_KEYS = (
    "VOICE_MODE", "ASR_PROVIDER", "TTS_PROVIDER",
    "ASR_CLOUD_ENDPOINT", "ASR_CLOUD_API_KEY", "TTS_CLOUD_ENDPOINT", "TTS_CLOUD_API_KEY",
    "ASR_LOCAL_ENDPOINT", "ASR_LOCAL_MODEL", "ASR_LOCAL_API_KEY",
    "TTS_LOCAL_ENDPOINT", "TTS_LOCAL_MODEL", "TTS_LOCAL_API_KEY",
)


def _configure(monkeypatch, *, mode: str, tts_local: bool = True) -> None:
    for key in _VOICE_ENV_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("VOICE_MODE", mode)
    if tts_local:
        monkeypatch.setenv("TTS_LOCAL_ENDPOINT", LOCAL_TTS_ENDPOINT)
    get_settings.cache_clear()


@pytest.fixture(autouse=True)
def _reset_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


# ---------- provider：流式请求形状 / 线格式 / 失败语义 ----------


def _stream_response(chunks, *, headers=None) -> httpx.Response:
    """异步可迭代正文：httpx.AsyncClient.stream 要求响应流是 AsyncByteStream。"""
    async def body():
        for chunk in chunks:
            yield chunk

    return httpx.Response(200, headers=headers, content=body())



def _collect(provider: LocalCosyVoiceTtsProvider, text: str = "请听题") -> list[bytes]:
    async def body() -> list[bytes]:
        return [chunk async for chunk in provider.synthesize_stream(text)]

    return asyncio.run(body())


def test_local_cosyvoice_stream_request_shape_and_wire_format() -> None:
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        seen["url"] = str(request.url)
        seen["body"] = json.loads(request.content)
        seen["auth"] = request.headers.get("Authorization")
        return _stream_response(
            [b"\x01\x02", b"\x03", b"\x04\x05\x06", b"", b"\x07\x08"], headers={"X-Sample-Rate": "24000"},
        )

    provider = LocalCosyVoiceTtsProvider(LOCAL_TTS_ENDPOINT, transport=httpx.MockTransport(handler))
    chunks = _collect(provider)
    assert b"".join(chunks) == b"\x01\x02\x03\x04\x05\x06\x07\x08"  # 一个字节都不丢
    assert all(len(chunk) % 2 == 0 for chunk in chunks)  # 每块都是完整的 16 位样本
    assert seen["url"] == LOCAL_TTS_ENDPOINT + "/audio/speech/stream"
    assert seen["body"] == {"model": MODEL, "input": "请听题"}
    assert seen["auth"] is None  # 空 key 不发 Authorization
    assert provider.stream_sample_rate == 24000


#: bridge 一次真实响应的 HTTP 分块长度（2026-12-07 实测，httpx aiter_bytes 的产出边界）：
#: 与采样边界毫无关系，前两块是奇数
OBSERVED_HTTP_CHUNK_SIZES = (65529, 47751, 4082, 43918)


def _split(data: bytes, sizes: tuple[int, ...]) -> list[bytes]:
    chunks, offset = [], 0
    for size in sizes:
        chunks.append(data[offset:offset + size])
        offset += size
    if offset < len(data):
        chunks.append(data[offset:])
    return chunks


def test_stream_keeps_every_byte_when_http_chunks_are_odd_sized() -> None:
    """回归：分块按奇数边界切开时，音频不能丢、也不能错位。

    此前的实现把奇数长度的块整块丢掉——这一组分块下丢掉约七成音频，留下的块还错开
    一个字节，真机上播放出来是沙沙的噪音而不是语音。
    """
    pcm = b"".join((value % 32768).to_bytes(2, "little") for value in range(80640 * 2))  # 80,640 样本 = 161,280 字节
    sizes = OBSERVED_HTTP_CHUNK_SIZES
    chunks = _split(pcm, sizes)
    assert [len(chunk) for chunk in chunks][:4] == list(sizes)

    def handler(request: httpx.Request) -> httpx.Response:
        return _stream_response(chunks, headers={"X-Sample-Rate": "24000"})

    provider = LocalCosyVoiceTtsProvider(LOCAL_TTS_ENDPOINT, transport=httpx.MockTransport(handler))
    out = _collect(provider)

    assert b"".join(out) == pcm
    assert all(len(chunk) % 2 == 0 for chunk in out)
    # 每个产出的块从偶数偏移开始：按 16 位小端解码后就是原来的样本
    samples = [int.from_bytes(out[0][i:i + 2], "little") for i in range(0, min(len(out[0]), 4000), 2)]
    assert samples[:2000] == [value % 32768 for value in range(2000)]


@pytest.mark.parametrize(
    ("chunks", "expected"),
    [
        ([b"\x01\x02", b"\x03"], b"\x01\x02"),  # 流末尾孤立的半个样本：播不了，丢弃
        ([b"\x01", b"\x02\x03", b"\x04"], b"\x01\x02\x03\x04"),  # 逐字节到达也能拼回完整样本
        ([b"", b"", b"\x01\x02"], b"\x01\x02"),  # 空块不产出
    ],
)
def test_stream_reassembles_whole_samples(chunks: list[bytes], expected: bytes) -> None:
    provider = LocalCosyVoiceTtsProvider(
        LOCAL_TTS_ENDPOINT, transport=httpx.MockTransport(lambda request: _stream_response(chunks)),
    )
    out = _collect(provider)
    assert b"".join(out) == expected
    assert all(len(chunk) % 2 == 0 for chunk in out)


def test_local_cosyvoice_stream_sends_bearer_when_key_configured() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("Authorization") == "Bearer local-test-key"
        return _stream_response([b"\x00\x00"])

    provider = LocalCosyVoiceTtsProvider(
        LOCAL_TTS_ENDPOINT, api_key="local-test-key", transport=httpx.MockTransport(handler),
    )
    assert _collect(provider) == [b"\x00\x00"]
    assert provider.stream_sample_rate == LocalCosyVoiceTtsProvider.DEFAULT_STREAM_SAMPLE_RATE


@pytest.mark.parametrize("status", [503, 500, 404])
def test_local_cosyvoice_stream_http_error_is_sanitized(status: int) -> None:
    provider = LocalCosyVoiceTtsProvider(
        LOCAL_TTS_ENDPOINT, transport=httpx.MockTransport(lambda request: httpx.Response(status, text="leak")),
    )
    with pytest.raises(ProviderUnavailable, match=f"本地 TTS 端点返回 HTTP {status}") as caught:
        _collect(provider)
    assert "127.0.0.1" not in str(caught.value) and "leak" not in str(caught.value)


def test_local_cosyvoice_stream_network_failure_is_sanitized() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection to http://127.0.0.1:8011 refused")

    provider = LocalCosyVoiceTtsProvider(LOCAL_TTS_ENDPOINT, transport=httpx.MockTransport(handler))
    with pytest.raises(ProviderUnavailable, match="本地 TTS 请求失败（网络错误或超时）"):
        _collect(provider)


# ---------- 路由：/api/v1/voice/synthesize/stream ----------


class _StreamStubTts:
    name = "local-cosyvoice"
    stream_sample_rate = 24000
    error: str | None = None
    chunks: ClassVar[list[bytes]] = [b"\x01\x00\x02\x00", b"\x03\x00"]
    fail_after_first: bool = False

    def __init__(self, *args, **kwargs) -> None: ...

    async def synthesize(self, text: str) -> SynthesisResult:
        return SynthesisResult(audio=b"RIFF", audio_format="wav", provider=self.name, latency_ms=1)

    async def synthesize_stream(self, text: str):
        if _StreamStubTts.error:
            raise ProviderUnavailable(_StreamStubTts.error)
        for index, chunk in enumerate(_StreamStubTts.chunks):
            yield chunk
            if _StreamStubTts.fail_after_first and index == 0:
                raise ProviderUnavailable("mid-stream boom")


@pytest.fixture()
def _stub_stream_tts(monkeypatch):
    _StreamStubTts.error = None
    _StreamStubTts.chunks = [b"\x01\x00\x02\x00", b"\x03\x00"]
    _StreamStubTts.fail_after_first = False
    monkeypatch.setattr("app.api.routes.voice.LocalCosyVoiceTtsProvider", _StreamStubTts)
    yield


def test_stream_route_returns_pcm_chunks_with_format_headers(monkeypatch, _stub_stream_tts) -> None:
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "请听题"})
    assert response.status_code == 200
    assert response.content == b"\x01\x00\x02\x00\x03\x00" + TTS_STREAM_END_MARKER  # 音频块 + 结束标记
    assert response.headers["content-type"].startswith("application/octet-stream")
    assert response.headers["x-audio-format"] == TTS_STREAM_FORMAT == "pcm_s16le"
    assert response.headers["x-audio-sample-rate"] == "24000"
    assert response.headers["x-audio-channels"] == "1"
    assert response.headers["x-voice-provider"] == "local-cosyvoice"
    assert response.headers["x-voice-fallback"] == "0"
    assert int(response.headers["x-first-audio-ms"]) >= 0


def test_stream_route_unsupported_provider_is_404_so_client_falls_back(monkeypatch) -> None:
    """替身 provider 未配置（tone，无流式能力）→ 404：整段 /synthesize 仍可用。"""
    _configure(monkeypatch, mode="local", tts_local=False)
    with TestClient(create_app(None)) as client:
        streamed = client.post("/api/v1/voice/synthesize/stream", json={"text": "文本"})
        whole = client.post("/api/v1/voice/synthesize", json={"text": "文本"})
    assert streamed.status_code == 404
    assert "不支持流式" in streamed.json()["detail"]
    assert whole.status_code == 200 and whole.headers["content-type"] == "audio/wav"


def test_stream_route_first_chunk_failure_is_sanitized_502(monkeypatch, _stub_stream_tts) -> None:
    _StreamStubTts.error = "本地 TTS 端点返回 HTTP 503"
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "文本"})
    assert response.status_code == 502
    assert response.json() == {"detail": "本地 TTS 端点返回 HTTP 503"}
    for marker in ("8011", "127.0.0.1"):
        assert marker not in response.text


def test_stream_route_empty_stream_is_502(monkeypatch, _stub_stream_tts) -> None:
    _StreamStubTts.chunks = []
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "文本"})
    assert response.status_code == 502
    assert response.json() == {"detail": "本地 TTS 响应音频为空"}


def test_stream_route_failure_after_first_chunk_ends_without_end_marker(monkeypatch, _stub_stream_tts) -> None:
    """流开始后失败：头已发出，改不了状态码——只能不给结束标记。客户端只有看到
    TTS_STREAM_END_MARKER 才把朗读记为完成，否则如实失败（不把截断的音频当作完整播报）。
    不用「连接中断」当信号：BaseHTTPMiddleware 会把内层流的异常退出转成干净结束。"""
    _StreamStubTts.fail_after_first = True
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "文本"})
    assert response.status_code == 200
    assert response.content == b"\x01\x00\x02\x00"  # 只有首块，没有结束标记


def test_stream_end_marker_is_even_length_and_not_silence() -> None:
    """标记必须是 PCM16 完整样本的整数倍（不破坏样本对齐），且不能是静音（全 0）。"""
    assert len(TTS_STREAM_END_MARKER) % 2 == 0
    assert set(TTS_STREAM_END_MARKER) != {0}
    assert len(TTS_STREAM_END_MARKER) >= 8


def test_stream_route_delivers_every_byte_of_odd_sized_http_chunks(monkeypatch) -> None:
    """端到端（路由 + 真实 provider 代码，只把网络换成假传输）：客户端收到的正文
    必须是 bridge 给出的全部 PCM 字节再加结束标记——分块是奇数长度也一样。"""
    pcm = b"".join((value % 32768).to_bytes(2, "little") for value in range(80640 * 2))

    class _OddChunkedBridge(LocalCosyVoiceTtsProvider):
        def __init__(self, *args, **kwargs) -> None:
            kwargs["transport"] = httpx.MockTransport(
                lambda request: _stream_response(_split(pcm, OBSERVED_HTTP_CHUNK_SIZES), headers={"X-Sample-Rate": "24000"})
            )
            super().__init__(*args, **kwargs)

    monkeypatch.setattr("app.api.routes.voice.LocalCosyVoiceTtsProvider", _OddChunkedBridge)
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "请听题"})
    assert response.status_code == 200
    assert response.content == pcm + TTS_STREAM_END_MARKER
    assert response.headers["x-audio-sample-rate"] == "24000"


def test_stream_route_disables_proxy_buffering(monkeypatch, _stub_stream_tts) -> None:
    """nginx 缺省缓冲上游响应：首块要立即透到客户端，否则渐进播放名存实亡。"""
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "文本"})
    assert response.headers["x-accel-buffering"] == "no"
    assert response.headers["cache-control"] == "no-store"


def test_stream_headers_are_exposed_cross_origin(monkeypatch, _stub_stream_tts) -> None:
    """Web 与 API 跨源（本地开发即如此）：浏览器只让脚本读到被显式暴露的响应头——
    流式线格式与通道身份不暴露的话客户端读不到 X-Audio-*，渐进播放会静默退回整段。"""
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post(
            "/api/v1/voice/synthesize/stream", json={"text": "文本"}, headers={"Origin": "http://127.0.0.1:3010"},
        )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3010"
    exposed = {name.strip() for name in response.headers["access-control-expose-headers"].lower().split(",")}
    assert {"x-audio-format", "x-audio-sample-rate", "x-audio-channels", "x-voice-provider", "x-voice-fallback"} <= exposed
