// 教材导入展示规则的纯函数契约（与 App 端 TextbookViewModel 的文案同口径）。
import { describe, expect, it } from "vitest";

import {
  IMPORT_STATUS_LABELS,
  catalogEdition,
  importFailed,
  importFailureText,
  importInProgress,
  importProgressText,
  importProgressFraction,
  importReceipt,
  importReceiptFor,
  importedResourceIds,
  pdfFilename,
} from "./textbook-import";

describe("catalogEdition", () => {
  it("同名教材靠来源路径里的「版本-出版社」区分", () => {
    expect(catalogEdition("初中/生物学/人教版-人民教育出版社/八年级/义务教育教科书·生物学八年级上册.pdf")).toBe(
      "人教版-人民教育出版社",
    );
    expect(
      catalogEdition("初中/生物学/北师大版-北京师范大学出版社/八年级/书.pdf_merge_folder/书.pdf.1"),
    ).toBe("北师大版-北京师范大学出版社"); // 分片书多一层目录，取的仍是第三段
    expect(catalogEdition("小学/数学/苏教版/一年级/书.pdf")).toBe("苏教版"); // 有的只有版本、没有出版社
  });

  it("第三段不是出版社（中考真题集）或路径太短时不猜", () => {
    expect(catalogEdition("初中数学/中考真题/2018南京市中考数学试题及解析/卷子.pdf")).toBeNull();
    expect(catalogEdition("书.pdf")).toBeNull();
    expect(catalogEdition("")).toBeNull();
  });
});

describe("importedResourceIds / importReceipt", () => {
  it("书架上没失败的书才算已导入——失败的还能重新导入", () => {
    const ids = importedResourceIds([
      { resource_id: "rr_ready", status: "ready" },
      { resource_id: "rr_downloading", status: "downloading" },
      { resource_id: "rr_failed", status: "incomplete_parts" },
    ]);
    expect(ids.has("rr_ready")).toBe(true);
    expect(ids.has("rr_downloading")).toBe(true);
    expect(ids.has("rr_failed")).toBe(false);
  });

  it("回执如实说书现在在哪：入库中 / 已入库", () => {
    expect(importReceipt({ status: "downloading", parts_fetched: 1 }, "生物学八年级上册")).toBe(
      "「生物学八年级上册」正在服务器入库——进度见本行与下方「我的教材」",
    );
    expect(importReceipt({ status: "ready" }, "生物学八年级上册")).toBe(
      "「生物学八年级上册」已入库——在下方「我的教材」里「下载到本机」",
    );
    expect(importReceipt({ status: "ready" }, "  ")).toBe(
      "「这本书」已入库——在下方「我的教材」里「下载到本机」",
    );
  });
});

describe("importReceiptFor", () => {
  it("回执跟着书架上那本书的最新状态走，不停在过去某一刻的「正在入库」", () => {
    // 请求还没返回：书架上暂时没有这本书，也按「入库中」说
    expect(importReceiptFor(undefined, "生物学八年级上册")).toBe(
      "「生物学八年级上册」正在服务器入库——进度见本行与下方「我的教材」",
    );
    expect(importReceiptFor({ status: "downloading", parts_fetched: 1 }, "生物学八年级上册")).toBe(
      "「生物学八年级上册」正在服务器入库——进度见本行与下方「我的教材」",
    );
    expect(importReceiptFor({ status: "ready" }, "生物学八年级上册")).toBe(
      "「生物学八年级上册」已入库——在下方「我的教材」里「下载到本机」",
    );
    expect(importReceiptFor({ status: "failed", error: "分片 b.pdf.1 下载失败" }, "生物学八年级上册")).toBe(
      "入库失败：分片 b.pdf.1 下载失败",
    );
  });
});

