// 错题本（/mistakes）的纯函数与源码级契约。
// 页面是 client leaf（下载 / 打印 / 路由依赖浏览器），与 /download 页同思路：
// 能脱离 DOM 验证的规则放纯函数里测，交互与语义用文本契约钉住。
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

import {
  MISTAKE_STATUS_FILTERS,
  MISTAKE_STATUS_META,
  exportFilename,
  filenameFromDisposition,
  formatReviewTime,
  formatWrongDate,
  isMistakeStatusFilter,
  mistakeBookHref,
  mistakeBookQuery,
  parseMistakeFilters,
  statusOptions,
} from "./mistake-book";

const VIEW_SOURCE = readFileSync(join(__dirname, "../components/mistakes/mistake-book.tsx"), "utf8");
const PAGE_SOURCE = readFileSync(join(__dirname, "../app/mistakes/page.tsx"), "utf8");
const SHELL_SOURCE = readFileSync(join(__dirname, "../components/app-shell.tsx"), "utf8");
const API_SOURCE = readFileSync(join(__dirname, "api.ts"), "utf8");
const CSS_SOURCE = readFileSync(join(__dirname, "../app/globals.css"), "utf8");

const params = (query: string) => new URLSearchParams(query);

describe("筛选条件 ↔ 地址栏", () => {
  it("缺省是「还没掌握」+ 全部知识点，地址不带查询串", () => {
    expect(parseMistakeFilters(params(""))).toEqual({ status: "active", knowledge: undefined });
    expect(mistakeBookHref(parseMistakeFilters(params("")))).toBe("/mistakes");
    expect(mistakeBookQuery({})).toBe("");
  });

  it("地址栏里的状态与知识点原样解析，知识点去空白", () => {
    expect(parseMistakeFilters(params("status=mastered&knowledge=%E5%AF%BC%E6%95%B0"))).toEqual({
      status: "mastered",
      knowledge: "导数",
    });
    expect(parseMistakeFilters(params("knowledge=+%E5%88%87%E7%BA%BF+")).knowledge).toBe("切线");
    expect(parseMistakeFilters(params("knowledge=%20%20")).knowledge).toBeUndefined();
  });

  it("手改地址栏出现的非法状态回落到缺省，而不是报错", () => {
    expect(parseMistakeFilters(params("status=done")).status).toBe("active");
    expect(parseMistakeFilters(params("status=all")).status).toBe("all");
    for (const value of ["", "OPEN", "open ", "activ"]) {
      expect(isMistakeStatusFilter(value)).toBe(false);
    }
    for (const value of MISTAKE_STATUS_FILTERS) {
      expect(isMistakeStatusFilter(value)).toBe(true);
    }
  });

  it("地址生成与解析互逆；active 不写进地址", () => {
    const href = mistakeBookHref({ status: "reviewing", knowledge: "导数" });
    expect(href).toBe("/mistakes?status=reviewing&knowledge=%E5%AF%BC%E6%95%B0");
    expect(parseMistakeFilters(new URL(href, "https://example.test").searchParams)).toEqual({
      status: "reviewing",
      knowledge: "导数",
    });
    expect(mistakeBookHref({ status: "active", knowledge: "导数" })).toBe("/mistakes?knowledge=%E5%AF%BC%E6%95%B0");
  });

  it("每种筛选口径都有名称与说明", () => {
    for (const status of MISTAKE_STATUS_FILTERS) {
      expect(MISTAKE_STATUS_META[status].label).not.toHaveLength(0);
      expect(MISTAKE_STATUS_META[status].detail).not.toHaveLength(0);
    }
  });
});

describe("展示文案", () => {
  it("状态选项带全量数量：active = 待订正 + 复习中，all = 总数；没数据时只有名称", () => {
    const counts = { open: 3, reviewing: 5, mastered: 12, total: 20 };
    expect(statusOptions(counts)).toEqual([
      { status: "active", label: "还没掌握（8）" },
      { status: "open", label: "待订正（3）" },
      { status: "reviewing", label: "复习中（5）" },
      { status: "mastered", label: "已掌握（12）" },
      { status: "all", label: "全部（20）" },
    ]);
    expect(statusOptions(null).map((option) => option.label)).toEqual(["还没掌握", "待订正", "复习中", "已掌握", "全部"]);
  });

  it("时间按浏览器本地时区格式化；非法时间原样显示", () => {
    const local = new Date(2026, 11, 7, 14, 5);
    expect(formatReviewTime(local.toISOString())).toBe("12月7日 14:05");
    expect(formatWrongDate(local.toISOString())).toBe("2026/12/7");
    expect(formatReviewTime("不是时间")).toBe("不是时间");
    expect(formatWrongDate("")).toBe("");
  });
});

