"use client";

// M14-249：voice-studio 接入服务端权威 VoiceSession（M14-248 契约层的
// 第一个消费者）。题面、会话状态、已提交答案、规范化结果、澄清文案、
// 语音报告全部以服务端 resume/commands/answers/report 的返回为唯一权威
// ——本组件不维护答案序号、不复制 FSM 转移表、不预解析答案、不自行
// 评分。M14-250：朗读链切到服务端 TTS 通道（speakWithServerTts：
// POST /synthesize → WAV → 播放真实完成才 resolve，读题回执事件时序
// 语义不变；R1：零客户端 tts 埋点——tts 时延由服务端 /synthesize 内
// 自动埋点权威记录，客户端零 /voice/trace 请求）；通道身份经
// GET /providers 透出（tone 降级如实标注，不谎报真实语音）；收尾停止
// 服务端播放。独立复核 2026-12：朗读缺省走流式 /synthesize/stream
// （Web Audio 攒够 2 s 起播；出声前失败回落整段 WAV；完成凭据是流尾
// 结束标记），组件侧调用与事件时序不变。M14-251：听写链切到服务端 ASR（recordTranscriptVia
// ServerAsr：浏览器录音 → 本地 WAV → POST /transcribe → 服务端
// transcript 唯一权威；浏览器本地听写通道整体移除，asr 时延由
// 服务端 /transcribe 自动埋点权威记录，客户端零 /voice/trace 请求）；
// 录音期间麦克风按钮复用为「停止并提交」（不被禁用），录音/识别/
// 权限失败/不支持/服务端失败状态如实可辨。
// M14-252：听写输入传输升级为 LiveKit 管理——首次语音作答懒连接
// （getOrCreateVoiceInput：session 绑定房间 → token → connect →
// 单音轨 publish，页面加载/渲染零麦克风请求），房间与音轨跨题
// 复用，utterance 录制用已发布轨（recordImpl 注入 controller
// .recordWav，音轨归控制器不停轨）；完卷/unmount 经 releaseVoice
// Input 幂等收尾（停麦克风+断房间）。LiveKit 失败如实提示可重试
// ——绝不静默回退直接浏览器录音；文字作答与选项点击零改动。
// M14-189 朗读事件化约束保持：朗读只在启动完成回调、切题回调、重复
// 读题按钮的事件链中发起，无 effect 驱动的自动朗读，无 set-state-in-effect。
import { useCallback, useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { Mic, Pause, Play, Repeat, Square } from "lucide-react";
import { ApiError, api } from "@/lib/api";
import { optionClickTranscript } from "@/lib/parse-answer";
import type {
  ExamSession,
  VoiceResumeQuestion,
  VoiceSession,
  VoiceSessionReport,
} from "@/lib/types";
import {
  advanceFlow,
  describeVoiceStartError,
  finishVoiceExam,
  recordTranscriptViaServerAsr,
  reconcileSession,
  speakQuestionWithEvents,
  startVoiceSession,
  submitAnswerForSession,
  voiceUnavailableText,
  type SpeakSegment,
  type VoiceFlowView,
} from "@/lib/voice-session-flow";
import { speakWithServerTts, stopServerTtsPlayback } from "@/lib/server-tts";
import { getOrCreateVoiceInput, type LiveKitVoiceInput } from "@/lib/livekit-voice-input";
import { closeLiveSession, openLiveSession } from "@/lib/live-session-flow";
import { voiceRoomName } from "@/lib/livekit-voice-input";
import { stopActiveRecording } from "@/lib/wav-recorder";
import { ErrorState, LoadingState } from "@/components/states";
import { Waveform } from "@/components/voice/waveform";
import { SpeakingIndicator, type SpeakPhase } from "@/components/voice/speaking-indicator";
import { Button } from "./ui/button";
import { Card } from "./ui/card";

export function VoiceStudio({ paperId }: { paperId: string }) {
  const router = useRouter();
  const [exam, setExam] = useState<ExamSession | null>(null);
  const [view, setView] = useState<VoiceFlowView | null>(null);
  const [report, setReport] = useState<VoiceSessionReport | null>(null);
  const [heard, setHeard] = useState("");
  const [clarify, setClarify] = useState<string | null>(null);
  // M14-251：麦克风阶段如实三态。M14-252 扩为四态——idle / connecting
  // （懒连接 LiveKit，短暂且各步有超时兜底，绝不永久停留）/
  // recording（按钮复用为「停止并提交」，保持可用）/ transcribing
  // （上传转写中，不可停）
  const [micPhase, setMicPhase] = useState<"idle" | "connecting" | "recording" | "transcribing">("idle");
  const [speaking, setSpeaking] = useState(false);
  // 朗读阶段（独立复核 2026-12）：正在读哪一段（题面/选项）+ 出声与否。流式通道
  // 从请求到首声有约 2 s，UI 如实区分「正在准备」与「朗读中」；不在朗读时为 null。
  const [speakState, setSpeakState] = useState<{ phase: SpeakPhase; segment: SpeakSegment } | null>(null);
  const [error, setError] = useState<string | null>(null);
  // M14-250：服务端 TTS 通道身份（providers 视图只读透出；尽力而为，
  // 失败缺省 null——徽标缺席不阻塞作答，也不伪造通道事实）
  const [ttsChannel, setTtsChannel] = useState<{ provider: string; fallback: boolean } | null>(null);
  // M14-274: 服务端 live 会话 final transcript（增强面——close 后
  // 服务端 FunASR 权威转写；作答主流程不依赖）
  const [liveTranscript, setLiveTranscript] = useState<string[] | null>(null);
  const started = useRef(false);
  const submitted = useRef(false);
  // M14-252：LiveKit 语音输入控制器（跨题复用；回调链取最新值——
  // render 期不读 ref，与既有 ref 模式一致）
  const voiceInputRef = useRef<LiveKitVoiceInput | null>(null);
  // 异步回调链读取最新权威上下文（M14-247 同款 ref 模式；render 期不读
  // ref——会话/题目展示一律走 view state，ref 只供回调链取最新值）
  const examIdRef = useRef<string | null>(null);
  const sessionIdRef = useRef<string | null>(null);
  const sessionRef = useRef<VoiceSession | null>(null);
  const questionTotalRef = useRef(0);

  // 服务端权威状态进 view（含 session/当前题/已提交答案/总题数）
  const applyServerView = useCallback((next: VoiceFlowView) => {
    sessionRef.current = next.session;
    questionTotalRef.current = next.questionTotal;
    setView(next);
  }, []);

  // 仅替换权威 session（commands/answers 响应回传的最新状态）
  const applyServerSession = useCallback((session: VoiceSession) => {
    sessionRef.current = session;
    setView((current) => (current ? { ...current, session } : current));
  }, []);

  // M14-252：LiveKit 输入收尾（完卷/离场/unmount 共用）——停本地
  // 麦克风 + 断开房间（控制器幂等保证恰一次），ref 即时置空防重复。
  const releaseVoiceInput = useCallback(async () => {
    const controller = voiceInputRef.current;
    voiceInputRef.current = null;
    // M14-274: 先断本地输入（停帧源），再关服务端 live 会话（冲刷
    // 服务端转写——final transcript 进增强面展示；失败静默降级）
    if (controller) await controller.disconnect();
    const sessionId = sessionIdRef.current;
    if (sessionId) {
      const texts = await closeLiveSession(sessionId);
      if (texts) setLiveTranscript(texts);
    }
  }, []);

  // 收尾（验收 7）：权威语音报告进入视图模型（可断言渲染），保留既有
  // 跳转 review 体验；提交路径停止服务端 TTS 播放（M14-250：离场后
  // 未决播放不再结算、不发读题回执，替代浏览器朗读时代的取消语义）；
  // M14-252：同时断开 LiveKit 语音输入（停麦克风+断房间）。
  const completeExam = useCallback((authoritativeReport: VoiceSessionReport) => {
    submitted.current = true;
    setReport(authoritativeReport);
    stopServerTtsPlayback();
    void releaseVoiceInput();
    const examId = examIdRef.current;
    if (examId) router.push(`/review/${examId}`);
  }, [router, releaseVoiceInput]);

  // 终态会话收尾：REPORT_READY 后 submitExam + 权威报告（不自行评分）
  const finishFlow = useCallback(async () => {
    const examId = examIdRef.current;
    const sessionId = sessionIdRef.current;
    if (!examId || !sessionId || submitted.current) return;
    try {
      const outcome = await finishVoiceExam(examId, sessionId);
      // M14-275：完卷收尾确定性——先 await 本地输入断开 + 服务端 live
      // 会话 close（含 FunASR 冲刷）完成，再跳转 review：浏览器离开前
      // 服务端权威转写已落（失败仍静默降级——增强面不阻塞完卷）。
      await releaseVoiceInput();
      completeExam(outcome.report);
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 404) {
        setError(voiceUnavailableText(cause));
        return;
      }
      setError(cause instanceof Error ? cause.message : "提交失败");
    }
  }, [completeExam, releaseVoiceInput]);

  // 409 后重新对齐（验收 6）：resume 权威回读，本地不覆盖 FSM；终态分流
  // 收尾；404 如实提示不可用
  const realignSession = useCallback(async () => {
    const sessionId = sessionIdRef.current;
    if (!sessionId) return;
    try {
      const reconciled = await reconcileSession(sessionId);
      if (reconciled.kind === "active") {
        applyServerView(reconciled.view);
        setError("服务端状态已变化，已按服务端返回重新对齐当前题。");
        return;
      }
      await finishFlow();
    } catch (cause) {
      if (cause instanceof ApiError && cause.status === 404) {
        setError(voiceUnavailableText(cause));
        return;
      }
      setError(cause instanceof Error ? cause.message : "重新对齐失败");
    }
  }, [applyServerView, finishFlow]);

  const handleFlowError = useCallback(async (cause: ApiError) => {
    if (cause.status === 409) {
      await realignSession();
      return;
    }
    if (cause.status === 404) {
      setError(voiceUnavailableText(cause));
      return;
    }
    setError(cause.message);
  }, [realignSession]);

  // M14-189（保持）：朗读为参数化异步入口，仅在启动完成回调、切题回调、
  // 重复读题按钮的事件链调用——无 effect 驱动。M14-249：朗读拆为题面/
  // 选项两段，各段真实完成后才由 flow 层发 question_read/options_read；
  // 朗读失败/中断不发事件不谎报（flow 层保证）。M14-250 R1：朗读直连
  // 服务端 TTS 通道（speakWithServerTts，零客户端 tts 埋点——tts 时延
  // 由服务端 /synthesize 自动埋点权威记录）。
  const speakQuestion = useCallback(
    async (target: VoiceResumeQuestion, order: number, total: number) => {
      const sessionId = sessionIdRef.current;
      const current = sessionRef.current;
      if (!sessionId || !current) return;
      setSpeaking(true);
      setSpeakState({ phase: "preparing", segment: "question" });
      setClarify(null);
      try {
        const session = await speakQuestionWithEvents({
          sessionId,
          status: current.status,
          question: target,
          index: order,
          total,
          // 阶段更新都发生在 promise 回调内（onStarted = 扬声器出声时刻），非 effect
          speakPhase: (text, segment) => {
            setSpeakState({ phase: "preparing", segment });
            return speakWithServerTts(text, { onStarted: () => setSpeakState({ phase: "speaking", segment }) });
          },
          // 命令响应即时对齐：状态框如实显示 READING_*，朗读失败后重试不再先撞 409
          onSession: applyServerSession,
        });
        if (session) applyServerSession(session);
      } catch (cause) {
        if (cause instanceof ApiError) await handleFlowError(cause);
        else setError(cause instanceof Error ? cause.message : "语音朗读失败");
      } finally {
        setSpeaking(false);
        setSpeakState(null);
      }
    },
    [applyServerSession, handleFlowError],
  );

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    // 启动顺序（验收 1）：startExam 成功 → 创建权威 VoiceSession →
    // resume 对齐当前题/已提交答案；404/失败如实暴露（ErrorState），
    // 不伪造可用状态。状态更新全在 promise 回调内（M14-189 约束保持）。
    startVoiceSession(paperId)
      .then(({ exam: startedExam, view: initial }) => {
        examIdRef.current = startedExam.exam_id;
        sessionIdRef.current = initial.session.session_id;
        setExam(startedExam);
        applyServerView(initial);
        // M14-250：服务端 TTS 通道身份（providers 只读视图）——尽力
        // 而为，失败缺省（徽标缺席不阻塞作答）；promise 回调内更新，
        // 非 effect 同步 setState
        void api.voiceProviders().then(
          (providers) => setTtsChannel({ provider: providers.tts.provider, fallback: providers.tts.fallback }),
          () => setTtsChannel(null),
        );
        // M14-189（保持）：首题自动朗读在启动完成回调内（题目就绪即读）
        const first = initial.question;
        if (first) void speakQuestion(first, initial.session.question_index, initial.questionTotal);
      })
      .catch((cause: Error) => setError(describeVoiceStartError(cause)));
  }, [paperId, applyServerView, speakQuestion]);

  // M14-252：unmount 收尾——断开 LiveKit 房间并停止本地麦克风（幂等，
  // 与 completeExam 共用 releaseVoiceInput）。纯清理 effect：体内零
  // setState、零麦克风请求、零答案流驱动（不违反 M14-189 事件化约束）。
  useEffect(() => {
    return () => {
      void releaseVoiceInput();
    };
  }, [releaseVoiceInput]);

  const question = view?.question ?? null;

  // 答案提交后的推进（验收 5/7）：以 answers 响应回传的权威 session 为
  // 准——先离开作答状态（commit_confirmed/skip 由 flow 层按服务端
  // status 选择），再按服务端 index/total 判定读下题或收尾（REPORT_READY
  // → submitExam + 权威语音报告）。
  async function advanceFrom(authoritative: VoiceSession) {
    const examId = examIdRef.current;
    const sessionId = sessionIdRef.current;
    if (!examId || !sessionId) return;
    try {
      const outcome = await advanceFlow({
        examId,
        sessionId,
        session: authoritative,
        questionTotal: questionTotalRef.current,
      });
      if (outcome.kind === "question") {
        applyServerView(outcome.view);
        setHeard("");
        setClarify(null);
        const upcoming = outcome.view.question;
        // M14-189（保持）：切题自动朗读在事件回调内（完成分支不朗读）
        if (upcoming) {
          void speakQuestion(upcoming, outcome.view.session.question_index, outcome.view.questionTotal);
        }
        return;
      }
      if (outcome.kind === "finished") {
        // submitExam 与权威语音报告均已成功（flow 层顺序保证）
        completeExam(outcome.outcome.report);
      }
    } catch (cause) {
      if (cause instanceof ApiError) await handleFlowError(cause);
      else setError(cause instanceof Error ? cause.message : "推进失败");
    }
  }

  // 语音与文字候选答案统一走服务端 /answers（验收 4/5）：transcript
  // 原文上送（选项点击也转成服务端可靠解析的 transcript），解析/规范化/
  // 判定全部由服务端执行；event_id 由 flow 层一次逻辑答案恰生成一次
  // （网络重试同键）。accepted → 服务端 normalized_answer 即已提交答案
  // （回读展示 + 自动推进，与原 UX 一致）；accepted=false → 服务端澄清
  // 文案，客户端不猜答案。
  async function submitTranscript(transcript: string) {
    const current = view;
    if (!current?.question) return;
    const trimmed = transcript.trim();
    if (!trimmed) {
      setError("没有识别出有效答案，可以重说或用文字提交。");
      return;
    }
    try {
      const result = await submitAnswerForSession({
        sessionId: current.session.session_id,
        transcript: trimmed,
        questionId: current.question.id,
      });
      if (result.session) applyServerSession(result.session);
      if (!result.accepted) {
        setClarify(result.clarified_question ?? "没有听清，请再说一遍具体选项。");
        return;
      }
      const committed = result.normalized_answer ?? null;
      setView((latest) => (latest ? { ...latest, committedAnswer: committed } : latest));
      setClarify(null);
      const authoritative = result.session ?? sessionRef.current;
      if (authoritative) await advanceFrom(authoritative);
      else await realignSession();
    } catch (cause) {
      if (cause instanceof ApiError) await handleFlowError(cause);
      else setError(cause instanceof Error ? cause.message : "答案同步失败");
    }
  }

  // M14-252：语音作答 = LiveKit 管理输入 → 服务端 ASR → 既有 /answers
  // 权威链。首次点击懒连接（页面加载零麦克风请求）；连接成功后每段
  // utterance 复用已发布轨录音（controller.recordWav）→ 本地 WAV →
  // POST /transcribe → 服务端 transcript。录音期间麦克风按钮复用为
  // 「停止并提交」（stopActiveRecording 触发录音收尾，promise 链自然
  // 继续转写）；asr 时延由服务端 /transcribe 自动埋点权威记录——此处
  // 零 /voice/trace 请求。LiveKit 失败/断连如实提示可重试（下次点击
  // 走 getOrCreateVoiceInput 显式重连），绝不静默回退直接浏览器录音。
  async function listen() {
    const current = view;
    if (!current?.question || micPhase !== "idle") return;
    setError(null);
    let controller = voiceInputRef.current;
    if (!controller || controller.state().status !== "connected") {
      setMicPhase("connecting");
      try {
        controller = await getOrCreateVoiceInput(controller, current.session.session_id);
        voiceInputRef.current = controller;
        // M14-274: 连接成功即打开服务端 live 会话（同房间订阅已发布
        // 音轨——增强面，失败静默不阻塞作答）
        const liveRoom = voiceRoomName(current.session.session_id);
        if (liveRoom) void openLiveSession(current.session.session_id, liveRoom);
      } catch (cause) {
        voiceInputRef.current = null; // 失败不留 stale 控制器
        setError(cause instanceof Error ? cause.message : "语音连接失败，请重试");
        setMicPhase("idle");
        return;
      }
    }
    const active = controller;
    setMicPhase("recording");
    try {
      const transcript = await recordTranscriptViaServerAsr({
        recordImpl: () => active.recordWav(),
        onRecorded: () => setMicPhase("transcribing"),
      });
      setHeard(transcript);
      await submitTranscript(transcript);
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "语音作答失败");
    } finally {
      setMicPhase("idle");
    }
  }

  // 录音中的麦克风按钮点击 = 请求停止录音并进入提交链（幂等——
  // stopActiveRecording 对无活跃录音 no-op）；connecting/transcribing
  // 阶段不可中断（按钮已禁用，各步有超时兜底绝不永久停留）
  function onMicClick() {
    if (micPhase === "recording") {
      stopActiveRecording();
      return;
    }
    if (micPhase === "connecting" || micPhase === "transcribing") return;
    void listen();
  }

  async function next() {
    const current = sessionRef.current;
    if (!current || submitted.current) return;
    await advanceFrom(current);
  }

  if (error && !exam) return <ErrorState title="无法开始语音练习" detail={error} />;
  if (!exam || !view || !question)
    return <LoadingState title="正在准备语音练习" detail="正在向服务端申请语音会话。" />;

  const submitTyped = async () => {
    await submitTranscript(heard);
  };

  // 朗读期间按钮保持可聚焦（aria-disabled 而非 disabled：disabled 会把它移出焦点序，
  // 读完后焦点回不到这里）；但 aria-disabled 只陈述状态，激活必须在这里拦下。
  const repeatQuestion = () => {
    if (speaking) return;
    setError(null); // 显式重试：清掉上一轮的失败提示（与 listen() 同口径），不让成功重试后还挂着旧错误
    void speakQuestion(question, view.session.question_index, view.questionTotal);
  };

  return (
    // M14-254：非敏感 DOM 契约属性（真实验收 harness 的锚点，零视觉/
    // 行为变更）——data-voice-studio（根）、data-mic-phase（当前麦克风
    // 阶段四态）、data-voice-session-id（权威 session_id，UUID 形态）。
    // 永不经由这些属性暴露 token/ws_url JWT/identity 或控制器内部。
    <div
      className="space-y-5"
      data-voice-studio
      data-mic-phase={micPhase}
      data-voice-session-id={view.session.session_id}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0">
          <p className="text-xs text-muted">语音陪练 · 服务端权威会话</p>
          <h1 className="font-display text-2xl">{exam.paper_title}</h1>
        </div>
        <div className="rounded-lg bg-surface px-3 py-2 text-right shadow-border">
          <p className="text-[10px] text-muted">进度</p>
          <p className="font-mono text-lg leading-none tabular-nums">
            {view.session.question_index + 1}/{view.questionTotal}
          </p>
          <p className="mt-1 text-[10px] text-muted">{view.session.status}</p>
          {ttsChannel && (
            <p className="mt-1 text-[10px] text-muted" data-testid="tts-channel">
              TTS {ttsChannel.provider}
              {ttsChannel.fallback ? "（降级替身，非真实语音）" : ""}
            </p>
          )}
        </div>
      </div>

      <Card className="p-5 sm:p-6">
        {/* 题型行与朗读状态同占一行、行高固定：指示器出现/消失不挪动题面 */}
        <div className="flex min-h-4 items-center justify-between gap-3">
          <p className="text-xs text-muted">{question.type === "tf" ? "判断" : "选择"}</p>
          {speakState && <SpeakingIndicator phase={speakState.phase} segment={speakState.segment} />}
        </div>
        <p className="mt-3 font-display text-xl leading-snug">{question.stem}</p>
        <ul className="mt-5 space-y-2">
          {question.options?.map((option) => {
            const active = view.committedAnswer === option.key;
            return (
              <li key={option.key}>
                <button
                  type="button"
                  aria-pressed={active}
                  onClick={() => void submitTranscript(optionClickTranscript(question, option))}
                  className={`flex w-full items-start gap-3 rounded-lg px-4 py-3 text-left text-sm shadow-border transition-colors duration-150 outline-offset-2 ${
                    active
                      ? "bg-accent text-accent-fg"
                      : "bg-surface hover:bg-surface-2"
                  }`}
                >
                  <span className="font-medium">{option.key}</span>
                  <span>{option.text}</span>
                </button>
              </li>
            );
          })}
        </ul>
      </Card>

      <Card className="p-4">
        <Waveform active={micPhase !== "idle"} className="mb-3" />
        {/* M14-274: 服务端 live 权威转写（增强面——close 冲刷后展示） */}
        {liveTranscript && liveTranscript.length > 0 && (
          <p data-testid="server-live-transcript" className="mb-2 text-xs text-muted-foreground">
            服务端转写：{liveTranscript.join(" ")}
          </p>
        )}
        <div className="flex flex-wrap items-center gap-2">
          <Button
            variant="outline"
            size="icon"
            onClick={repeatQuestion}
            aria-disabled={speaking}
            className="aria-disabled:cursor-default aria-disabled:opacity-45"
            aria-label="重复读题"
          >
            <Repeat aria-hidden="true" />
          </Button>
          {/* M14-251：录音期间按钮保持可用并复用为「停止并提交」；
              M14-252：connecting/transcribing（不可中断且各有超时兜底）
              阶段禁用——录音阶段绝不整段禁用 */}
          <Button
            onClick={onMicClick}
            disabled={micPhase === "connecting" || micPhase === "transcribing"}
            className="flex-1"
            aria-label={
              micPhase === "recording"
                ? "停止录音并提交识别"
                : micPhase === "connecting"
                  ? "正在连接语音服务"
                  : micPhase === "transcribing"
                    ? "正在识别语音"
                    : "语音作答"
            }
          >
            {micPhase === "recording" ? (
              <Square aria-hidden="true" />
            ) : micPhase === "connecting" || micPhase === "transcribing" ? (
              <Pause aria-hidden="true" />
            ) : (
              <Mic aria-hidden="true" />
            )}
            {micPhase === "recording"
              ? "停止并提交"
              : micPhase === "connecting"
                ? "连接中"
                : micPhase === "transcribing"
                  ? "识别中"
                  : "语音作答"}
          </Button>
          <Button variant="outline" onClick={() => void next()}>
            <Play aria-hidden="true" />
            下一题
          </Button>
        </div>
        <form
          className="mt-3 flex flex-col gap-2 sm:flex-row"
          onSubmit={(event) => {
            event.preventDefault();
            void submitTyped();
          }}
        >
          <input
            value={heard}
            onChange={(event) => setHeard(event.target.value)}
            placeholder="也可以打字：选 A / 第二个 / 正确"
            aria-label="文字作答"
            className="h-11 w-full rounded-lg bg-surface px-3 text-sm shadow-border placeholder:text-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring sm:flex-1"
          />
          <Button type="submit" variant="outline" disabled={!heard.trim()}>
            提交
          </Button>
        </form>
        {clarify && (
          <p className="mt-2 text-sm text-muted" role="status">
            {clarify}
          </p>
        )}
        {error && (
          <p role="alert" className="mt-2 text-sm text-bad">
            {error}
          </p>
        )}
      </Card>

      {report && (
        <Card className="p-4" data-testid="voice-report">
          <p className="text-xs text-muted">语音报告（服务端权威投影）</p>
          <p className="mt-2 text-sm leading-relaxed">{report.spoken_text}</p>
          {report.mistake_summary.length > 0 && (
            <p className="mt-2 text-xs text-muted">
              错题 {report.mistake_summary.length} 道 · 补救概念 {report.remediation_summary.length} 个 ·
              书面报告 {report.written_report_url}
            </p>
          )}
        </Card>
      )}
    </div>
  );
}