describe("importProgressText", () => {
  it("进行中给出「已下载/总分片」", () => {
    expect(importProgressText({ status: "downloading", parts_fetched: 3, parts_total: 12 })).toBe(
      "服务器入库中 3/12 片",
    );
  });

  it("刚排队（总数未知）只说在入库", () => {
    expect(importProgressText({ status: "queued" })).toBe("排队中…");
  });

  it("不在进行中没有进度文案", () => {
    expect(importProgressText({ status: "ready", parts_fetched: 2, parts_total: 2 })).toBeNull();
    expect(importProgressText({ status: "failed" })).toBeNull();
  });

  it("服务端给了字节进度：说「已下载 / 共多少」——大书单片也看得见在涨", () => {
    expect(
      importProgressText({
        status: "downloading",
        parts_fetched: 1,
        parts_total: 2,
        bytes_fetched: 12_884_901,
        bytes_total: 49_449_750,
      }),
    ).toBe("服务器入库中 12.3 / 47.2 MB（1/2 片）");
    expect(
      importProgressText({ status: "downloading", parts_fetched: 0, parts_total: 1, bytes_fetched: 12_884_901 }),
    ).toBe("服务器入库中 已下载 12.3 MB（0/1 片）"); // 共多少还不知道
  });
});

describe("importProgressFraction", () => {
  it("有字节进度按字节算，封顶 95%（就绪了才算下完）", () => {
    expect(importProgressFraction({ status: "downloading", bytes_fetched: 25, bytes_total: 100 })).toBe(0.25);
    expect(importProgressFraction({ status: "downloading", bytes_fetched: 100, bytes_total: 100 })).toBe(0.95);
  });

  it("没有字节进度按片算；总数未知或不进行中就不画（null）", () => {
    expect(importProgressFraction({ status: "downloading", parts_fetched: 1, parts_total: 4 })).toBe(0.25);
    expect(importProgressFraction({ status: "downloading" })).toBeNull();
    expect(importProgressFraction({ status: "downloading", bytes_fetched: 25 })).toBeNull();
    expect(importProgressFraction({ status: "ready", parts_fetched: 2, parts_total: 2 })).toBeNull();
  });
});

describe("importInProgress / importFailed", () => {
  it("只有排队与入库中算进行中；失败与缺片算失败", () => {
    expect(importInProgress({ status: "queued" })).toBe(true);
    expect(importInProgress({ status: "downloading" })).toBe(true);
    expect(importInProgress({ status: "ready" })).toBe(false);
    expect(importFailed({ status: "failed" })).toBe(true);
    expect(importFailed({ status: "incomplete_parts" })).toBe(true);
    expect(importFailed({ status: "ready" })).toBe(false);
  });
});

describe("importFailureText", () => {
  it("带原因时如实给出状态与原因", () => {
    expect(importFailureText({ status: "failed", error: "分片 b.pdf.1 下载失败" })).toBe(
      "入库失败：分片 b.pdf.1 下载失败",
    );
  });

  it("没有原因时提示可以重试", () => {
    expect(importFailureText({ status: "incomplete_parts", error: "  " })).toBe(
      "源文件缺片——可以再点一次「导入」重试",
    );
  });

  it("不是失败态没有失败文案", () => {
    expect(importFailureText({ status: "ready" })).toBeNull();
  });

  it("状态说法齐全", () => {
    expect(Object.keys(IMPORT_STATUS_LABELS).sort()).toEqual(
      ["assembled", "downloading", "failed", "incomplete_parts", "queued", "ready"],
    );
  });
});

describe("pdfFilename", () => {
  it("服务端给了 UTF-8 文件名就用它", () => {
    expect(
      pdfFilename("inline; filename=\"textbook.pdf\"; filename*=UTF-8''%E4%B9%A6.pdf", "书"),
    ).toBe("书.pdf");
  });

  it("没有响应头时用书名并补上 .pdf", () => {
    expect(pdfFilename(null, "一年级数学上册.pdf")).toBe("一年级数学上册.pdf");
    expect(pdfFilename(undefined, " 高等数学 ")).toBe("高等数学.pdf");
  });

  it("响应头编码损坏时退回书名", () => {
    expect(pdfFilename("inline; filename*=UTF-8''%E4%B9%A", "线性代数")).toBe("线性代数.pdf");
  });

  it("去掉路径分隔符、引号与控制字符", () => {
    expect(pdfFilename(null, 'a/b\\c:"<>|?*.pdf')).toBe("abc.pdf");
    expect(pdfFilename(null, "\u0001\u0002x")).toBe("x.pdf");
  });

  it("书名是空的也不给出空文件名", () => {
    expect(pdfFilename(null, "   ")).toBe("textbook.pdf");
  });
});
