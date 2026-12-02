#!/usr/bin/env python
"""M14-01 CosyVoice 本地 OpenAI 兼容 bridge：/v1/audio/speech（WAV）。

设计（定版）：
- 主 API 不嵌 CosyVoice SDK——本进程跑在 CosyVoice 官方仓库隔离 venv 内
  （tools/voice/bootstrap_cosyvoice_wsl.sh），以 OpenAI 兼容形状对外服务；
- 只绑 127.0.0.1（--host 可显式传 127.0.0.1，不提供对外绑定默认值）；
- 鉴权可选：--api-key / COSYVOICE_BRIDGE_API_KEY 设置后要求 Bearer；
- 输出恒为有效 WAV（RIFF/PCM16/mono，采样率取自模型）；错误恒为 JSON 固定
  脱敏文案——不泄漏模型/仓库/文件路径、key 或内部异常文本；模型未下载、
  依赖缺失、加载中或加载失败一律 503（fail-closed，不虚报可用）；
- 模型在后台线程加载：/health 在 loading/failed 时返回 503，ready 后 200；
- 健康面分两层（M14-24）：/health 为 readiness（模型能力，503/200 既有契约
  逐字节不变）；/health/live 为轻量 liveness（恒 200、不取推理锁、不碰模型，
  readiness 仅信息透出）——进程活/模型忙两态不再混同。合成路径样本转换按
  SAMPLE_CHUNK_SIZE 分块并在块间 yield，避免长 tolist 单次非抢占独占 GIL。
- 流式合成（独立复核 2026-12 升级）：`POST /v1/audio/speech/stream` 走上游
  token 级流式（stream=True）——LLM 每攒够一个 hop 的语音 token 即经 flow/HiFT
  产出一段音频（缺省恒定 2 s 块，首块 2.36 s，到达即可起播），逐块返回 PCM16/
  mono 字节（格式/采样率/声道数在响应头给出）。原 `/v1/audio/speech`（整段
  WAV）契约不变。实测整段路径延迟随音频时长线性增长（RTF≈0.5：一句 30 字
  题干 3.4 s、三句 9.3 s），流式把「开始播放」的等待收到首块（≈1.9 s）。
- 加载后预热（COSYVOICE_BRIDGE_WARMUP=1 缺省开启）：首次推理要编译内核/建
  缓存（生产实录首轮 27 s），在加载线程里先跑一遍流式合成，ready 之后第一个
  用户请求不再承担冷启动；预热失败不改变 phase（fail-soft，只打印）。

零 SDK 依赖可测性：本模块顶层只依赖 fastapi（服务端）与标准库；CosyVoice/
torch 全部惰性导入（加载线程内），`_samples_to_wav_bytes` 为纯标准库实现，
可在仓库测试环境直接导入断言。

用法（由 bootstrap_cosyvoice_wsl.sh 调用；手动示例见 tools/voice/README.md）：
  python cosyvoice_openai_bridge.py \
    --repo-dir <artifacts>/cosyvoice/CosyVoice \
    --model-dir <artifacts>/cosyvoice/Fun-CosyVoice3-0.5B \
    --host 127.0.0.1 --port 8011
"""
from __future__ import annotations

import argparse
import io
import os
import sys
import threading
import time
import traceback
import wave
from collections.abc import Iterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

DEFAULT_MODEL_NAME = "Fun-CosyVoice3-0.5B-2512"
#: 流式端点的音频线格式（响应体 = 裸 PCM 块序列；参数在响应头）
STREAM_MEDIA_TYPE = "application/octet-stream"
#: 加载后预热开关（缺省开；置 0 关闭——例如显存紧张或测试环境无模型）
WARMUP_ENABLED = os.environ.get("COSYVOICE_BRIDGE_WARMUP", "1") != "0"


def _env_positive_int(name: str, default: int) -> int:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return default
    try:
        value = int(raw)
    except ValueError as cause:
        raise ValueError(f"{name} 必须是正整数，收到 {raw!r}") from cause
    if value <= 0:
        raise ValueError(f"{name} 必须是正整数，收到 {raw!r}")
    return value


