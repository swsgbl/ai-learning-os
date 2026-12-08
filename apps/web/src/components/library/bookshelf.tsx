"use client";

// M19-004 我的教材工作台（审计 02 §7）：导入列表 + 教材→学习链操作。
// 2026-12：导入在服务端后台进行（共享镜像缓存，逐片上报进度）——这里轮询
// 进度；就绪后可「下载到本机」，再走 解析 → 概念 → 一键冲刺。
import { useCallback, useEffect, useState } from "react";
import { BookOpen, Download, RotateCcw } from "lucide-react";
import { api, ApiError, type ImportJob } from "@/lib/api";
import { downloadBlob } from "@/lib/mistake-book";
import {
  IMPORT_STATUS_LABELS,
  importFailed,
  importFailureText,
  importInProgress,
  importProgressFraction,
  importProgressText,
  pdfFilename,
} from "@/lib/textbook-import";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Spinner } from "@/components/ui/spinner";

const PARSE_LABELS: Record<string, string> = {
  parsed: "已解析",
  needs_ocr: "扫描书（需 OCR）",
  pending: "待解析",
};

/** 有书在服务端入库时的刷新间隔 */
const POLL_MS = 2000;

export function Bookshelf({
  onChanged,
  revision = 0,
  onRetryImport,
  onJobs,
}: {
  onChanged?: () => void;
  /** 目录里新导入一本书就 +1：书架立刻刷新并开始轮询进度 */
  revision?: number;
  /** 失败的书重新排队（仍是「导入」——重新确认使用权） */
  onRetryImport?: (resourceId: string) => Promise<void>;
  /** 每次刷新把书架交给上一层（目录据此标出「已在我的教材」） */
  onJobs?: (jobs: ImportJob[]) => void;
}) {
  const [jobs, setJobs] = useState<ImportJob[] | null>(null);
  const [busyJob, setBusyJob] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);
  const [downloadingId, setDownloadingId] = useState<string | null>(null);

  const load = useCallback(() => {
    api.learning
      .listImports()
      .then((rows) => {
        setJobs(rows);
        onJobs?.(rows);
      })
      .catch(() => setJobs([]));
  }, [onJobs]);

  useEffect(() => {
    load();
  }, [load, revision]);

  // 有书在服务端入库：定时刷新看进度（setState 都在 load 的异步回调里）
  const polling = jobs?.some(importInProgress) ?? false;
  useEffect(() => {
    if (!polling) return;
    const timer = setInterval(load, POLL_MS);
    return () => clearInterval(timer);
  }, [polling, load]);

  const run = async (jobId: string, label: string, fn: () => Promise<unknown>) => {
    setBusyJob(jobId);
    setNotice(null);
    try {
      await fn();
      setNotice(`${label}完成`);
      load();
      onChanged?.();
    } catch (cause) {
      setNotice(cause instanceof ApiError ? cause.message : `${label}失败`);
    } finally {
      setBusyJob(null);
    }
  };

  // 从我方服务器下载（不跳内容源）：大书交给浏览器另存
  const download = async (job: ImportJob) => {
    setDownloadingId(job.id);
    setNotice(null);
    try {
      const file = await api.learning.downloadImport(job.id);
      downloadBlob(file.blob, pdfFilename(file.disposition, job.title || job.resource_id));
    } catch (cause) {
      setNotice(cause instanceof ApiError ? cause.message : "下载失败");
    } finally {
      setDownloadingId(null);
    }
  };

  const busy = busyJob !== null;
  const downloading = downloadingId !== null;
  return (
    <Card className="p-4">
      <p className="text-sm font-medium">我的教材</p>
      <p className="mt-1 text-xs text-muted">
        导入的书先由服务器存进自己的库（大书需要一会儿，进度会自动刷新），再「下载到本机」
        ——不依赖来源站点。之后：解析 → 确认概念 → 一键开学习冲刺。
      </p>
      {notice && <p className="mt-2 text-xs text-muted">{notice}</p>}
      {jobs === null ? (
        <p className="mt-3 text-xs text-muted">加载中…</p>
      ) : jobs.length === 0 ? (
        <p className="mt-3 py-4 text-center text-xs text-muted">
          还没有导入的教材——在上方「找教材」搜到书后点「导入」开始
        </p>
      ) : (
        <ul className="mt-3 space-y-2">
          {jobs.map((job) => {
            const parsed = job.parse_status === "parsed";
            const needsOcr = job.parse_status === "needs_ocr";
            const hasConcepts = (job.concept_counts || "").includes("confirmed");
                    const progress = importProgressText(job);
                    const fraction = importProgressFraction(job);
                    const failure = importFailureText(job);
            return (
              <li key={job.id} className="rounded border p-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium">{job.title || job.resource_id}</p>
                    <p className="mt-0.5 text-xs text-muted">
                      {job.status === "ready"
                        ? `${(job.size_bytes / 1048576).toFixed(1)} MB · 已入库`
                        : (IMPORT_STATUS_LABELS[job.status] ?? job.status)}
                      {job.parse_status && ` · ${PARSE_LABELS[job.parse_status] ?? job.parse_status}`}
                      {job.concept_counts && ` · 概念（${job.concept_counts}）`}
                    </p>
                    {progress && (
                      <>
                        {/* 文字每次轮询都在变：不走 aria-live（会念个不停），读屏看下面进度条的 valuenow */}
                        <p className="mt-1 text-xs text-muted">{progress}</p>
                        {fraction !== null && (
                          <Progress value={fraction * 100} className="mt-1 h-1.5" aria-label="服务器入库进度" />
                        )}
                      </>
                    )}
                    {failure && <p className="mt-1 text-xs text-red-600">{failure}</p>}
                  </div>
                  <div className="flex shrink-0 flex-wrap items-center justify-end gap-1.5">
                    {job.status === "ready" && (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={busy || downloading}
                        onClick={() => void download(job)}
                      >
                        <Download className="size-4" aria-hidden="true" />
                        {downloadingId === job.id ? "下载中…" : "下载到本机"}
                      </Button>
                    )}
                    {importFailed(job) && onRetryImport && (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={busy}
                        onClick={() => void onRetryImport(job.resource_id)}
                      >
                        <RotateCcw className="size-4" aria-hidden="true" />
                        重试导入
                      </Button>
                    )}
                    {job.status === "ready" && !job.parse_status && (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={busy}
                        onClick={() => run(job.id, "解析", () => api.learning.parseImport(job.id))}
                      >
                        解析
                      </Button>
                    )}
                    {needsOcr && (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={busy}
                        onClick={() =>
                          run(job.id, "OCR 分批解析", () => api.learning.parseImport(job.id, { ocrMaxPages: 15 }))
                        }
                      >
                        OCR 解析
                      </Button>
                    )}
                    {parsed && !hasConcepts && (
                      <Button
                        size="sm"
                        variant="outline"
                        disabled={busy}
                        onClick={() => run(job.id, "概念提取", () => api.learning.extractConcepts(job.id))}
                      >
                        提取概念
                      </Button>
                    )}
                    {parsed && (
                      <Button
                        size="sm"
                        disabled={busy}
                        onClick={() =>
                          run(job.id, "一键开冲刺", () =>
                            api.learning.createSprintFromTextbook(job.id).then(() => undefined),
                          )
                        }
                      >
                        <BookOpen className="size-4" aria-hidden="true" />
                        一键开冲刺
                      </Button>
                    )}
                    {busyJob === job.id && <Spinner />}
                  </div>
                </div>
              </li>
            );
          })}
        </ul>
      )}
    </Card>
  );
}
