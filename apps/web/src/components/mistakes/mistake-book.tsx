"use client";

// 错题本（/mistakes）：全部考试里答错过的题的一处汇总。
// - 筛选条件放在地址栏（?status=&knowledge=）：返回、刷新、分享链接都不丢；
//   地址是唯一事实源，组件不另存一份筛选状态。
// - 列表、计数、状态全部由服务端从答题历史推导，客户端不自己判断「掌握没掌握」。
// - 答案与解析用原生 <details>/<summary>：页内查找能命中折叠内容、读屏器可用、零脚本。
// - 导出（CSV / Anki）走带登录态的下载；打印 / 存为 PDF 用浏览器打印，打印前把折叠的
//   答案全部展开（关闭的 <details> 不进打印页），打印后恢复。
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Download, Printer } from "lucide-react";
import { API_BASE, api } from "@/lib/api";
import { probeAuth, type AuthState } from "@/lib/auth";
import {
  MISTAKE_STATUS_META,
  downloadBlob,
  exportFilename,
  formatReviewTime,
  formatWrongDate,
  mistakeBookHref,
  mistakeBookQuery,
  parseMistakeFilters,
  statusOptions,
  type MistakeBookFilters,
  type MistakeExportFormat,
} from "@/lib/mistake-book";
import { answerLabel } from "@/lib/parse-answer";
import type { MistakeBook, MistakeRecord, MistakeStatus } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { EmptyState, ErrorState, LoadingState } from "@/components/states";

const STATUS_TONE: Record<MistakeStatus, "bad" | "accent" | "good"> = {
  open: "bad",
  reviewing: "accent",
  mastered: "good",
};

const SELECT_CLASS =
  "h-11 rounded-lg bg-surface px-3 text-sm text-ink shadow-border focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring md:h-9";

const COUNT_TILES: Array<{ status: MistakeStatus; label: string }> = [
  { status: "open", label: "待订正" },
  { status: "reviewing", label: "复习中" },
  { status: "mastered", label: "已掌握" },
];

function emptyCopy(filters: MistakeBookFilters, total: number): { title: string; detail: string } {
  if (total === 0) {
    return {
      title: "还没有错题",
      detail: "作答并交卷后，答错的题会自动收进来；同一道题多次作答合并为一条。",
    };
  }
  const label = MISTAKE_STATUS_META[filters.status].label;
  if (filters.knowledge) {
    return {
      title: `「${filters.knowledge}」下没有${label}的错题`,
      detail: "换一个知识点，或恢复默认筛选。",
    };
  }
  return {
    title: `没有${label}的错题`,
    detail: filters.status === "open" ? "答错过的题都已订正，复习进度在「还没掌握」里。" : "之后答错的题会出现在这里。",
  };
}

function MistakeItem({ item }: { item: MistakeRecord }) {
  const question = { type: item.question_type, options: item.options };
  const due = item.status !== "mastered" && item.overdue_ratio >= 1;
  const wrongAnswers = item.wrong_answers.map((answer) => answerLabel(question, answer)).join("、");
  return (
    <li>
      <Card className="p-4 break-inside-avoid">
        <div className="flex flex-wrap items-center gap-1.5">
          <Badge tone={STATUS_TONE[item.status]}>{MISTAKE_STATUS_META[item.status].label}</Badge>
          {due && <Badge tone="bad">已到期</Badge>}
          {item.knowledge.map((concept) => (
            <Badge key={concept} className="font-normal">
              {concept}
            </Badge>
          ))}
        </div>
        <p className="mt-2 text-sm font-medium leading-relaxed">{item.stem}</p>
        {item.options.length > 0 && (
          <ul className="mt-2 space-y-0.5 text-sm leading-relaxed text-muted">
            {item.options.map((option) => (
              <li key={option.key}>
                <span className="text-ink">{option.key}.</span> {option.text}
              </li>
            ))}
          </ul>
        )}
        <details className="mt-3">
          <summary className="cursor-pointer rounded text-sm text-accent-strong outline-offset-4">
            查看答案与解析
          </summary>
          <dl className="mt-3 space-y-2 text-sm">
            <div>
              <dt className="text-xs text-muted">我的答案</dt>
              <dd className="leading-relaxed">
                {wrongAnswers}
                {item.wrong_count > 1 && (
                  <span className="ml-2 text-xs tabular-nums text-muted">累计答错 {item.wrong_count} 次</span>
                )}
              </dd>
            </div>
            <div>
              <dt className="text-xs text-muted">正确答案</dt>
              <dd className="leading-relaxed">{answerLabel(question, item.expected)}</dd>
            </div>
            <div>
              <dt className="text-xs text-muted">解析</dt>
              <dd className="leading-relaxed">{item.explanation}</dd>
            </div>
            {item.diagnosis && (
              <div>
                <dt className="text-xs text-muted">错因</dt>
                <dd className="leading-relaxed">{item.diagnosis}</dd>
              </div>
            )}
          </dl>
          <p className="mt-3 text-xs leading-relaxed tabular-nums text-muted">
            来源：{item.paper_title} · 答错 {item.wrong_count} 次 / 作答 {item.attempt_count} 次
            {item.correct_streak > 0 && ` · 已连续答对 ${item.correct_streak} 次`} · 最近答错{" "}
            <time dateTime={item.last_wrong_at}>{formatWrongDate(item.last_wrong_at)}</time> · 下次复习{" "}
            <time dateTime={item.next_review_at}>{formatReviewTime(item.next_review_at)}</time>
          </p>
          <Link
            href={`/review/${encodeURIComponent(item.exam_id)}`}
            className="mt-2 inline-block rounded text-sm text-accent-strong outline-offset-4"
          >
            回看这场考试的报告
          </Link>
        </details>
      </Card>
    </li>
  );
}