#: 流式块长（语音 token；25 token = 1 s @25Hz）：首块 / 上限，缺省恒定 2 s（50/50）。
#: 上游缺省首块 25、每块翻倍到 100（含提示音补齐：1.36 s → 2 s → 4 s → 4 s）——
#: 4 s 的块要 2.0–2.6 s 才产出，边到边播必欠载（实测长文本需 0.31–0.60 s 起播
#: 提前量）。恒定 2 s 块（真机 6 轮实测，docs/evidence/voice-upgrade-2026-12/）：
#: 每块 1.1–1.6 s 产出、全程领先播放期限（不断续所需提前量 0）；首块 2.36 s 到达
#: 即可起播（≈1.9 s）；总生成时间与翻倍方案持平（12 s 音频 8.1 s vs 7.7–9.3 s，
#: 38 s 音频 RTF 0.70）；块边界样本跳变 ≤ 块内斜率 99.9 分位的 0.22 倍（无爆音）。
#: 只在加载后写进本进程引擎句柄（见 _apply_stream_hop），不改第三方文件。
STREAM_HOP_TOKENS = _env_positive_int("COSYVOICE_BRIDGE_STREAM_HOP_TOKENS", 50)
STREAM_MAX_HOP_TOKENS = _env_positive_int("COSYVOICE_BRIDGE_STREAM_MAX_HOP_TOKENS", 50)
if STREAM_MAX_HOP_TOKENS < STREAM_HOP_TOKENS:
    raise ValueError("COSYVOICE_BRIDGE_STREAM_MAX_HOP_TOKENS 不得小于 COSYVOICE_BRIDGE_STREAM_HOP_TOKENS")

# ---- wetext 离线缓存与零网络复用（M14-03 Round 2）----
# CosyVoice 固定 commit 的 frontend 以 wetext.Normalizer()（无路径参数）构造
# 文本正则化前端 → wetext 内部 snapshot_download("pengzhendong/wetext")
# （revision=master，可变）默认落用户家目录缓存，且 modelscope 1.20 的
# snapshot_download 即使缓存命中也会先经 API 做 revision/文件清单元数据请求
# （无 offline 环境变量，local_files_only 仅函数参数，API 失败无缓存回退）。
# ——宿主"已预置"仍依赖网络，复用路径也发 ModelScope 请求（M14-03 Round 1
# 被驳回的根因）。Round 2 修法（全部在受支持边界内、窄作用域、契约锁定）：
#   1. MODELSCOPE_CACHE 确定性指向 gitignored artifacts（setdefault，显式 env 优先）；
#   2. 引擎加载前预热：payload 缺失才 snapshot_download（唯一容忍网络的步骤，
#      冷机一次性；COSYVOICE_SKIP_WETEXT_WARMUP=1 显式跳过）；
#   3. payload 齐备后窄绑定：仅当 model_id == pengzhendong/wetext 时给
#      snapshot_download 传 local_files_only=True（其余 model id 原样透传，
#      不影响主模型/其它下载路径）。绑定发生在 cosyvoice/wetext 导入之前
#      （本函数在 main() 引擎线程启动前执行），wetext 顶层
#      `from modelscope import snapshot_download` 取到的即包装函数；其
#      local_files_only 分支零网络直返缓存根目录。
#   4. 不修改任何第三方包文件、不读写用户家目录 ModelScope 缓存。
# wetext==0.0.4 Normalizer(lang="auto", operator="tn", remove_erhua=False)
# 恰好打开以下四个 FST（en/zh 各 tagger+verbalizer）——payload 判定以此为准。
WETEXT_MODEL_ID = "pengzhendong/wetext"
WETEXT_PAYLOAD_FILES = (
    "en/tn/tagger.fst",
    "en/tn/verbalizer.fst",
    "zh/tn/tagger.fst",
    "zh/tn/verbalizer.fst",
)


def wetext_payload_missing(cache_root: Path) -> list[str]:
    """返回 artifacts 缓存中缺失的 wetext payload 文件（相对路径；空 = 齐备）。"""
    repo_dir = cache_root.joinpath("hub", *WETEXT_MODEL_ID.split("/"))
    return [rel for rel in WETEXT_PAYLOAD_FILES if not repo_dir.joinpath(rel).is_file()]


