"use client";

// 找教材 + 我的教材：两个卡片之间的衔接在这里。
// 目录里点「导入」→ 服务端后台把书存进共享缓存 → 书架立刻刷新并轮询进度
// → 就绪后「下载到本机」。书架上有哪几本回流给目录：已导入的不再给「导入」，
// 正在入库的就地把进度显示在这一行（用户点的就是这一行）。
import { useCallback, useMemo, useState } from "react";
import { api, ApiError, type ImportJob } from "@/lib/api";
import { importInProgress, importReceiptFor, importedResourceIds } from "@/lib/textbook-import";
import { Bookshelf } from "@/components/library/bookshelf";
import { CatalogSection } from "@/components/library/catalog-section";

export function TextbookWorkspace() {
  const [revision, setRevision] = useState(0);
  const [importingId, setImportingId] = useState<string | null>(null);
  const [importError, setImportError] = useState<string | null>(null);
  // 最近一次点了「导入」的那本书：回执跟着它在书架上的最新状态走
  const [receipt, setReceipt] = useState<{ resourceId: string; title: string } | null>(null);
  const [shelfJobs, setShelfJobs] = useState<ImportJob[] | null>(null);

  const trackJobs = useCallback((jobs: ImportJob[]) => setShelfJobs(jobs), []);
  const importedIds = useMemo(
    () => (shelfJobs ? importedResourceIds(shelfJobs) : new Set<string>()),
    [shelfJobs],
  );
  const waitingJobs = useMemo(
    () => new Map((shelfJobs ?? []).filter(importInProgress).map((job) => [job.resource_id, job] as const)),
    [shelfJobs],
  );
  const importNotice = useMemo(() => {
    if (!receipt) return null;
    const job = (shelfJobs ?? []).find((item) => item.resource_id === receipt.resourceId);
    return importReceiptFor(job, receipt.title);
  }, [receipt, shelfJobs]);

  // 点「导入」= 用户确认对内容有合法使用权；小书当场入库，大书由书架轮询进度
  const importResource = useCallback(async (resourceId: string, title = "") => {
    setImportingId(resourceId);
    setImportError(null);
    setReceipt(null);
    // 请求一发出就让书架开始刷新：服务端在请求里最多等 20 秒，这期间书架上那本书
    // 已经带着字节进度在动——不能只让按钮停在「导入中…」（稍后再刷一次防建任务的竞态）
    setRevision((value) => value + 1);
    const again = window.setTimeout(() => setRevision((value) => value + 1), 1500);
    try {
      const job = await api.learning.createImport(resourceId);
      setReceipt({ resourceId: job.resource_id, title: title || job.title });
    } catch (cause) {
      setImportError(cause instanceof ApiError ? cause.message : "导入失败");
    } finally {
      window.clearTimeout(again);
      setRevision((value) => value + 1);
      setImportingId(null);
    }
  }, []);

  return (
    <>
      <div data-animate="block">
        <CatalogSection
          onImport={importResource}
          importingId={importingId}
          importError={importError}
          importedIds={importedIds}
          waiting={waitingJobs}
          importNotice={importNotice}
        />
      </div>
      <div data-animate="block">
        <Bookshelf revision={revision} onRetryImport={importResource} onJobs={trackJobs} />
      </div>
    </>
  );
}
