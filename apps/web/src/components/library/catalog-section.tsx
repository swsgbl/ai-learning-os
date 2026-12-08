"use client";

// M18-002 找教材（审计升级包 UX「找课程/教材」入口）：ChinaTextbook 目录。
// 2026-12：点「导入」= 让服务器把这本书存进自己的库（共享镜像缓存），
// 之后下载到本机不依赖来源站点；「来源」外链保留（许可状态如实展示）。
import { useCallback, useEffect, useState } from "react";
import { ExternalLink, Search } from "lucide-react";
import { api, ApiError } from "@/lib/api";
import {
  catalogEdition,
  importProgressFraction,
  importProgressText,
  type ShelvedJobLike,
} from "@/lib/textbook-import";
import type { CatalogResource } from "@/lib/types";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";

const PERMISSION_LABELS: Record<string, string> = {
  metadata_only: "许可未逐册核验",
  user_private: "私有导入",
  approved_shared: "已授权共享",
  review_required: "许可审核中",
  blocked: "已阻断",
  unknown: "许可未知",
};

export function CatalogSection({
  onImport,
  importingId = null,
  importError = null,
  importedIds,
  waiting,
  importNotice = null,
}: {
  /** 点「导入」：服务器把书存进库，书架开始显示入库进度 */
  onImport?: (resourceId: string, title: string) => Promise<void>;
  importingId?: string | null;
  importError?: string | null;
  /** 已在「我的教材」里的书：不再给「导入」，如实标出来 */
  importedIds?: ReadonlySet<string>;
  /** 正在服务器入库的书（目录条目 id → 任务）：进度就地显示在这一行 */
  waiting?: ReadonlyMap<string, ShelvedJobLike>;
  /** 点「导入」后的回执（书还在入库 / 已入库） */
  importNotice?: string | null;
}) {
  const [query, setQuery] = useState("");
  const [submitted, setSubmitted] = useState("");
  const [results, setResults] = useState<CatalogResource[] | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const search = useCallback((q: string) => {
    if (!q.trim()) return;
    setLoading(true);
    setError(null);
    api
      .catalogSearch({ q: q.trim(), limit: 30 })
      .then((rows) => {
        setResults(rows);
        setSubmitted(q.trim());
      })
      .catch((cause) => setError(cause instanceof ApiError ? cause.message : "目录搜索失败"))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    // 首次默认展示一部分大学数学（有内容感，不空白）
    search("数学");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <Card className="p-4">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-sm font-medium">找教材（ChinaTextbook 目录）</p>
          <p className="mt-1 text-xs text-muted">
            中小学到大学教材目录检索。点「导入」即表示你确认对内容有合法使用权：服务器先把书存进自己的库，
            之后下载到本机不依赖来源站点。
          </p>
        </div>
      </div>
      <form
        className="mt-3 flex gap-2"
        onSubmit={(event) => {
          event.preventDefault();
          search(query);
        }}
      >
        <Input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder="搜索书名，如：高等数学、七年级、一年级数学"
          aria-label="搜索教材目录"
          className="max-w-md"
        />
        <Button type="submit" size="sm" variant="outline" disabled={loading || !query.trim()}>
          <Search className="size-4" aria-hidden="true" />
          {loading ? "搜索中…" : "搜索"}
        </Button>
      </form>
      {error && <p className="mt-2 text-sm text-destructive">{error}</p>}
      {importError && (
        <p className="mt-2 text-sm text-destructive" role="alert">
          {importError}
        </p>
      )}
      {importNotice && (
        <p className="mt-2 text-xs text-muted" role="status" aria-live="polite">
          {importNotice}
        </p>
      )}
      {results !== null && (
        <>
          <p className="mt-3 text-xs text-muted">
            {submitted ? `「${submitted}」` : ""}命中 {results.length} 条
            {results.length >= 30 ? "（前 30）" : ""}
          </p>
          <ul className="mt-2 max-h-80 space-y-1.5 overflow-y-auto pr-1 text-sm">
            {results.map((resource) => {
              const inProgress = waiting?.get(resource.id);
              const fraction = inProgress ? importProgressFraction(inProgress) : null;
              return (
                <li
                  key={resource.id}
                  className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2 rounded border px-3 py-2"
                >
                  {/*
                    手机宽度的浏览器上（生产实测，390 px）：右边的标签 + 按钮 + 来源放不下时整组换到下一行，
                    书名 / 版本 / 学段占满整行。之前文字区被挤到 64 px，只剩「义务教…」「人教版-人…」，
                    顾客读不到版本名——而这一行正是用来区分同名教材的。
                  */}
                  <div className="min-w-0 grow basis-56">
                    <p className="truncate font-medium">{resource.title}</p>
                    {/* 同名的教材有七八个版本：版本-出版社单独一行、加粗——用户靠它挑出自己学校用的那本。
                        这一行不截断，放不下就换行 */}
                    {catalogEdition(resource.source_path) && (
                      <p className="mt-0.5 text-xs font-medium break-words">
                        {catalogEdition(resource.source_path)}
                      </p>
                    )}
                    <p className="mt-0.5 truncate text-xs text-muted">
                      {[resource.education_stage, resource.subject, resource.grade, resource.volume]
                        .filter(Boolean)
                        .join(" · ") || "未分类"}
                      {resource.parts_count > 0 && ` · ${resource.parts_count} 分片`}
                      {" · "}
                      {resource.provider}
                    </p>
                    {/* 用户点的就是这一行：入库进度就地显示（文字每次轮询都变，不走 aria-live） */}
                    {inProgress && (
                      <>
                        <p className="mt-1 text-xs text-muted">{importProgressText(inProgress)}</p>
                        {fraction !== null && (
                          <Progress
                            value={fraction * 100}
                            className="mt-1 h-1.5 max-w-xs"
                            aria-label="服务器入库进度"
                          />
                        )}
                      </>
                    )}
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    <Badge tone="mute">
                      {PERMISSION_LABELS[resource.permission_status] ?? resource.permission_status}
                    </Badge>
                    {inProgress ? (
                      <span className="text-xs text-muted">服务器入库中</span>
                    ) : importedIds?.has(resource.id) ? (
                      <span className="text-xs text-muted">已在我的教材</span>
                    ) : (
                      onImport && (
                        <Button
                          size="sm"
                          variant="outline"
                          disabled={importingId !== null}
                          onClick={() => void onImport(resource.id, resource.title)}
                        >
                          {importingId === resource.id ? "导入中…" : "导入"}
                        </Button>
                      )
                    )}
                    <a
                      href={resource.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-xs text-muted hover:text-ink"
                    >
                      <ExternalLink className="size-3" aria-hidden="true" />
                      来源
                    </a>
                  </div>
                </li>
              );
            })}
            {results.length === 0 && (
              <li className="py-6 text-center text-xs text-muted">
                无命中——换关键词，或等待管理员同步最新目录快照
              </li>
            )}
          </ul>
        </>
      )}
    </Card>
  );
}