def _bind_wetext_snapshot_local_only() -> None:
    """窄绑定：pengzhendong/wetext 的 snapshot_download 强制 local_files_only=True。

    作用域刻意收窄（契约测试锁定）：
    - 只拦截 WETEXT_MODEL_ID 一个 model id，其余调用原样透传原始函数；
    - 只改调用参数，不替换 modelscope 模块逻辑、不落盘任何第三方文件；
    - 必须在 cosyvoice/wetext 导入前执行（wetext 顶层 from-import 绑定的是
      modelscope 包命名空间里的当前属性值）。
    """
    import modelscope

    _original_snapshot_download = modelscope.snapshot_download

    def _wetext_local_only_snapshot_download(model_id, *args, **kwargs):
        if model_id != WETEXT_MODEL_ID:
            return _original_snapshot_download(model_id, *args, **kwargs)
        kwargs["local_files_only"] = True
        return _original_snapshot_download(model_id, *args, **kwargs)

    modelscope.snapshot_download = _wetext_local_only_snapshot_download
    print("[cosyvoice-bridge] wetext snapshot_download bound LOCAL-ONLY "
          f"(model_id == {WETEXT_MODEL_ID} -> local_files_only=True; others pass through)")


def _wire_wetext_offline_cache(model_dir: Path) -> None:
    """确定性 wetext 离线缓存 + 零网络复用（M14-03 Round 2）。

    - MODELSCOPE_CACHE 未设时指向 <model-dir>/../modelscope-cache（gitignored
      artifacts 内，随检出可移植）；显式设置的环境变量优先（不覆盖）。
    - payload 齐备：直接窄绑定 local-only（复用路径零 ModelScope 网络——
      零文件下载、零元数据/API 请求）。
    - payload 缺失且未设 COSYVOICE_SKIP_WETEXT_WARMUP=1：先预热（唯一网络
      步骤，冷机一次性）再绑定；预热失败不阻断 bridge，但显式告警（此时
      不绑定——frontend 按上游行为自行尝试在线，失败会退化为无 normalizer，
      加载后内省会再告警一次）。
    - 预热/绑定均发生在引擎线程启动、/health ready 之前。
    """
    default_cache = model_dir.parent / "modelscope-cache"
    os.environ.setdefault("MODELSCOPE_CACHE", str(default_cache))
    cache_root = Path(os.environ["MODELSCOPE_CACHE"])
    skip = os.environ.get("COSYVOICE_SKIP_WETEXT_WARMUP", "") == "1"
    missing = wetext_payload_missing(cache_root)
    if not missing:
        print(f"[cosyvoice-bridge] wetext offline cache READY: {cache_root} "
              "(payload complete — binding local-only, zero ModelScope traffic)")
        _bind_wetext_snapshot_local_only()
        return
    if skip:
        print(f"[cosyvoice-bridge] wetext warmup SKIPPED (COSYVOICE_SKIP_WETEXT_WARMUP=1); "
              f"cache={cache_root} payload_missing={len(missing)} — NOT binding local-only "
              "(frontend will follow upstream online behavior)")
        return
    print(f"[cosyvoice-bridge] wetext payload incomplete ({len(missing)}/{len(WETEXT_PAYLOAD_FILES)} "
          f"files) — provisioning into {cache_root} BEFORE engine load (one-time network) ...")
    try:
        from modelscope import snapshot_download

        snapshot_download(WETEXT_MODEL_ID)
    except Exception:  # noqa: BLE001 —— 预热失败不阻断 bridge（见 docstring）
        print("[cosyvoice-bridge] WARN: wetext resource provisioning FAILED "
              "(network?) — not binding local-only; frontend will follow upstream "
              "online behavior and may degrade to no-normalizer (post-load "
              "introspection will WARN); fix network and rerun bootstrap",
              file=sys.stderr, flush=True)
        traceback.print_exc()
        return
    still = wetext_payload_missing(cache_root)
    if still:
        print(f"[cosyvoice-bridge] WARN: wetext payload still incomplete after "
              f"provisioning: {still} — NOT binding local-only (see introspection)",
              file=sys.stderr, flush=True)
        return
    print(f"[cosyvoice-bridge] wetext offline cache PROVISIONED: {cache_root}")
    _bind_wetext_snapshot_local_only()
#: 官方示例的 zero-shot 提示语（asset/zero_shot_prompt.wav 的内容，见仓库 example.py）
DEFAULT_PROMPT_TEXT = "You are a helpful assistant.<|endofprompt|>希望你以后能够做的比我还好呦。"
DEFAULT_PROMPT_WAV = "asset/zero_shot_prompt.wav"
MAX_INPUT_CHARS = 2000  # 与主 API /synthesize 的 text 上限一致