export function MistakeBookView() {
  const rootRef = useRef<HTMLDivElement>(null);
  const router = useRouter();
  const searchParams = useSearchParams();
  const filters = parseMistakeFilters(searchParams);
  const [auth, setAuth] = useState<AuthState | null>(null);
  // 结果连同它对应的查询串一起存：查询串对不上就是「正在读新的」，旧响应晚到也不会串台
  const [result, setResult] = useState<{ query: string; book: MistakeBook } | null>(null);
  const [failure, setFailure] = useState<{ query: string; message: string } | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [exporting, setExporting] = useState<MistakeExportFormat | null>(null);
  const [exportError, setExportError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    probeAuth(API_BASE)
      .then((state) => {
        if (active) setAuth(state);
      })
      .catch(() => {
        if (active) setAuth({ mode: "anonymous" });
      });
    return () => {
      active = false;
    };
  }, []);

  const query = mistakeBookQuery(filters);
  const status = filters.status;
  const knowledge = filters.knowledge ?? null;
  const allowed = auth?.mode === "disabled" || auth?.mode === "authenticated";

  // 加载只依赖原始值（查询串 + 重试计数），不需要手工 memo：与既有工作台同款走 promise 链，
  // effect 体内零同步 setState。认证状态未定（null）时绝不发受保护请求——未登录访问会被
  // 401 全局跳转打断浏览；active 标记丢弃筛选变化后晚到的旧响应。
  useEffect(() => {
    if (!allowed) return;
    let active = true;
    api
      .mistakeBook({ status, knowledge: knowledge ?? undefined })
      .then((book) => {
        if (!active) return;
        setResult({ query, book });
        setFailure(null);
      })
      .catch((cause: unknown) => {
        if (active) setFailure({ query, message: cause instanceof Error ? cause.message : "请求失败" });
      });
    return () => {
      active = false;
    };
  }, [allowed, attempt, query, status, knowledge]);

  // 重试：先清掉旧错误，再用计数器触发一次重新加载
  const reload = () => {
    setFailure(null);
    setAttempt((current) => current + 1);
  };

  // 打印 / 存为 PDF：关闭的 <details> 不进打印页——打印前全部展开，打印后恢复原样
  useEffect(() => {
    let opened: HTMLDetailsElement[] = [];
    const expandAll = () => {
      opened = Array.from(rootRef.current?.querySelectorAll<HTMLDetailsElement>("details:not([open])") ?? []);
      for (const details of opened) details.open = true;
    };
    const restore = () => {
      for (const details of opened) details.open = false;
      opened = [];
    };
    window.addEventListener("beforeprint", expandAll);
    window.addEventListener("afterprint", restore);
    return () => {
      window.removeEventListener("beforeprint", expandAll);
      window.removeEventListener("afterprint", restore);
    };
  }, []);

  const book = result?.query === query ? result.book : null;
  const meta = result?.book ?? null; // 计数与知识点列表不受筛选影响：用最近一次的结果即可
  const error = failure?.query === query ? failure.message : null;

  const changeFilter = (patch: { status?: MistakeBookFilters["status"]; knowledge?: string | null }) => {
    const next: MistakeBookFilters = {
      status: patch.status ?? filters.status,
      knowledge: patch.knowledge === null ? undefined : (patch.knowledge ?? filters.knowledge),
    };
    router.replace(mistakeBookHref(next), { scroll: false });
  };

  const exportFile = async (format: MistakeExportFormat) => {
    setExporting(format);
    setExportError(null);
    try {
      const file = await api.mistakeBookExport(format, { status, knowledge: knowledge ?? undefined });
      downloadBlob(file.blob, exportFilename(file.filename, format));
    } catch (cause) {
      setExportError(cause instanceof Error ? cause.message : "导出失败");
    } finally {
      setExporting(null);
    }
  };

  return (
    <div ref={rootRef} className="space-y-6">
      <header>
        <p className="text-xs text-muted">错题本</p>
        <h1 className="mt-1 font-display text-3xl">我的错题</h1>
        <p className="mt-2 max-w-xl text-sm leading-relaxed text-muted">
          汇总你在全部考试里答错过的题。同一道题多次作答合并为一条：订正后从「待订正」移到「复习中」，复习间隔拉满后归入「已掌握」。
        </p>
      </header>

      {auth?.mode === "disabled" && (
        <Card className="p-4 text-xs text-muted">本地模式：未配置 AUTH_SECRET，学习数据仅保存在本机。</Card>
      )}
      {auth?.mode === "anonymous" && (
        <Card className="p-6">
          <h2 className="font-display text-xl">请先登录</h2>
          <p className="mt-2 max-w-md text-sm leading-relaxed text-muted">登录后这里会汇总你答错过的每一道题。</p>
          <Button asChild className="mt-4">
            <Link href="/login">前往登录</Link>
          </Button>
        </Card>
      )}
      {!auth && <LoadingState title="正在确认访问权限" />}

      {allowed && (
        <>
          <section aria-label="错题统计">
            <dl className="grid grid-cols-3 gap-2">
              {COUNT_TILES.map(({ status: tile, label }) => (
                <div key={tile} className="rounded-xl bg-surface px-3 py-2 shadow-border">
                  <dt className="text-xs text-muted">{label}</dt>
                  <dd className="mt-0.5 font-display text-2xl tabular-nums">{meta ? meta.counts[tile] : "—"}</dd>
                </div>
              ))}
            </dl>
          </section>

          <search aria-label="错题筛选" className="print:hidden">
            <div className="flex flex-wrap items-end gap-3">
              <label className="block">
                <span className="mb-1 block text-xs text-muted">状态</span>
                <select
                  className={SELECT_CLASS}
                  value={status}
                  onChange={(event) => changeFilter({ status: event.target.value as MistakeBookFilters["status"] })}
                >
                  {statusOptions(meta?.counts ?? null).map((option) => (
                    <option key={option.status} value={option.status}>
                      {option.label}
                    </option>
                  ))}
                </select>
              </label>
              <label className="block">
                <span className="mb-1 block text-xs text-muted">知识点</span>
                <select
                  className={SELECT_CLASS}
                  value={knowledge ?? ""}
                  onChange={(event) => changeFilter({ knowledge: event.target.value || null })}
                >
                  <option value="">全部知识点</option>
                  {(meta?.concepts ?? []).map((concept) => (
                    <option key={concept.concept_id} value={concept.concept_id}>
                      {concept.concept_id}（{concept.total}）
                    </option>
                  ))}
                </select>
              </label>
              {(status !== "active" || knowledge) && (
                <Button variant="ghost" size="sm" onClick={() => router.replace("/mistakes", { scroll: false })}>
                  恢复默认筛选
                </Button>
              )}
            </div>
          </search>

          <div className="space-y-2 print:hidden">
            <div className="flex flex-wrap gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={exporting !== null || !book || book.item_count === 0}
                onClick={() => exportFile("csv")}
              >
                <Download className="size-4" aria-hidden="true" />
                {exporting === "csv" ? "正在导出…" : "导出 CSV"}
              </Button>
              <Button
                variant="outline"
                size="sm"
                disabled={exporting !== null || !book || book.item_count === 0}
                onClick={() => exportFile("anki")}
              >
                <Download className="size-4" aria-hidden="true" />
                {exporting === "anki" ? "正在导出…" : "导出 Anki 卡片"}
              </Button>
              <Button variant="outline" size="sm" disabled={!book || book.item_count === 0} onClick={() => window.print()}>
                <Printer className="size-4" aria-hidden="true" />
                打印 / 存为 PDF
              </Button>
            </div>
            <p className="text-xs leading-relaxed text-muted">
              导出与打印的是当前筛选下的错题。Anki：文件 → 导入，选导出的 .txt（正面是题目，背面是答案与解析）。
            </p>
            {exportError && (
              <p role="alert" className="text-sm text-bad">
                导出失败：{exportError}
              </p>
            )}
          </div>

          <section data-mistake-list aria-labelledby="mistake-list-heading">
            <h2 id="mistake-list-heading" className="mb-3 font-display text-2xl">
              {MISTAKE_STATUS_META[status].label}
              {book && <span className="ml-2 align-middle text-sm font-normal tabular-nums text-muted">共 {book.item_count} 条</span>}
            </h2>
            {error ? (
              <ErrorState title="错题本加载失败" detail={error} onRetry={reload} />
            ) : !book ? (
              <LoadingState title="正在读取错题本" />
            ) : book.item_count === 0 ? (
              <EmptyState {...emptyCopy(filters, book.counts.total)} />
            ) : (
              <ul className="space-y-3">
                {book.items.map((item) => (
                  <MistakeItem key={`${item.paper_id}:${item.question_id}`} item={item} />
                ))}
              </ul>
            )}
          </section>
        </>
      )}
    </div>
  );
}
