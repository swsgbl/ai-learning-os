"use client";

// M10-02 审计日志视图（admin-only 端点）：actor / action / target / time / summary。
// 只读 + 可刷新；before/after 折叠展示原始变更（均为角色与草稿状态，不含密钥类字段）。
import { useCallback, useEffect, useRef, useState } from "react";
import { ChevronDown, RefreshCw } from "lucide-react";
import { ApiError, api } from "@/lib/api";
import type { AuditEntry } from "@/lib/types";
import { cn } from "@/lib/utils";
import { gsap, useMotion } from "@/lib/gsap";
import { MOTION, staggerFor } from "@/lib/motion";
import { ErrorState, LoadingState, EmptyState } from "@/components/states";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { formatTime } from "./draft-queue";

// action -> 中文摘要；未知 action 如实显示原始值（不虚构语义）
const ACTION_LABELS: Record<string, string> = {
  "source.create": "登记来源",
  "source.verify": "验证来源",
  "source.license_change": "变更来源授权",
  "dag.publish": "发布概念图",
  "course_import.approve": "通过课程导入",
  "course_import.reject": "驳回课程导入",
  "course_generation.approve": "通过课程生成",
  "course_generation.reject": "驳回课程生成",
  "paper_extractor.approve": "通过试卷抽取",
  "paper_extractor.reject": "驳回试卷抽取",
  "variant_generation.approve": "通过变式生成",
  "variant_generation.reject": "驳回变式生成",
  "role.promote": "提升管理员",
  "role.demote": "降级管理员",
};

function actionLabel(action: string): string {
  return ACTION_LABELS[action] ?? action;
}

function JsonBlock({ title, payload }: { title: string; payload: Record<string, unknown> | null }) {
  if (!payload) return null;
  return (
    <div className="min-w-0">
      <p className="text-xs font-medium text-muted">{title}</p>
      <pre className="mt-1 overflow-x-auto rounded-md bg-bg p-2 font-mono text-xs text-ink/80">
        {JSON.stringify(payload, null, 2)}
      </pre>
    </div>
  );
}

function AuditRow({ entry }: { entry: AuditEntry }) {
  const [open, setOpen] = useState(false);
  return (
    <Card className="overflow-hidden">
      <button
        type="button"
        aria-expanded={open}
        className="flex w-full items-start justify-between gap-3 p-4 text-left outline-offset-[-4px]"
        onClick={() => setOpen((value) => !value)}
      >
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone="accent">{actionLabel(entry.action)}</Badge>
            <span className="text-xs text-muted">
              {entry.actor_username ?? entry.actor_id ?? "本地模式"}
            </span>
          </div>
          <p className="mt-2 truncate text-xs text-muted">
            目标 {entry.target_type} / {entry.target_id}
          </p>
          <p className="mt-1 text-xs text-subtle tabular-nums">{formatTime(entry.created_at)}</p>
        </div>
        <ChevronDown
          className={cn("mt-1 size-4 shrink-0 text-muted transition-transform motion-reduce:transition-none", open && "rotate-180")}
          aria-hidden="true"
        />
      </button>
      {open && (
        <div className="space-y-2 border-t border-border px-4 pt-3 pb-4">
          <p className="text-xs text-muted">
            request id <span className="font-mono">{entry.request_id}</span>
          </p>
          <JsonBlock title="before" payload={entry.before} />
          <JsonBlock title="after" payload={entry.after} />
        </div>
      )}
    </Card>
  );
}

export function AuditLog() {
  const [entries, setEntries] = useState<AuditEntry[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [forbidden, setForbidden] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  // 审计时间线：条目 stagger 入场（时间线语义——自下而上依次浮现）
  useMotion(
    (reduced) => {
      const root = rootRef.current;
      if (!root) return;
      const rows = root.querySelectorAll<HTMLElement>("[data-audit-row]");
      if (rows.length === 0) return;
      if (reduced) {
        gsap.set(rows, { clearProps: "all" });
        return;
      }
      gsap.fromTo(
        rows,
        { autoAlpha: 0, y: MOTION.distance.rise },
        {
          autoAlpha: 1,
          y: 0,
          duration: MOTION.duration.base,
          ease: MOTION.ease.out,
          stagger: staggerFor(rows.length),
          clearProps: "opacity,visibility,transform",
        },
      );
    },
    { scope: rootRef, dependencies: [entries] },
  );

  // M14-189: 拆分 load（纯加载，setState 全在 then/catch 异步回调路径——
  // async/await 的 continuation 会被 lint 视为 effect 直线同步可达，故用
  // promise 链）与 reload（刷新/重试入口：先清旧反馈再加载）。mount effect
  // 只调 load——effect 体内零同步 setState；手动刷新/重试的可见行为与原
  // 实现一致（点击瞬间清 error/forbidden）。
  const load = useCallback(() => {
    api
      .audit(100)
      .then(setEntries)
      .catch((cause: unknown) => {
        if (cause instanceof ApiError && cause.status === 403) {
          setForbidden(true);
        } else {
          setError(cause instanceof Error ? cause.message : "审计日志加载失败");
        }
      });
  }, []);

  const reload = useCallback(() => {
    setError(null);
    setForbidden(false);
    load();
  }, [load]);

  useEffect(() => {
    load();
  }, [load]);

  if (forbidden) {
    return <EmptyState title="需要管理员权限才能查看审计日志。" />;
  }
  if (error) {
    return <ErrorState title="审计日志加载失败" detail={error} onRetry={() => reload()} />;
  }
  if (!entries) {
    return <LoadingState title="正在读取审计日志" />;
  }

  return (
    <div ref={rootRef} className="space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted tabular-nums">最近 {entries.length} 条</p>
        <Button variant="ghost" size="icon" title="刷新审计" aria-label="刷新审计" onClick={() => reload()}>
          <RefreshCw aria-hidden="true" />
        </Button>
      </div>
      {entries.length === 0 ? (
        <EmptyState title="暂无审计记录" />
      ) : (
        <div className="space-y-3">
          {entries.map((entry) => (
            <div key={entry.id} data-audit-row>
              <AuditRow entry={entry} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