#: 合成样本分块转换的块大小（M14-24）：tolist 是单次非抢占 C 调用，整段长
#: 音频一次性转换会长时间独占 GIL，令 /health 等健康线程饿死（生产实证
#: ~1s 级延迟）。50_000 样本 ≈ 2s @24kHz，单块转换毫秒级——非抢占窗口
#: 有界、正常路径开销可忽略。
SAMPLE_CHUNK_SIZE = 50_000


def _tensor_to_samples(flat, *, chunk_samples: int, yield_fn=time.sleep) -> list[float]:
    """把已展平的张量按块转为 float 列表：块与块之间显式 yield（默认
    time.sleep(0)，释放 GIL 一拍），使健康端点线程在长合成中仍能被调度。

    duck-typed（torch 张量与测试 fake 同形）：``flat`` 仅需 ``shape[0]`` 与
    切片 ``.tolist()``。``chunk_samples ≤ 0`` 一律 ValueError（fail-closed，
    绝不静默退回整段转换）。
    """
    if chunk_samples <= 0:
        raise ValueError("chunk_samples must be positive")
    total = int(flat.shape[0])
    samples: list[float] = []
    for start in range(0, total, chunk_samples):
        stop = min(start + chunk_samples, total)
        samples.extend(flat[start:stop].tolist())
        if stop < total:
            yield_fn(0)
    return samples


class SpeechRequest(BaseModel):
    """OpenAI /v1/audio/speech 兼容入参（voice/speed 等额外字段忽略）。"""

    model: str = DEFAULT_MODEL_NAME
    input: str = Field(min_length=1, max_length=MAX_INPUT_CHARS)
    response_format: str = "wav"
    # OpenAI 兼容字段：接收但不参与推理（音色由 zero-shot prompt 决定）
    voice: str | None = None
    speed: float | None = None


def _samples_to_wav_bytes(samples: list[float], sample_rate: int) -> bytes:
    """float 样本（[-1,1] 名义域）→ PCM16/mono WAV 字节（纯标准库，可单测）。

    超界样本钳制到 [-1,1]（合成输出偶发小幅越界），避免 int16 回绕爆音。
    """
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(sample_rate)
        frames = bytearray()
        for value in samples:
            clipped = -1.0 if value < -1.0 else (min(value, 1.0))
            frames += int(clipped * 32767.0).to_bytes(2, "little", signed=True)
        writer.writeframes(bytes(frames))
    return buffer.getvalue()


def _samples_to_pcm16_bytes(samples: list[float]) -> bytes:
    """float 样本（[-1,1] 名义域）→ PCM16 little-endian 裸字节（纯标准库，可单测）。

    与 `_samples_to_wav_bytes` 同一套钳制（越界钳到 [-1,1]，避免 int16 回绕爆音）；
    样本数恒与字节数成 2 倍关系——流式端点的每个块都是「完整样本」的整数倍。
    """
    frames = bytearray()
    for value in samples:
        clipped = -1.0 if value < -1.0 else (min(value, 1.0))
        frames += int(clipped * 32767.0).to_bytes(2, "little", signed=True)
    return bytes(frames)


