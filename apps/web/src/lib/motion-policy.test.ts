// 减少动效策略的源码契约（与 react-hooks-hygiene 同思路：仓库无 DOM 测试依赖，
// 组件形态用源码钉住）。全局一刀切 `* { animation-duration: 0.01ms !important }`
// 不回来——它会把加载转圈冻成「卡死的图标」，也把颜色过渡一并掐掉；每处持续动画
// 与空间过渡都带自己的 motion-reduce 分支。断言失败 = 有人新增了未处理的动画，
// 或把全局规则加了回来。
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const SRC = join(__dirname, "..");

function readSource(...segments: string[]): string {
  return readFileSync(join(SRC, ...segments), "utf8");
}

function componentSources(): Array<[string, string]> {
  const out: Array<[string, string]> = [];
  const walk = (dir: string): void => {
    for (const name of readdirSync(dir)) {
      const full = join(dir, name);
      if (statSync(full).isDirectory()) {
        walk(full);
      } else if (/\.tsx?$/.test(name) && !/\.test\.ts$/.test(name)) {
        out.push([full.slice(SRC.length + 1).replace(/\\/g, "/"), readFileSync(full, "utf8")]);
      }
    }
  };
  walk(join(SRC, "components"));
  return out;
}

/** 文件里的双引号字符串字面量（className="…" 与 cn("…", …) 的每个实参各算一串） */
function classStrings(source: string): string[] {
  return [...source.matchAll(/"([^"\n]*)"/g)].map((match) => match[1]);
}

/** 每个 fromTo(…) 调用（gsap.fromTo / tl.fromTo）的顶层实参（括号配平；第 1、2 个实参是 from / to 变量） */
function gsapFromToArgs(source: string): string[][] {
  const needle = ".fromTo(";
  const calls: string[][] = [];
  let index = source.indexOf(needle);
  while (index !== -1) {
    const args: string[] = [];
    let depth = 0;
    let argument = "";
    for (let position = index + needle.length; position < source.length; position += 1) {
      const character = source[position];
      if ("([{".includes(character)) depth += 1;
      if (")]}".includes(character)) {
        depth -= 1;
        if (depth < 0) {
          args.push(argument.trim());
          break;
        }
      }
      if (character === "," && depth === 0) {
        args.push(argument.trim());
        argument = "";
        continue;
      }
      argument += character;
    }
    calls.push(args);
    index = source.indexOf(needle, index + needle.length);
  }
  return calls;
}

describe("减少动效：不再全局一刀切", () => {
  // 只看规则本身：说明注释里要引用旧规则的名字（提醒别加回来）
  const css = readSource("app", "globals.css").replace(/\/\*[\s\S]*?\*\//g, "");

  it("globals.css 没有 0.01ms 的全局归零规则", () => {
    expect(css).not.toContain("animation-duration: 0.01ms");
    expect(css).not.toContain("transition-duration: 0.01ms");
    expect(css).not.toMatch(/prefers-reduced-motion[^{]*\{\s*\*/);
  });

  it("策略说明留在原处（防止有人按旧习惯把规则加回来）", () => {
    const comments = readSource("app", "globals.css");
    expect(comments).toContain("components/ui/spinner.tsx");
    expect(comments).toContain("useMotion");
  });
});

describe("减少动效：逐处落地", () => {
  const sources = componentSources();

  it("加载转圈只经由 Spinner，且减少动效下放慢而不是停住", () => {
    const offenders = sources.filter(([, source]) => source.includes("animate-spin")).map(([name]) => name);
    expect(offenders).toEqual(["components/ui/spinner.tsx"]);
    const spinner = readSource("components", "ui", "spinner.tsx");
    const [motionClass] = classStrings(spinner).filter((value) => value.includes("animate-spin"));
    expect(motionClass).toContain("motion-reduce:animate-");
    expect(motionClass).toContain("6s");
  });

  it("每处脉动（骨架屏 / 状态点）的同一串类名里有 motion-reduce:animate-none", () => {
    for (const [name, source] of sources) {
      for (const value of classStrings(source).filter((item) => item.includes("animate-pulse"))) {
        expect(value, `${name}: ${value}`).toContain("motion-reduce:animate-none");
      }
    }
  });

  it("悬停位移在减少动效下归零（阴影反馈保留）", () => {
    for (const [name, source] of sources) {
      for (const value of classStrings(source).filter((item) => /hover:-translate-y-/.test(item))) {
        expect(value, `${name}: ${value}`).toContain("motion-reduce:hover:translate-y-0");
      }
    }
  });

  it("缩放 / 旋转类过渡带 motion-reduce 分支", () => {
    for (const [name, source] of sources) {
      for (const value of classStrings(source).filter((item) => item.includes("transition-transform"))) {
        expect(value, `${name}: ${value}`).toContain("motion-reduce:");
      }
      if (/rotate-180|scale-x-/.test(source)) {
        expect(source, name).toContain("motion-reduce:transition-none");
      }
    }
  });

  it("入场动画收尾清掉内联 transform（GSAP 留下的 translate:none 会压掉元素自己的 hover 抬升）", () => {
    let entrances = 0;
    for (const [name, source] of sources) {
      for (const args of gsapFromToArgs(source)) {
        const [, fromVars = "", toVars = ""] = args;
        if (/autoAlpha|\b[xy]:/.test(fromVars)) {
          entrances += 1;
          expect(toVars, `${name}: from ${fromVars.slice(0, 40)}`).toContain("clearProps");
        }
      }
    }
    expect(entrances).toBeGreaterThan(0);
  });
});
