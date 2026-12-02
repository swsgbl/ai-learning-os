"""独立复核 2026-12（语音升级）：CosyVoice bridge 流式合成端点 + 加载后预热。

`/v1/audio/speech/stream` 是整段 WAV 端点之外的增量面：上游 token 级流式
（stream=True）逐块返回 PCM16/mono 裸字节。本文件用 duck-typed fake 引擎锁定：

- 线格式契约：每块都是完整样本的整数倍字节、little-endian PCM16、越界钳制；
  响应头给出格式/采样率/声道数；空块与奇数字节块被丢弃（fail-closed）；
- 校验语义与整段端点逐条一致：未就绪 503、未知模型 404、Bearer 鉴权 401；
- 首块之前的失败仍是 500 + 固定脱敏 JSON；流开始后的失败只表现为流提前结束；
- 预热 fail-soft：预热异常绝不翻转 phase（ready 仍是 ready），结果可内省。

零 torch 依赖：fake 张量只实现 detach/float/cpu/reshape/shape/切片/tolist。
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[3]
BRIDGE = REPO_ROOT / "tools" / "voice" / "cosyvoice_openai_bridge.py"
MODEL_NAME = "Fun-CosyVoice3-0.5B-2512"


def _load_bridge():
    spec = importlib.util.spec_from_file_location("cosyvoice_openai_bridge_stream", BRIDGE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class _FakeFlat:
    """已展平的 fake 张量：只实现 synthesize_stream 用到的方法链。"""

    def __init__(self, samples: list[float]) -> None:
        self._samples = samples
        self.shape = (len(samples),)

    def detach(self) -> _FakeFlat:
        return self

    def float(self) -> _FakeFlat:
        return self

    def cpu(self) -> _FakeFlat:
        return self

    def reshape(self, *_shape: int) -> _FakeFlat:
        return self

    def __getitem__(self, item: slice) -> _FakeFlat:
        return _FakeFlat(self._samples[item])

    def tolist(self) -> list[float]:
        return list(self._samples)


class _FakeTts:
    """fake CosyVoice3Model.tts：按块产出音频，并复现上游缺陷——每产出一块把 token_hop_len 翻倍、不在请求开头复位。"""

    def __init__(self, chunks: list[list[float]], *, fail_on_call: int | None = None) -> None:
        self._chunks = chunks
        self._fail_on_call = fail_on_call
        self.token_hop_len = 25
        self.token_max_hop_len = 100
        self.calls: list[dict[str, object]] = []

    def tts(self, *, stream=False, speed=1.0, **model_input):
        self.calls.append({"text_len": int(model_input["text_len"]), "stream": stream, "hop_at_start": self.token_hop_len})
        if self._fail_on_call == len(self.calls):
            raise RuntimeError("boom-secret-path-should-not-leak")
        for chunk in self._chunks:
            if stream:
                # 上游公式：min(上限, 块长×2)——缺省 25/100 每块翻倍且不在请求开头复位
                self.token_hop_len = min(self.token_max_hop_len, self.token_hop_len * 2)
            yield {"tts_speech": _FakeFlat(chunk)}


class _FakeFrontend:
    def __init__(self) -> None:
        self.zero_shot_calls: list[str] = []

    def text_normalize(self, text, split=False, **_kw):
        return [text] if split else text

    def frontend_zero_shot(self, text, prompt_text, prompt_wav, sample_rate, spk_id, **_kw):
        self.zero_shot_calls.append(text)
        return {"text": [text], "text_len": 1, "prompt_text": prompt_text, "prompt_speech_feat": "cached"}

    def _extract_text_token(self, text):
        return [text], len(text)


class _FakeModel:
    def __init__(self, chunks: list[list[float]], *, sample_rate: int = 24000,
                 fail_on_call: int | None = None) -> None:
        self.sample_rate = sample_rate
        self.frontend = _FakeFrontend()
        self.model = _FakeTts(chunks, fail_on_call=fail_on_call)


def _client(model: _FakeModel | None, *, api_key: str | None = None, phase: str = "ready") -> TestClient:
    bridge = _load_bridge()
    app = bridge.create_app(
        Path("/nonexistent-repo"), Path("/nonexistent-model"),
        model_name=MODEL_NAME, prompt_text="prompt", prompt_wav=Path("/nonexistent.wav"), api_key=api_key,
    )
    app.state.engine.phase = phase
    app.state.engine.model = model
    return TestClient(app)


def _body(text: str = "请听题") -> dict[str, str]:
    return {"input": text, "model": MODEL_NAME}


def test_pcm16_wire_format_is_little_endian_with_clipping() -> None:
    bridge = _load_bridge()
    assert bridge._samples_to_pcm16_bytes([0.0]) == b"\x00\x00"
    assert bridge._samples_to_pcm16_bytes([1.0]) == (32767).to_bytes(2, "little", signed=True)
    assert bridge._samples_to_pcm16_bytes([-1.0]) == (-32767).to_bytes(2, "little", signed=True)
    # 越界钳制到 ±1（不回绕）
    assert bridge._samples_to_pcm16_bytes([2.0, -5.0]) == bridge._samples_to_pcm16_bytes([1.0, -1.0])
    assert len(bridge._samples_to_pcm16_bytes([0.1] * 240)) == 480


def test_stream_endpoint_yields_pcm_chunks_with_format_headers() -> None:
    model = _FakeModel([[0.5, -0.5, 0.25], [0.0, 1.0, -1.0, 0.1]])
    client = _client(model)
    response = client.post("/v1/audio/speech/stream", json=_body())
    assert response.status_code == 200
    assert response.headers["X-Audio-Format"] == "pcm_s16le"
    assert response.headers["X-Sample-Rate"] == "24000"
    assert response.headers["X-Channels"] == "1"
    assert response.headers["Cache-Control"] == "no-store"
    payload = response.content
    assert len(payload) == (3 + 4) * 2  # 每样本 2 字节，无 WAV 头
    assert payload[:4] == b"\xff\x3f\x01\xc0"  # 0.5 -> 16383, -0.5 -> -16383 (int() truncates toward zero; little-endian)
    assert payload[-2:] == (3276).to_bytes(2, "little", signed=True)  # 0.1 → 3276
    assert model.model.calls[0]["stream"] is True and model.model.calls[0]["hop_at_start"] == 25


def test_stream_endpoint_drops_empty_and_odd_chunks() -> None:
    model = _FakeModel([[0.5, 0.5], [], [0.25, 0.25]])
    response = _client(model).post("/v1/audio/speech/stream", json=_body())
    assert response.status_code == 200
    assert response.content == (16383).to_bytes(2, "little", signed=True) * 2 + (8191).to_bytes(2, "little", signed=True) * 2


def test_stream_endpoint_first_chunk_failure_is_sanitized_500() -> None:
    model = _FakeModel([[0.5]], fail_on_call=1)
    response = _client(model).post("/v1/audio/speech/stream", json=_body())
    assert response.status_code == 500
    assert response.json() == {"detail": "tts synthesis failed"}
    assert "boom" not in response.text and "secret" not in response.text


def test_stream_endpoint_failure_after_first_chunk_ends_stream_early() -> None:
    """流已开始（头已发）→ 只能截断：客户端以收到的字节数为准，不冒充完整音频。"""

    class _BoomAfterFirst(_FakeModel):
        def inference_zero_shot(self, *args, **kwargs):
            yield {"tts_speech": _FakeFlat([0.5, 0.5])}
            raise RuntimeError("late boom")

    response = _client(_BoomAfterFirst([[0.5, 0.5]])).post("/v1/audio/speech/stream", json=_body())
    assert response.status_code == 200
    assert response.content == (16383).to_bytes(2, "little", signed=True) * 2


def test_stream_endpoint_first_chunk_empty_is_rejected() -> None:
    response = _client(_FakeModel([[]])).post("/v1/audio/speech/stream", json=_body())
    assert response.status_code == 500
    assert response.json() == {"detail": "tts synthesis failed"}


@pytest.mark.parametrize("phase, detail", [
    ("loading", "cosyvoice model is loading"),
    ("failed", "cosyvoice model unavailable"),
])
def test_stream_endpoint_not_ready_is_503(phase: str, detail: str) -> None:
    response = _client(None, phase=phase).post("/v1/audio/speech/stream", json=_body())
    assert response.status_code == 503
    assert response.json() == {"detail": detail}


def test_stream_endpoint_unknown_model_and_auth_match_wav_endpoint() -> None:
    model = _FakeModel([[0.5]])
    assert _client(model).post("/v1/audio/speech/stream", json={"input": "x", "model": "other"}).status_code == 404
    guarded = _client(model, api_key="k").post("/v1/audio/speech/stream", json=_body())
    assert guarded.status_code == 401
    ok = _client(model, api_key="k").post(
        "/v1/audio/speech/stream", json=_body(), headers={"Authorization": "Bearer k"},
    )
    assert ok.status_code == 200


def test_whole_wav_endpoint_contract_unchanged() -> None:
    """整段端点仍只接受 response_format=wav（流式是独立路径，不改既有契约）。"""
    response = _client(_FakeModel([[0.5]])).post(
        "/v1/audio/speech", json={"input": "x", "model": MODEL_NAME, "response_format": "mp3"},
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "only response_format=wav is supported"}


def test_warmup_is_fail_soft_and_never_flips_phase() -> None:
    bridge = _load_bridge()
    engine = bridge._Engine(Path("/nonexistent-repo"), Path("/nonexistent-model"))
    engine.phase = "ready"
    engine.model = _FakeModel([[0.5]], fail_on_call=1)
    engine.configure_warmup("prompt", "/nonexistent.wav")
    engine._warm_up()
    assert engine.phase == "ready"
    assert engine.warmup is not None and engine.warmup["ok"] is False
    engine.model = _FakeModel([[0.5, 0.5], [0.25]])
    engine._warm_up()
    assert engine.warmup == {"ok": True, "chunks": 2, "bytes": 6, "ms": engine.warmup["ms"]}
    assert engine.model.model.calls[-1]["text_len"] == len("预热。")
    assert engine.sample_rate == 24000


def test_source_anchors_kept_for_existing_contract_tests() -> None:
    """既有契约测试以文本锚点钉住桥接源码——新增代码不得移除这些锚点。"""
    text = BRIDGE.read_text(encoding="utf-8")
    for anchor in ("/health/live", "SAMPLE_CHUNK_SIZE", "_tensor_to_samples(", "inference_zero_shot", "stream=True"):
        assert anchor in text

def test_stream_hop_is_reset_to_design_value_on_every_request() -> None:
    """上游缺陷复现：fake tts 每产出一块把 token_hop_len 翻倍且不复位——桥接必须在
    每个请求（每个文本段）开头复位为设计值，否则预热之后首块永远要攒 ~4.6 s 音频。"""
    model = _FakeModel([[0.5], [0.25]])
    client = _client(model)
    app_engine = client.app.state.engine
    app_engine._token_hop_len_design = 25
    for _ in range(3):
        assert client.post("/v1/audio/speech/stream", json=_body()).status_code == 200
    hoppers = [call["hop_at_start"] for call in model.model.calls]
    assert hoppers == [25, 25, 25]
    # 不复位时的对照：直接调上游两次，第二次开头已是 100
    assert model.model.token_hop_len == 100


def test_stream_hop_reset_is_skipped_when_design_value_unknown() -> None:
    model = _FakeModel([[0.5], [0.25]])
    client = _client(model)
    for _ in range(2):
        client.post("/v1/audio/speech/stream", json=_body())
    assert [c["hop_at_start"] for c in model.model.calls] == [25, 100]  # 设计值未知 → 不干预


def test_stream_hop_config_pins_constant_chunk_length(capsys) -> None:
    """缺省恒定 2 s 块（50/50）：加载后把首块与上限都写进引擎句柄——上游的
    min(上限, 块长×2) 从此不增长。真机实测（docs/evidence/voice-upgrade-2026-12/）：
    翻倍方案 4 s 的块要 2.0–2.6 s 才产出、长文本需 0.31–0.60 s 起播提前量才不断续；
    恒定 2 s 块每块 1.1–1.6 s 产出、全程领先播放期限。只动本进程句柄。"""
    model = _FakeModel([[0.5], [0.25]])
    client = _client(model)
    bridge = sys.modules["cosyvoice_openai_bridge_stream"]
    assert (bridge.STREAM_HOP_TOKENS, bridge.STREAM_MAX_HOP_TOKENS) == (50, 50)
    client.app.state.engine._apply_stream_hop(model.model)
    assert (model.model.token_hop_len, model.model.token_max_hop_len) == (50, 50)
    assert client.app.state.engine._token_hop_len_design == 50
    assert "stream hop tokens (first/max): 50/50" in capsys.readouterr().out  # 生效值可从启动日志核对
    for _ in range(3):
        assert client.post("/v1/audio/speech/stream", json=_body()).status_code == 200
    assert [call["hop_at_start"] for call in model.model.calls] == [50, 50, 50]
    assert model.model.token_hop_len == 50  # 每块之后仍是 50：min(50, 100)
    assert client.get("/health").json() == {"status": "ok", "model": MODEL_NAME}  # /health 形状回归锁不动


def test_stream_hop_config_is_validated_and_overridable(monkeypatch) -> None:
    for bad in ("abc", "0", "-5", "2.5"):
        monkeypatch.setenv("COSYVOICE_BRIDGE_STREAM_HOP_TOKENS", bad)
        with pytest.raises(ValueError, match="正整数"):
            _load_bridge()
    monkeypatch.setenv("COSYVOICE_BRIDGE_STREAM_HOP_TOKENS", "25")
    monkeypatch.setenv("COSYVOICE_BRIDGE_STREAM_MAX_HOP_TOKENS", "100")
    bridge = _load_bridge()
    assert (bridge.STREAM_HOP_TOKENS, bridge.STREAM_MAX_HOP_TOKENS) == (25, 100)  # 显式配置可回到上游缺省形态
    monkeypatch.setenv("COSYVOICE_BRIDGE_STREAM_MAX_HOP_TOKENS", "20")
    with pytest.raises(ValueError, match="不得小于"):
        _load_bridge()


def test_stream_hop_apply_is_skipped_without_upstream_attributes() -> None:
    class _Bare:
        pass

    client = _client(_FakeModel([[0.5]]))
    client.app.state.engine._apply_stream_hop(_Bare())
    assert client.app.state.engine._token_hop_len_design is None  # 上游属性不存在 → 不干预


def test_prompt_features_are_extracted_once_and_reused() -> None:
    """提示音特征提取（实测 0.4–0.6 s/请求）与文本无关：同一提示音只提取一次。"""
    model = _FakeModel([[0.5], [0.25]])
    client = _client(model)
    for text in ("请听题", "第二题", "第三题"):
        client.post("/v1/audio/speech/stream", json=_body(text))
    assert model.frontend.zero_shot_calls == [""]  # 仅一次，且是空文本的提示音侧提取
    assert [c["text_len"] for c in model.model.calls] == [3, 3, 3]


def test_prompt_cache_is_keyed_by_prompt_and_falls_back_without_private_api() -> None:
    model = _FakeModel([[0.5]])
    bridge = _load_bridge()
    engine = bridge._Engine(Path("/nonexistent-repo"), Path("/nonexistent-model"))
    engine.model = model
    first = b"".join(engine.synthesize_stream("甲", "prompt-a", "/a.wav"))
    second = b"".join(engine.synthesize_stream("乙", "prompt-b", "/b.wav"))
    assert first == second == (16383).to_bytes(2, "little", signed=True)
    assert model.frontend.zero_shot_calls == ["", ""]  # 两组提示音各提取一次
    del type(model.frontend)._extract_text_token  # 上游私有方法不存在 → 逐段全量提取
    list(engine.synthesize_stream("丙", "prompt-b", "/b.wav"))
    assert model.frontend.zero_shot_calls[-1] == "丙"