class _Engine:
    """CosyVoice 引擎句柄：后台线程加载，phase 三态（loading/ready/failed）。"""

    def __init__(self, repo_dir: Path, model_dir: Path) -> None:
        self._repo_dir = repo_dir
        self._model_dir = model_dir
        self.phase = "loading"
        self.model: Any = None
        self.lock = threading.Lock()  # 单模型串行推理（GPU 显存与 kv cache 不并发）
        self._warmup_args: tuple[str, str] | None = None
        self.warmup: dict[str, Any] | None = None
        # 流式优化状态（独立复核 2026-12）：提示音特征缓存 + 上游块长设计值
        self._prompt_inputs: dict[str, Any] | None = None
        self._prompt_prompt_text = ""
        self._prompt_cache_key: tuple[str, str] | None = None
        self._token_hop_len_design: int | None = None

    def configure_warmup(self, prompt_text: str, prompt_wav: str) -> None:
        """登记预热参数（create_app 在 start_loading 之前调用；与合成共用同一提示音）。"""
        self._warmup_args = (prompt_text, prompt_wav)

    def start_loading(self) -> None:
        threading.Thread(target=self._load, name="cosyvoice-load", daemon=True).start()

    def _warm_up(self) -> None:
        """ready 前跑一遍流式合成：首轮内核编译/缓存建立不落在第一个用户请求上。

        fail-soft：任何异常只记录到 self.warmup 并打印，绝不翻转 phase——预热是
        性能优化，不是可用性条件。
        """
        started = time.perf_counter()
        try:
            chunks = list(self.synthesize_stream("预热。", *self._warmup_args))  # type: ignore[misc]
            self.warmup = {
                "ok": True, "chunks": len(chunks), "bytes": sum(len(c) for c in chunks),
                "ms": round((time.perf_counter() - started) * 1000),
            }
            print(f"[cosyvoice-bridge] warmup done: {self.warmup}", flush=True)
        except Exception:  # noqa: BLE001 —— 预热失败不影响可用性
            self.warmup = {"ok": False, "ms": round((time.perf_counter() - started) * 1000)}
            print("[cosyvoice-bridge] WARN: warmup FAILED (ignored; first request pays cold start)",
                  file=sys.stderr, flush=True)

    def _load(self) -> None:
        try:
            # 官方用法：cosyvoice 包与 third_party/Matcha-TTS 均需在 sys.path
            sys.path.insert(0, str(self._repo_dir))
            sys.path.insert(0, str(self._repo_dir / "third_party" / "Matcha-TTS"))
            from cosyvoice.cli.cosyvoice import (
                AutoModel,  # 惰性导入（bridge 顶层零 SDK 依赖）
            )

            self.model = AutoModel(model_dir=str(self._model_dir))
            self._apply_stream_hop(getattr(self.model, "model", None))
            self.phase = "ready"
            print("[cosyvoice-bridge] model ready", flush=True)
            # M14-03：文本正则化前端状态内省（fail-soft 只为可观测）——上游
            # wetext/ttsfrd 构造失败会被 frontend 的裸 except 吞掉、静默退化为
            # 无 normalizer（TTS 仍可用但质量降级）；这里把降级显式打出来。
            try:
                frontend_kind = str(
                    getattr(getattr(self.model, "frontend", None), "text_frontend", "")
                    or "",
                )
                if frontend_kind:
                    print(f"[cosyvoice-bridge] text frontend active: {frontend_kind}", flush=True)
                else:
                    print("[cosyvoice-bridge] WARN: text frontend EMPTY — text "
                          "normalization DISABLED (wetext/ttsfrd unavailable; TTS "
                          "quality degraded; check wetext cache/network)",
                          file=sys.stderr, flush=True)
            except Exception:  # noqa: BLE001 —— 内省失败不影响服务
                print("[cosyvoice-bridge] text frontend status: unknown (introspection failed)",
                      flush=True)
            if WARMUP_ENABLED and self._warmup_args:
                self._warm_up()
        except Exception:  # noqa: BLE001 —— phase 即结论；完整栈只进本进程日志
            self.phase = "failed"
            print("[cosyvoice-bridge] model load FAILED（依赖缺失或模型不完整；完整栈如下）",
                  file=sys.stderr, flush=True)
            # M14-02 修复：被捕获的异常不会自动打印栈——此前提示「细节见上方栈」
            # 但从未输出，加载失败无法定位（生产实证）；必须显式打印完整栈
            traceback.print_exc()

    def synthesize(self, text: str, prompt_text: str, prompt_wav: str) -> bytes:
        """zero-shot 合成 → WAV 字节。调用方须保证 phase == ready。

        M14-24：推理锁只覆盖模型前向（GPU 显存与 kv cache 不并发的语义边界）；
        torch.cat/展平/样本转换移出锁外，并经 _tensor_to_samples 分块转换 +
        块间 yield——长音频不再以单次非抢占 C 调用独占 GIL，/health 与
        /health/live 线程在合成中仍可被调度。
        """
        import torch  # 惰性：cosyvoice venv 内可用

        with self.lock:
            outputs = self.model.inference_zero_shot(text, prompt_text, prompt_wav, stream=False)
        tensor = torch.cat([output["tts_speech"] for output in outputs], dim=-1)
        flat = tensor.detach().to(torch.float32).cpu().reshape(-1)
        samples = _tensor_to_samples(flat, chunk_samples=SAMPLE_CHUNK_SIZE)
        return _samples_to_wav_bytes(samples, self.model.sample_rate)

    def _apply_stream_hop(self, tts_model: Any) -> None:
        """按配置改写本进程引擎的流式块长（首块 / 上限），并记下首块作为每请求的复位值。

        加载后、首次推理前调用（此刻上游属性仍是构造值）。缺省 50/50 = 恒定 2 s 块：
        上游每产出一块做 ``min(上限, 块长 × 2)``，上限与块长相等即不再增长。上游属性
        不存在时静默跳过，复位值保持 None（_reset_stream_hop 随之 no-op）。
        """
        if getattr(tts_model, "token_hop_len", None) is None:
            return
        tts_model.token_hop_len = STREAM_HOP_TOKENS
        self._token_hop_len_design = STREAM_HOP_TOKENS
        if getattr(tts_model, "token_max_hop_len", None) is not None:
            tts_model.token_max_hop_len = STREAM_MAX_HOP_TOKENS
        # /health 响应体形状被回归锁钉住（不加键）：实际生效的块长打在启动日志里供核对
        print(f"[cosyvoice-bridge] stream hop tokens (first/max): {STREAM_HOP_TOKENS}/{STREAM_MAX_HOP_TOKENS}", flush=True)

    def _reset_stream_hop(self) -> None:
        """复位上游流式块长（独立复核 2026-12 实测定位）。

        所钉 commit 的 CosyVoice2Model.tts() 把 token_hop_len 存成实例属性、每产出
        一块翻倍（25→50→100），却不在新请求开头复位——预热之后的每个请求首块都要
        攒 ~116 token（≈4.6 s 音频）才产出，token 级流式名存实亡（实测首块 3.4 s）。
        这里只复位本进程引擎句柄上的属性（设计值在加载后、首次推理前采集），不改任何
        第三方文件；上游属性不存在时静默跳过。实测首块 3.37 s → 1.88 s。
        """
        tts_model = getattr(self.model, "model", None)
        design = self._token_hop_len_design
        if design is not None and getattr(tts_model, "token_hop_len", None) is not None:
            tts_model.token_hop_len = design  # type: ignore[union-attr]

    def _tts_model_inputs(self, text: str, prompt_text: str, prompt_wav: str) -> Iterator[dict[str, Any]]:
        """按文本段产出 model.tts() 入参；提示音特征只提取一次。

        提示音（prompt）特征提取每个请求约 0.4–0.6 s 且与文本无关——同一组
        (prompt_text, prompt_wav) 只提取一次并缓存：走上游公开路径
        frontend_zero_shot('', …) 取全部提示音侧入参，再只编码本段文本 token 合并
        （实测在复位块长的基础上首块 1.88 s → 1.45 s）。上游若没有
        _extract_text_token（私有方法），逐段退回全量提取（等价于 inference_zero_shot）。
        """
        model = self.model
        key = (prompt_text, prompt_wav)
        if self._prompt_cache_key != key:
            prompt_norm = model.frontend.text_normalize(prompt_text, split=False)
            self._prompt_inputs = model.frontend.frontend_zero_shot(
                "", prompt_norm, prompt_wav, model.sample_rate, "",
            )
            self._prompt_prompt_text = prompt_norm
            self._prompt_cache_key = key
        extract = getattr(model.frontend, "_extract_text_token", None)
        for segment in model.frontend.text_normalize(text, split=True):
            if extract is None:
                yield model.frontend.frontend_zero_shot(
                    segment, self._prompt_prompt_text, prompt_wav, model.sample_rate, "",
                )
                continue
            text_token, text_token_len = extract(segment)
            yield {**self._prompt_inputs, "text": text_token, "text_len": text_token_len}

    def synthesize_stream(self, text: str, prompt_text: str, prompt_wav: str) -> Iterator[bytes]:
        """zero-shot 流式合成 → 逐块产出 PCM16/mono 字节（采样率同 model.sample_rate）。

        上游 token 级流式（stream=True）：LLM 每攒够一个 hop 的语音 token 即经
        flow/HiFT 产出一段音频（缺省恒定 2 s 块，首块含提示音补齐 2.36 s；块长见
        STREAM_HOP_TOKENS）。调用方须
        保证 phase == ready。整段 `synthesize` 路径不受影响（stream=False 不用块长）。

        锁语义与 `synthesize` 一致：推理锁覆盖整个流式迭代（单模型串行推理）；
        本生成器由 StreamingResponse 在线程池里拉取，不占事件循环；每块按
        SAMPLE_CHUNK_SIZE 分块转换并在块间 yield（/health、/health/live 不被饿死）。
        空块（上游偶发零长张量）跳过，保证每个产出块都是完整样本的整数倍。
        张量链只用方法（detach/float/cpu/reshape）——不导入 torch，零 SDK 可测。
        """
        with self.lock:
            for model_input in self._tts_model_inputs(text, prompt_text, prompt_wav):
                self._reset_stream_hop()
                for output in self.model.model.tts(**model_input, stream=True, speed=1.0):
                    flat = output["tts_speech"].detach().float().cpu().reshape(-1)
                    if int(flat.shape[0]) == 0:
                        continue
                    samples = _tensor_to_samples(flat, chunk_samples=SAMPLE_CHUNK_SIZE)
                    yield _samples_to_pcm16_bytes(samples)

    @property
    def sample_rate(self) -> int:
        return int(self.model.sample_rate)


