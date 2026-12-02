# Web 减少动效：去掉全局一刀切，逐处落地（2026-12-02 真实浏览器验收）

## 问题

`globals.css` 里原有一条全局规则：

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

对开启「减少动效」的用户，它造成两个与意图相反的结果（同一页面上把旧规则注入回去实测，
见 §3）：

| 现象 | 实测（旧规则） | 应该是 |
|---|---|---|
| 加载转圈 | `animation-duration: 1e-05s`、只跑 1 次 → 页面上**没有任何在跑的动画**，图标冻住，看起来像卡死 | 放慢，仍在转 |
| 按钮 / 导航链接的颜色过渡 | `transition-duration: 1e-05s` → 颜色瞬变 | 保留（颜色变化不是空间位移） |

## 改法

- 删掉全局规则；策略逐处落地，源码契约 `apps/web/src/lib/motion-policy.test.ts`（7 条）守住。
- **转圈**：新增共享组件 `components/ui/spinner.tsx`，5 处 `Loader2 / LoaderCircle + animate-spin`
  全部改用它；减少动效下 `motion-reduce:animate-[spin_6s_linear_infinite]`（放慢而不是停住）。
- **骨架屏 / 状态点**（`animate-pulse` ×3）：`motion-reduce:animate-none`——静止态本身就是完整的占位。
- **空间位移 / 缩放 / 旋转的过渡**：卡片悬停抬升 `motion-reduce:hover:translate-y-0`（阴影过渡保留）、
  导航下划线 / 折叠箭头 / 进度条 `motion-reduce:transition-none`。
- **颜色、透明度、阴影的过渡**：不动（此前被全局规则一并掐掉）。
- 试卷卡 `transition-[transform,box-shadow]` → `transition-[translate,box-shadow]`：Tailwind 4 的
  `translate-*` 是独立的 `translate` 属性，原写法实际没有过渡到抬升。

## 验收

环境：Chrome 158（窗口带到前台，`requestAnimationFrame` 61 次/秒）、仓库既有的验收同源拓扑
（`NEXT_PUBLIC_API_BASE_URL=""` + `AIOS_ACCEPTANCE_API_PROXY`）、本机内存桩（零数据库写入）；
媒体条件经 CDP `Emulation.setEmulatedMedia` 模拟，鼠标悬停经 `Input.dispatchMouseEvent`。
读数全部来自 `getComputedStyle` 与 `document.getAnimations()`。原始截图：`home-reduced.png`、
`progress-loading-reduced.png`。22 项检查全部通过。

| 检查 | 未开启 | 减少动效 |
|---|---|---|
| 转圈（`/progress` 加载态，桩延迟 4 s） | `1s` ×∞，3 个在跑 | **`6s` ×∞，3 个在跑**（没有停住） |
| 骨架屏（`/library` 加载态，桩延迟 4 s） | `animation-name: pulse` | `animation-name: none`；页面上无任何在跑的动画 |
| 首页主入口卡片悬停 | `translate: 0 -2px` | `translate: 0 0`（不位移） |
| 导航下划线（悬停） | 缩放过渡 `0.2s` | `transition-property: none`（即时出现） |
| 按钮 / 链接颜色过渡 | `0.15s` | `0.15s`（保留） |
| 全页扫描：最短过渡 / 动画时长 | `0.15s` | `0.15s`（没有 0.01ms 残留） |
| GSAP 入场（`useMotion` 按媒体条件分支） | 播完后内容可见、无持续动画 | 跳过；内容可见、无内联残留 |

### 同页 A/B：把旧规则注入回去

`/progress` 加载态 + 减少动效，同一页面同一元素，注入上面的旧规则前后：

| 元素 | 新（逐处落地） | 旧（全局规则） |
|---|---|---|
| 转圈 | `animation-duration: 6s`，`iteration-count: infinite`，在跑 | `1e-05s`，`1`，**不在跑** |
| 导航链接 | `transition-duration: 0.15s` | `1e-05s` |

## 顺带修复：首页主入口卡片的悬停抬升一直没生效

GSAP 入场给 hero / 统计卡留下内联 `translate: none; rotate: none; scale: none`（这两段 `fromTo`
没有 `clearProps`，全仓库其余 9 处入场都有），内联样式压过了 Tailwind 用独立 `translate`
属性实现的 `hover:-translate-y-0.5`——实测悬停时 `translate: none`。两段补上
`clearProps: "opacity,visibility,transform"` 后，悬停读到 `translate: 0 -2px`。

## 测试环境的一个坑

自动化 Chrome 窗口被别的窗口遮挡时 `document.visibilityState` 为 `hidden`，`requestAnimationFrame`
不触发，GSAP 时间线停在起始态（hero 保持 `opacity: 0`）。这不是产品缺陷；验收脚本先
`Page.bringToFront` 并断言窗口可见再测 GSAP 相关项。

## 未覆盖

Safari / Firefox；触屏设备（`hover: none` 下 Tailwind 的 `hover:` 变体本就不生效）；
真实开启系统级「减少动效」的设备（这里是指针设备 + 媒体条件模拟）。