describe("导出文件名", () => {
  it("优先用服务端 Content-Disposition 里的名字", () => {
    expect(filenameFromDisposition('attachment; filename="mistake-book-20261206.csv"')).toBe(
      "mistake-book-20261206.csv",
    );
    expect(filenameFromDisposition(null)).toBeNull();
    expect(filenameFromDisposition("attachment")).toBeNull();
    expect(exportFilename('attachment; filename="mistake-book-20261206.txt"', "anki")).toBe(
      "mistake-book-20261206.txt",
    );
  });

  it("头里没有或不可信（路径分隔符 / 非 ASCII / 扩展名不符）时自己生成", () => {
    expect(exportFilename(null, "csv", new Date(2026, 11, 6))).toBe("mistake-book-20261206.csv");
    expect(exportFilename(null, "anki", new Date(2026, 0, 3))).toBe("mistake-book-20260103.txt");
    expect(exportFilename('attachment; filename="../etc/passwd.csv"', "csv", new Date(2026, 11, 6))).toBe(
      "mistake-book-20261206.csv",
    );
    expect(exportFilename('attachment; filename="错题本.csv"', "csv", new Date(2026, 11, 6))).toBe(
      "mistake-book-20261206.csv",
    );
    expect(exportFilename('attachment; filename="a.exe"', "csv", new Date(2026, 11, 6))).toBe(
      "mistake-book-20261206.csv",
    );
  });
});