def create_app(repo_dir: Path, model_dir: Path, *, model_name: str, prompt_text: str,
               prompt_wav: Path, api_key: str | None = None) -> FastAPI:
    engine = _Engine(repo_dir, model_dir)

    @asynccontextmanager
    async def _lifespan(_app: FastAPI):
        engine.configure_warmup(prompt_text, str(prompt_wav))
        engine.start_loading()
        yield

    app = FastAPI(title="CosyVoice OpenAI-compatible bridge", docs_url=None, redoc_url=None,
                  lifespan=_lifespan)
    app.state.engine = engine
    app.state.model_name = model_name

    def _require_auth(request: Request) -> None:
        if not api_key:
            return
        header = request.headers.get("Authorization", "")
        if header != f"Bearer {api_key}":
            raise HTTPException(status_code=401, detail="invalid api key")

    @app.get("/health")
    def health() -> JSONResponse:
        if engine.phase == "ready":
            return JSONResponse({"status": "ok", "model": model_name})
        detail = "cosyvoice model is loading" if engine.phase == "loading" else "cosyvoice model unavailable"
        return JSONResponse({"detail": detail}, status_code=503)

    @app.get("/health/live")
    def health_live() -> JSONResponse:
        """轻量 liveness（M14-24）：进程在服务即 200，与模型能力解耦。

        readiness（engine.phase：loading/ready/failed）仅作信息透出——诚实
        可见但不改变 liveness 判定；恒不取 engine.lock、不触发模型工作，
        合成/加载进行中亦可即刻应答（与 /health 同为零锁读）。
        """
        return JSONResponse({"status": "ok", "liveness": "alive", "readiness": engine.phase})

    @app.post("/v1/audio/speech")
    def speech(payload: SpeechRequest, request: Request) -> Response:
        _require_auth(request)
        if payload.model != model_name:
            raise HTTPException(status_code=404, detail="unknown model")
        if payload.response_format != "wav":
            raise HTTPException(status_code=400, detail="only response_format=wav is supported")
        if engine.phase != "ready":
            detail = "cosyvoice model is loading" if engine.phase == "loading" else "cosyvoice model unavailable"
            raise HTTPException(status_code=503, detail=detail)
        try:
            audio = engine.synthesize(payload.input, prompt_text, str(prompt_wav))
        except Exception:  # noqa: BLE001 —— 固定脱敏文案，不透出内部异常/路径
            raise HTTPException(status_code=500, detail="tts synthesis failed") from None
        if not audio or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
            # 防御：引擎输出不构成有效 WAV 时 fail-closed（不冒充 WAV）
            raise HTTPException(status_code=500, detail="tts synthesis failed")
        return Response(content=audio, media_type="audio/wav")

    @app.post("/v1/audio/speech/stream")
    def speech_stream(payload: SpeechRequest, request: Request) -> StreamingResponse:
        """流式合成：逐块返回 PCM16/mono 裸字节（线格式见响应头 X-Audio-*）。

        - 鉴权 / 模型名 / 就绪态校验与整段端点逐条一致（503/404/401 语义不变）；
        - response_format 不参与（流式恒 PCM；传 "wav" 不报错，文档说明即可）；
        - 首块在端点内同步取到：首块之前的失败还能以 500 + 固定脱敏 JSON 返回
          （流一旦开始，响应头已发出，后续失败只能表现为流提前结束——客户端
          以「收到的字节数」为准，不把截断当成完整音频）。
        """
        _require_auth(request)
        if payload.model != model_name:
            raise HTTPException(status_code=404, detail="unknown model")
        if engine.phase != "ready":
            detail = "cosyvoice model is loading" if engine.phase == "loading" else "cosyvoice model unavailable"
            raise HTTPException(status_code=503, detail=detail)
        chunks = engine.synthesize_stream(payload.input, prompt_text, str(prompt_wav))
        try:
            first = next(chunks, b"")
        except Exception:  # noqa: BLE001 —— 固定脱敏文案，不透出内部异常/路径
            raise HTTPException(status_code=500, detail="tts synthesis failed") from None
        if not first or len(first) % 2:
            # 防御：首块为空或不是完整样本（奇数字节）→ fail-closed，不冒充音频
            raise HTTPException(status_code=500, detail="tts synthesis failed")
        headers = {
            "X-Audio-Format": "pcm_s16le",
            "X-Sample-Rate": str(engine.sample_rate),
            "X-Channels": "1",
            "Cache-Control": "no-store",
        }

        def body() -> Iterator[bytes]:
            yield first
            try:
                for chunk in chunks:
                    if chunk and len(chunk) % 2 == 0:
                        yield chunk
            except Exception:  # noqa: BLE001 —— 头已发出：只能结束流（见 docstring）
                return

        return StreamingResponse(body(), media_type=STREAM_MEDIA_TYPE, headers=headers)

    return app


