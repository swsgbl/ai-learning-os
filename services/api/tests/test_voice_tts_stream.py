"""独立复核 2026-12（语音升级）：TTS 流式 provider 与 `/voice/synthesize/stream` 路由。

- provider（httpx.MockTransport，无网络）：请求形状与整段路径同源（model/input）、
  空块与奇数字节块被丢弃、采样率取自 bridge 响应头、可选 Bearer、失败固定脱敏文案；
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
            [b"\x01\x02", b"\x03\x04", b"", b"\x05"], headers={"X-Sample-Rate": "24000"},
        )

    provider = LocalCosyVoiceTtsProvider(LOCAL_TTS_ENDPOINT, transport=httpx.MockTransport(handler))
    chunks = _collect(provider)
    assert chunks == [b"\x01\x02", b"\x03\x04"]  # 空块与奇数字节块被丢弃
    assert seen["url"] == LOCAL_TTS_ENDPOINT + "/audio/speech/stream"
    assert seen["body"] == {"model": MODEL, "input": "请听题"}
    assert seen["auth"] is None  # 空 key 不发 Authorization
    assert provider.stream_sample_rate == 24000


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
    assert response.content == b"\x01\x00\x02\x00\x03\x00"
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


def test_stream_route_failure_after_first_chunk_keeps_first_chunk_only(monkeypatch, _stub_stream_tts) -> None:
    _StreamStubTts.fail_after_first = True
    _configure(monkeypatch, mode="local")
    with TestClient(create_app(None)) as client:
        response = client.post("/api/v1/voice/synthesize/stream", json={"text": "文本"})
    assert response.status_code == 200
    assert response.content == b"\x01\x00\x02\x00"  # 流提前结束：只有首块，不冒充完整音频
