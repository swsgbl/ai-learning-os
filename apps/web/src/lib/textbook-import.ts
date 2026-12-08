// 教材导入的展示规则（纯函数，组件只投影）。
// 2026-12：导入 = 服务端把书下载进共享缓存（后台进行、逐片上报进度），
// 就绪后用户再「下载到本机」。这里只负责状态文案、进度、文件名与目录条目的分类说明。

export type ImportJobLike = {
  status: string;
  parts_fetched?: number;
  parts_total?: number;
  error?: string;
  bytes_fetched?: number | null;
  bytes_total?: number | null;
};

export const IMPORT_STATUS_LABELS: Record<string, string> = {
  queued: "排队中",
  downloading: "服务器入库中",
  assembled: "已拼接",
  ready: "已入库",
  incomplete_parts: "源文件缺片",
  failed: "入库失败",
};

/** 还在等服务端把书下载进共享缓存 */
export function importInProgress(job: ImportJobLike): boolean {
  return job.status === "queued" || job.status === "downloading";
}

/** 失败终态：可以再点一次「导入」重新排队 */
export function importFailed(job: ImportJobLike): boolean {
  return job.status === "failed" || job.status === "incomplete_parts";
}

/** 书架上一本书（目录条目 id 用来对上搜索结果） */
export type ShelvedJobLike = ImportJobLike & { resource_id: string };

/** 已在「我的教材」里的目录条目（失败的不算——还能重新导入） */
export function importedResourceIds(jobs: readonly ShelvedJobLike[]): Set<string> {
  return new Set(jobs.filter((job) => !importFailed(job)).map((job) => job.resource_id));
}

/** 点「导入」后的回执（书还在入库 / 已入库），如实说书现在在哪 */
export function importReceipt(job: ImportJobLike, title: string): string {
  const name = title.trim() || "这本书";
  return importInProgress(job)
    ? `「${name}」正在服务器入库——进度见本行与下方「我的教材」`
    : `「${name}」已入库——在下方「我的教材」里「下载到本机」`;
}

/**
 * 回执跟着书架上那本书的最新状态走：入库中 → 已入库 / 失败原因。
 * 不能停在请求返回那一刻的「正在入库」——书入库之后那句话就过时了。
 */
export function importReceiptFor(job: ImportJobLike | null | undefined, title: string): string {
  if (job && importFailed(job)) return importFailureText(job) ?? "入库失败";
  return importReceipt(job ?? { status: "queued" }, title);
}

const megabytes = (bytes: number): string => (bytes / 1048576).toFixed(1);

/** 进行中的进度文案；不在进行中返回 null。服务端给了字节进度就说「已下载 / 共多少」——大书单片也看得见在涨 */
export function importProgressText(job: ImportJobLike): string | null {
  if (!importInProgress(job)) return null;
  const label = IMPORT_STATUS_LABELS[job.status] ?? job.status;
  const total = job.parts_total ?? 0;
  const parts = total > 0 ? `${job.parts_fetched ?? 0}/${total} 片` : "";
  const bytes = job.bytes_fetched;
  if (bytes == null) return parts ? `${label} ${parts}` : `${label}…`;
  const suffix = parts ? `（${parts}）` : "";
  const bytesTotal = job.bytes_total;
  return bytesTotal && bytesTotal > 0
    ? `服务器入库中 ${megabytes(bytes)} / ${megabytes(bytesTotal)} MB${suffix}`
    : `服务器入库中 已下载 ${megabytes(bytes)} MB${suffix}`;
}

/**
 * 进度条比例（0–1）：有字节进度按字节算，否则按片。总数未知返回 null（不硬画一个 0%）；
 * 入库中最多到 0.95——「共多少」可能还没算全，就绪了才算下完。
 */
export function importProgressFraction(job: ImportJobLike): number | null {
  if (!importInProgress(job)) return null;
  if (job.bytes_fetched != null && job.bytes_total != null && job.bytes_total > 0) {
    return Math.min(0.95, job.bytes_fetched / job.bytes_total);
  }
  const total = job.parts_total ?? 0;
  if (total <= 0 || job.bytes_fetched != null) return null;
  return Math.min(0.95, (job.parts_fetched ?? 0) / total);
}

/** 失败原因（给用户看的一行）；不是失败态返回 null */
export function importFailureText(job: ImportJobLike): string | null {
  if (!importFailed(job)) return null;
  const reason = (job.error ?? "").trim();
  return reason ? `${IMPORT_STATUS_LABELS[job.status] ?? job.status}：${reason.slice(0, 120)}` : `${IMPORT_STATUS_LABELS[job.status] ?? job.status}——可以再点一次「导入」重试`;
}

/**
 * 下载到本机的文件名：服务端 Content-Disposition 里的 filename*（UTF-8）优先，
 * 其次 title；去掉路径分隔符与引号/控制字符，统一以 .pdf 结尾。
 */
export function pdfFilename(disposition: string | null | undefined, title: string): string {
  const encoded = /filename\*=UTF-8''([^;]+)/i.exec(disposition ?? "")?.[1];
  let name = "";
  if (encoded) {
    try {
      name = decodeURIComponent(encoded);
    } catch {
      name = "";
    }
  }
  if (!name) name = title.trim();
  const cleaned = name.replace(/[\\/:*?"<>|\u0000-\u001f]/g, "").trim();
  const base = (cleaned || "textbook").replace(/\.pdf$/i, "").slice(0, 80);
  return `${base}.pdf`;
}

/**
 * 来源路径里「版本-出版社」那一段（目录形如 学段/学科/人教版-人民教育出版社/年级/书名）。
 * 同名的教材有七八个版本，书名和学段学科年级全都一样，只有这一段能告诉用户是哪一版。
 * 第三段里没有「版」就不猜（中考真题集那几条的第三段不是出版社）。
 */
export function catalogEdition(sourcePath: string): string | null {
  const segment = sourcePath.split("/")[2]?.trim() ?? "";
  return segment.includes("版") ? segment : null;
}