describe("/mistakes 页面契约", () => {
  it("路由是薄层：Suspense 包着 client leaf（useSearchParams 需要）", () => {
    expect(PAGE_SOURCE).toContain("<Suspense>");
    expect(PAGE_SOURCE).toContain("<MistakeBookView />");
  });

  it("答案与解析用原生 <details>/<summary>：可被页内查找命中，summary 是第一个子元素", () => {
    expect(VIEW_SOURCE).toMatch(/<details className="mt-3">\s*<summary/);
    expect(VIEW_SOURCE).not.toMatch(/display:\s*none|hidden=\{!/);
    // summary 里不放链接或按钮（会破坏焦点与读屏播报）
    const summary = /<summary[^>]*>([\s\S]*?)<\/summary>/.exec(VIEW_SOURCE)?.[1] ?? "";
    expect(summary).not.toMatch(/<Link|<Button|<a /);
  });

  it("筛选是 <search> 地标里的原生表单控件；筛选变化走地址栏", () => {
    expect(VIEW_SOURCE).toContain("<search aria-label=\"错题筛选\"");
    expect(VIEW_SOURCE).toMatch(/<select[\s\S]*?value=\{status\}/);
    expect(VIEW_SOURCE).toMatch(/<select[\s\S]*?value=\{knowledge \?\? ""\}/);
    expect(VIEW_SOURCE).toContain("router.replace(mistakeBookHref(next)");
  });

  it("认证未定时不发受保护请求；未登录如实提示", () => {
    expect(VIEW_SOURCE).toContain("probeAuth(API_BASE)");
    expect(VIEW_SOURCE).toContain('auth?.mode === "disabled" || auth?.mode === "authenticated"');
    expect(VIEW_SOURCE).toContain("请先登录");
  });

  it("到期与否用服务端的 overdue_ratio，状态同时有文字（不只靠颜色）", () => {
    expect(VIEW_SOURCE).toContain("item.overdue_ratio >= 1");
    expect(VIEW_SOURCE).toContain("<Badge tone=\"bad\">已到期</Badge>");
    expect(VIEW_SOURCE).toContain("MISTAKE_STATUS_META[item.status].label");
  });

  it("打印前展开全部折叠、打印后恢复；导出失败有 role=alert", () => {
    expect(VIEW_SOURCE).toContain('addEventListener("beforeprint", expandAll)');
    expect(VIEW_SOURCE).toContain('addEventListener("afterprint", restore)');
    expect(VIEW_SOURCE).toContain("details.open = true");
    expect(VIEW_SOURCE).toContain('querySelectorAll<HTMLDetailsElement>("details:not([open])")');
    expect(VIEW_SOURCE).toContain('<p role="alert"');
  });

  it("导航有入口（M15-021 教训：页面存在但没有入口等于不可见），打印时不打印导航", () => {
    expect(SHELL_SOURCE).toContain('{ href: "/mistakes", label: "错题本"');
    expect(SHELL_SOURCE.match(/print:hidden/g)?.length ?? 0).toBeGreaterThanOrEqual(2);
  });

  it("底栏在文档流里 sticky 贴底，不叠在内容上（两行底栏 113px 曾盖住最后一张卡的底边 17px）", () => {
    const nav = /<nav\s[^>]*aria-label="底部导航"[^>]*className="([^"]*)"/.exec(SHELL_SOURCE)?.[1] ?? "";
    expect(nav).toMatch(/(^|\s)sticky bottom-0(\s|$)/);
    expect(nav).not.toMatch(/(^|\s)fixed(\s|$)/);
    expect(SHELL_SOURCE).toContain('className="flex min-h-dvh flex-col');
    expect(SHELL_SOURCE).toMatch(/<main className=\{cn\("[^"]*flex-1/);
    expect(SHELL_SOURCE).not.toContain("pb-24");
    // 焦点 / 锚点 / scrollIntoView 落在底栏上方：底栏高度量出来写进 scroll-padding（不写死）
    expect(SHELL_SOURCE).toContain('"scroll-padding-bottom"');
    expect(SHELL_SOURCE).toContain('"scroll-padding-top"');
    expect(SHELL_SOURCE).toContain("new ResizeObserver(sync)");
    expect(SHELL_SOURCE).toContain("ref={bottomNavRef}");
  });

  it("桌面导航与底部导航在同一个断点（lg）切换；导航文案不折行（768–1023 宽曾逐字竖排）", () => {
    const desktop = /<nav aria-label="主导航" className="([^"]*)"/.exec(SHELL_SOURCE)?.[1] ?? "";
    const bottom = /<nav\s[^>]*aria-label="底部导航"[^>]*className="([^"]*)"/.exec(SHELL_SOURCE)?.[1] ?? "";
    expect(desktop.split(/\s+/)).toEqual(expect.arrayContaining(["lg:flex", "min-w-0", "overflow-x-auto"]));
    expect(desktop).not.toMatch(/(^|\s)md:flex(\s|$)/);
    expect(bottom.split(/\s+/)).toContain("lg:hidden");
    expect(bottom).not.toMatch(/(^|\s)md:hidden(\s|$)/);
    expect(SHELL_SOURCE).toMatch(/shrink-0 whitespace-nowrap rounded-lg px-2 py-2 text-sm/);
  });

  it("顶部内容区最宽 1024px：管理员 10 项 + 徽章也放得下（导航项内边距 8px、用户名徽章上限 80px）", () => {
    // 数值来源：2026-12-06 真浏览器实测——px-3 内边距时 10 项超出 30px，大屏上「设置」也被裁掉
    expect(SHELL_SOURCE).toContain('className="max-w-20 truncate rounded-md bg-surface-2 px-2 py-1 text-ink" title={state.username}');
    expect(SHELL_SOURCE).toMatch(/absolute inset-x-2 -bottom-px h-0\.5 origin-left/);
  });

  it("打印样式让关闭的 <details> 也进打印页", () => {
    expect(CSS_SOURCE).toContain("[data-mistake-list] details::details-content");
    expect(CSS_SOURCE).toContain("details:not([open]) > :not(summary)");
    expect(VIEW_SOURCE).toContain("<section data-mistake-list");
  });

  it("接口层：导出走带登录态的 requestBlob，与 request 同一套 401 跳转与错误文案", () => {
    expect(API_SOURCE).toContain("async function requestBlob(");
    expect(API_SOURCE).toMatch(/requestBlob\(`\/api\/v1\/student\/mistake-book\/export\?format=\$\{format\}/);
    expect(API_SOURCE).toMatch(/request<MistakeBook>\(`\/api\/v1\/student\/mistake-book\$\{query \? `\?\$\{query\}` : ""\}`\)/);
  });
});
