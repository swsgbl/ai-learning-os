import type { MistakeStatusFilter } from "./types";

// 错题本（/mistakes）的纯函数：筛选条件 ↔ 地址栏、展示文案、下载文件名。
// 不碰 React、不发请求——页面组件与测试共用同一套规则。

export type MistakeBookParams = {
  status?: MistakeStatusFilter;
  knowledge?: string;
};

/** 地址栏解析出的完整筛选条件：status 一定有值 */
export type MistakeBookFilters = {
  status: MistakeStatusFilter;
  knowledge?: string;
};

export type MistakeExportFormat = "csv" | "anki";

export const MISTAKE_STATUS_FILTERS = ["active", "open", "reviewing", "mastered", "all"] as const;

/** 每种筛选口径的一句话说明（下拉框选项与空状态共用） */
export const MISTAKE_STATUS_META: Record<MistakeStatusFilter, { label: string; detail: string }> = {
  active: { label: "还没掌握", detail: "待订正与复习中的错题" },
  open: { label: "待订正", detail: "最后一次作答是错的" },
  reviewing: { label: "复习中", detail: "错过，之后答对过" },
  mastered: { label: "已掌握", detail: "复习间隔已拉到 21 天以上" },
  all: { label: "全部", detail: "答错过的每一道题" },
};

export function isMistakeStatusFilter(value: string | null | undefined): value is MistakeStatusFilter {
  return (MISTAKE_STATUS_FILTERS as readonly string[]).includes(value ?? "");
}

/** 地址栏参数 → 筛选条件。非法值回落到缺省而不是报错：地址栏可以被手改。 */
export function parseMistakeFilters(params: { get(name: string): string | null }): MistakeBookFilters {
  const status = params.get("status");
  const knowledge = params.get("knowledge")?.trim();
  return {
    status: isMistakeStatusFilter(status) ? status : "active",
    knowledge: knowledge || undefined,
  };
}

/** 筛选条件 → 查询串（不含前导 ?）；全为缺省时是空串 */
export function mistakeBookQuery(params: MistakeBookParams): string {
  const search = new URLSearchParams();
  if (params.status && params.status !== "active") search.set("status", params.status);
  if (params.knowledge) search.set("knowledge", params.knowledge);
  return search.toString();
}

/** 筛选条件 → /mistakes 的站内地址（相对路径：Link / router 自动带 basePath） */
export function mistakeBookHref(params: MistakeBookParams): string {
  const query = mistakeBookQuery(params);
  return query ? `/mistakes?${query}` : "/mistakes";
}

const reviewTime = new Intl.DateTimeFormat("zh-CN", {
  month: "long", // 「12月7日」；numeric 在部分引擎下输出「12/7」
  day: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23", // 不用 hour12: false——部分引擎会把它解析成 h24，零点显示成 24
});
const wrongDate = new Intl.DateTimeFormat("zh-CN", { year: "numeric", month: "numeric", day: "numeric" });

function formatWith(formatter: Intl.DateTimeFormat, iso: string): string {
  const date = new Date(iso);
  return Number.isNaN(date.getTime()) ? iso : formatter.format(date);
}

/** 下次复习的时刻（按浏览器本地时区）；非法时间原样显示，不编一个日期 */
export function formatReviewTime(iso: string): string {
  return formatWith(reviewTime, iso);
}

/** 最近答错的日期（按浏览器本地时区） */
export function formatWrongDate(iso: string): string {
  return formatWith(wrongDate, iso);
}

/** Content-Disposition 里的文件名；没有或头不可读（跨源未暴露）→ null */
export function filenameFromDisposition(value: string | null): string | null {
  return /filename="([^"]+)"/i.exec(value ?? "")?.[1] ?? null;
}

const SAFE_FILENAME = /^[a-z0-9][a-z0-9._-]*\.(csv|txt)$/i;

/** 下载用的文件名：服务端给的（须是安全字符）优先，否则按格式与日期生成 */
export function exportFilename(
  disposition: string | null,
  format: MistakeExportFormat,
  now: Date = new Date(),
): string {
  const fromHeader = filenameFromDisposition(disposition);
  if (fromHeader && SAFE_FILENAME.test(fromHeader)) return fromHeader;
  const stamp = [now.getFullYear(), now.getMonth() + 1, now.getDate()]
    .map((part, index) => (index === 0 ? String(part) : String(part).padStart(2, "0")))
    .join("");
  return `mistake-book-${stamp}.${format === "csv" ? "csv" : "txt"}`;
}

/** 触发浏览器下载；object URL 在浏览器取用之后释放 */
export function downloadBlob(blob: Blob, filename: string): void {
  if (typeof document === "undefined" || typeof URL === "undefined") return;
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.rel = "noopener";
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

/** 下拉框里各状态选项的文案（带上数量）；还没拿到数据时只显示名称 */
export function statusOptions(counts: { open: number; reviewing: number; mastered: number; total: number } | null) {
  const countOf = (status: MistakeStatusFilter): number | null =>
    counts
      ? status === "active"
        ? counts.open + counts.reviewing
        : status === "all"
          ? counts.total
          : counts[status]
      : null;
  return MISTAKE_STATUS_FILTERS.map((status) => ({
    status,
    label: `${MISTAKE_STATUS_META[status].label}${counts ? `（${countOf(status)}）` : ""}`,
  }));
}
