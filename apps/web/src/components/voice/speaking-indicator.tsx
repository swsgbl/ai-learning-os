"use client";

// 独立复核 2026-12（渐进播放）：朗读状态指示。流式朗读从请求到首声有约 2 s 的
// 「准备」窗口（回落整段 WAV 时 3–10 s），之后才是「朗读中」；此前 UI 只有
// 「重复读题」图标在闪烁，既不说明在读什么，对读屏也不可见。
//
// 按 modern-web-guidance：
// - 过渡状态不用 live region 播报（对读屏用户只是噪音）。「准备中」是等待某个
//   过程，用原生 <progress>（不设 value = 不定态）承载 progressbar 语义，经
//   aria-labelledby 指向可见的状态文字（可见标签优先于 aria-label）；不放兜底
//   文字（会被忽略），不聚焦。
// - 「朗读中」不是进度，是播放：只给可见文字 + 静态图标，不挂 progressbar。
// - 视觉默认静态：状态指示与题面并排、持续数秒且没有对应的「暂停」控件，不做
//   持续动画（减少动效下无需任何特判）；音频出声本身就是反馈。
import { useId } from "react";
import { AudioLines } from "lucide-react";

import { cn } from "@/lib/utils";

import type { SpeakSegment } from "@/lib/voice-session-flow";

/** 准备 = 已发出请求、尚未出声；朗读中 = 音频已排期（扬声器正在/即将出声） */
export type SpeakPhase = "preparing" | "speaking";

const SEGMENT_NOUN = { question: "题面", options: "选项" } as const;

export function SpeakingIndicator({
  phase,
  segment,
  className,
}: {
  phase: SpeakPhase;
  segment: SpeakSegment;
  className?: string;
}) {
  const labelId = useId();
  const noun = SEGMENT_NOUN[segment];
  const label = phase === "preparing" ? `正在准备${noun}语音…` : `正在朗读${noun}…`;
  return (
    <div className={cn("flex items-center gap-1.5", className)} data-testid="speaking-indicator" data-phase={phase}>
      {phase === "preparing" && <progress aria-labelledby={labelId} className="sr-only" />}
      <AudioLines aria-hidden="true" className="size-4 shrink-0 text-accent-strong" />
      <span id={labelId} className="text-xs text-accent-strong">
        {label}
      </span>
    </div>
  );
}