def main() -> int:
    parser = argparse.ArgumentParser(description="CosyVoice OpenAI-compatible bridge (local only)")
    parser.add_argument("--repo-dir", required=True, help="CosyVoice 官方仓库克隆目录")
    parser.add_argument("--model-dir", required=True, help="Fun-CosyVoice3-0.5B-2512 模型目录")
    parser.add_argument("--host", default="127.0.0.1", help="监听地址（默认且建议 127.0.0.1）")
    parser.add_argument("--port", type=int, default=8011)
    parser.add_argument("--model-name", default=DEFAULT_MODEL_NAME)
    parser.add_argument("--prompt-text", default=DEFAULT_PROMPT_TEXT)
    parser.add_argument("--prompt-wav", default=None, help="默认 <repo-dir>/asset/zero_shot_prompt.wav")
    parser.add_argument(
        "--api-key",
        default=None,
        help="可选 Bearer 鉴权（也可经 COSYVOICE_BRIDGE_API_KEY 注入；不设置 = 无鉴权，仅本机）",
    )
    args = parser.parse_args()

    repo_dir = Path(args.repo_dir).resolve()
    model_dir = Path(args.model_dir).resolve()
    prompt_wav = Path(args.prompt_wav).resolve() if args.prompt_wav else repo_dir / DEFAULT_PROMPT_WAV
    api_key = args.api_key or os.environ.get("COSYVOICE_BRIDGE_API_KEY") or None

    if not repo_dir.is_dir():
        print("[cosyvoice-bridge] FAIL: repo-dir 不存在（先运行 bootstrap_cosyvoice_wsl.sh）", file=sys.stderr)
        return 2
    if not model_dir.is_dir():
        print("[cosyvoice-bridge] FAIL: model-dir 不存在（模型未下载——先运行 bootstrap_cosyvoice_wsl.sh）",
              file=sys.stderr)
        return 2
    if not prompt_wav.is_file():
        print("[cosyvoice-bridge] FAIL: prompt wav 不存在", file=sys.stderr)
        return 2

    # M14-03：确定性 wetext 离线缓存 + 引擎加载前预热（见 _wire_wetext_offline_cache）
    _wire_wetext_offline_cache(model_dir)

    import uvicorn

    app = create_app(
        repo_dir, model_dir,
        model_name=args.model_name, prompt_text=args.prompt_text,
        prompt_wav=prompt_wav, api_key=api_key,
    )
    print(f"[cosyvoice-bridge] serving http://{args.host}:{args.port}/v1/audio/speech (wav)")
    uvicorn.run(app, host=args.host, port=args.port, workers=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
