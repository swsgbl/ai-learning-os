"use client";

// M11-01 AppShell 体验重设计：
// - 桌面导航：active 下划线指示（scaleX 过渡）+ hover/focus 反馈 + aria-current
// - 移动底栏：active 指示点 + 图标/字重反馈，触控目标 >=44px
// - 路由进入过渡：PageTransition（reduced-motion 归零）
// - 导航不遮挡内容：底栏在文档流里 sticky 贴底，不叠在内容上（见 AppShell 内注释）
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import {
  BookOpen,
  EyeOff,
  Headphones,
  Home,
  Library,
  LineChart,
  LogIn,
  NotebookPen,
  Settings,
  ShieldCheck,
  Smartphone,
  type LucideIcon,
  Sparkles,
} from "lucide-react";
import { gsap, useMotion } from "@/lib/gsap";
import { MOTION } from "@/lib/motion";
import { cn } from "@/lib/utils";
import { API_BASE } from "@/lib/api";
import { logout, probeAuth, type AuthState } from "@/lib/auth";
import { isPublicRoute } from "@/lib/public-routes";
import { PageTransition } from "./motion/page-transition";

const BASE_NAV: Array<{ href: string; label: string; icon: LucideIcon }> = [
  { href: "/", label: "首页", icon: Home },
  { href: "/create", label: "定制课程", icon: Sparkles },
  { href: "/voice", label: "语音陪练", icon: Headphones },
  { href: "/exam", label: "考场审阅", icon: BookOpen },
  // M16-006 学习冲刺工作台（学习引擎用户入口——合同/Sprint/掌握度/复习）
  { href: "/learning", label: "学习冲刺", icon: BookOpen },
  // 错题本（全部考试答错过的题的汇总 / 订正 / 复习 / 导出）。导航必须有入口：
  // M15-021 的教训——页面存在但导航没入口，用户实测时找不到。
  { href: "/mistakes", label: "错题本", icon: NotebookPen },
  { href: "/library", label: "学习库", icon: Library },
  { href: "/progress", label: "工作台", icon: LineChart },
  // M15-021：设置入口（我的 AI 密钥/多厂商管理）——与 App 端功能对齐；
  // 页面早已存在（/settings）但导航无入口导致用户不可见（用户实测反馈）
  { href: "/settings", label: "设置", icon: Settings },
];

function isActive(pathname: string, href: string) {
  return href === "/" ? pathname === "/" : pathname === href || pathname.startsWith(`${href}/`);
}

// M10-02: 治理入口只对 admin / 本地模式渲染（role 来自 auth/me）。
// 这只是入口可见性——安全边界在后端 require_admin，learner 直接访问 /governance
// 会被 API 403 拦下并得到无泄露提示。
function useAuthState(): [AuthState | null, (next: AuthState | null) => void] {
  const pathname = usePathname();
  const [state, setState] = useState<AuthState | null>(null);
  useEffect(() => {
    // M14-179：公开路由（/download）无需登录态——匿名访客的
    // auth/status + auth/me 探测只会产出必然 401 的网络噪音（M14-178
    // 真浏览器验收）。其余路由保持逐路由探测，认证行为不回归。
    if (isPublicRoute(pathname)) return;
    // 路由变化时重新探测：登录页 saveSession 后 router.push 不会重挂 AppShell，
    // 用户徽章与治理入口需要在这里跟上新凭据（M9-03 遗留，M10-02 治理入口同样依赖）
    let active = true;
    probeAuth(API_BASE)
      .then((s) => {
        if (active) setState(s);
      })
      .catch(() => {
        if (active) setState({ mode: "anonymous" });
      });
    return () => {
      active = false;
    };
  }, [pathname]);
  return [state, setState];
}

/**
 * 焦点 / 锚点 / scrollIntoView 的落点避开两条 sticky 栏（WCAG 2.2「焦点不被遮挡」）。
 * sticky 栏在滚动途中仍盖着视口上/下沿，高度还随导航项数变（底栏一行或两行），
 * 所以量实际高度写进 scroll-padding，而不是写死数字。
 */
function useScrollPaddingAsideBars(
  headerRef: React.RefObject<HTMLElement | null>,
  bottomNavRef: React.RefObject<HTMLElement | null>,
  bottomNavMounted: boolean,
) {
  useEffect(() => {
    const root = document.documentElement;
    const bars = [
      { element: headerRef.current, property: "scroll-padding-top" },
      { element: bottomNavRef.current, property: "scroll-padding-bottom" },
    ].filter((bar): bar is { element: HTMLElement; property: string } => bar.element !== null);
    // 沉浸页没有底栏（ref 为 null）：只盯挂载着的那条，不能整体放弃
    if (bars.length === 0) return undefined;
    const sync = () => {
      for (const { element, property } of bars) {
        const height = element.offsetHeight; // display:none（断点 / 打印）时为 0
        if (height > 0) root.style.setProperty(property, `${height}px`);
        else root.style.removeProperty(property);
      }
    };
    sync();
    const observer = new ResizeObserver(sync);
    for (const bar of bars) observer.observe(bar.element);
    return () => {
      observer.disconnect();
      for (const { property } of bars) root.style.removeProperty(property);
    };
  }, [headerRef, bottomNavRef, bottomNavMounted]);
}

function AuthBadge({ state, onLogout }: { state: AuthState | null; onLogout: () => void }) {
  if (!state) return null; // 探测中不闪烁

  if (state.mode === "disabled") {
    return (
      <span
        className="inline-flex items-center gap-1 rounded-md bg-surface-2 px-2 py-1 text-[11px] text-muted"
        title="API 未配置 AUTH_SECRET，数据仅保存在本机"
      >
        <EyeOff className="size-3.5" /> 本地模式
      </span>
    );
  }

  if (state.mode === "anonymous") {
    return (
      <Link
        href="/login"
        // PR#20: 匿名登录入口移动端 44px 触控目标（min-h-11），桌面回到紧凑密度（md:min-h-9）
        className="inline-flex min-h-11 items-center gap-1.5 rounded-lg bg-accent px-3 text-xs font-medium text-accent-fg transition-opacity duration-150 hover:opacity-90 md:min-h-9"
      >
        <LogIn className="size-3.5" /> 登录
      </Link>
    );
  }

  return (
    <span className="inline-flex items-center gap-2 text-xs">
      <span className="max-w-20 truncate rounded-md bg-surface-2 px-2 py-1 text-ink" title={state.username}>
        {state.username}
      </span>
      <button
        type="button"
        className="min-h-11 rounded-md px-3 text-muted transition-colors duration-150 hover:text-ink md:min-h-9 md:px-1"
        onClick={onLogout}
      >
        退出
      </button>
    </span>
  );
}

/** 桌面导航链接：active 下划线（scaleX，transform-only）+ hover/focus 提示 */
function NavLink({
  href,
  label,
  active,
}: {
  href: string;
  label: string;
  active: boolean;
}) {
  return (
    <Link
      href={href}
      aria-current={active ? "page" : undefined}
      className={cn(
        "group relative shrink-0 whitespace-nowrap rounded-lg px-2 py-2 text-sm outline-offset-4 transition-colors duration-150",
        active ? "text-accent-strong" : "text-muted hover:text-ink",
      )}
    >
      {label}
      <span
        aria-hidden="true"
        className={cn(
          "absolute inset-x-2 -bottom-px h-0.5 origin-left rounded-full transition-transform duration-200 ease-[var(--ease-out)] motion-reduce:transition-none",
          active
            ? "scale-x-100 bg-accent"
            : "scale-x-0 bg-border-strong group-hover:scale-x-100 group-focus-visible:scale-x-100",
        )}
      />
    </Link>
  );
}

/** 移动底栏项：active 时顶部指示点 + 图标着色 + 字重反馈 */
function TabLink({
  href,
  label,
  icon: Icon,
  active,
}: {
  href: string;
  label: string;
  icon: LucideIcon;
  active: boolean;
}) {
  const ref = useRef<HTMLAnchorElement>(null);
  const dotRef = useRef<HTMLSpanElement>(null);

  // active 切换时指示点 scale 弹入（transform-only）；reduced-motion 静态显示
  useMotion(
    (reduced) => {
      if (!dotRef.current) return;
      if (reduced) {
        gsap.set(dotRef.current, { clearProps: "transform" });
        return;
      }
      gsap.fromTo(
        dotRef.current,
        { scale: 0 },
        {
          scale: 1,
          duration: MOTION.duration.base,
          ease: MOTION.ease.out,
          clearProps: "transform",
        },
      );
    },
    { scope: ref, dependencies: [active] },
  );

  return (
    <Link
      ref={ref}
      href={href}
      aria-current={active ? "page" : undefined}
      className={cn(
        "relative flex min-h-14 flex-col items-center justify-center gap-0.5 rounded-lg px-1 py-1.5 text-[11px] outline-offset-2 transition-colors duration-150",
        active ? "text-accent-strong" : "text-muted",
      )}
    >
      <span
        ref={dotRef}
        aria-hidden="true"
        className={cn(
          "absolute top-0.5 h-1 w-6 rounded-full bg-accent",
          !active && "hidden",
        )}
      />
      <Icon className="size-5" strokeWidth={active ? 2.2 : 1.7} aria-hidden="true" />
      <span className={cn(active && "font-medium")}>{label}</span>
    </Link>
  );
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [auth, setAuth] = useAuthState();
  const immersive = /^\/(voice|exam)\/[^/]+/.test(pathname);
  // 本地模式 = 单用户即治理者（后端 auth off 放行治理端点），同样显示入口
  const governanceVisible =
    auth?.mode === "disabled" || (auth?.mode === "authenticated" && auth.role === "admin");
  const nav = governanceVisible
    ? [...BASE_NAV, { href: "/governance", label: "治理", icon: ShieldCheck }]
    : BASE_NAV;
  const headerRef = useRef<HTMLElement>(null);
  const bottomNavRef = useRef<HTMLElement>(null);
  useScrollPaddingAsideBars(headerRef, bottomNavRef, !immersive);

  // 退出必须立即生效：同步置 anonymous 让徽章/治理入口当场消失（不等下一次
  // 路由探测），并跳登录页离开可能含私有数据的工作台/治理页
  const handleLogout = async () => {
    await logout(API_BASE);
    setAuth({ mode: "anonymous" });
    router.push("/login");
  };

  return (
    <div className="flex min-h-dvh flex-col bg-bg text-ink">
      <header
        ref={headerRef}
        className="sticky top-0 z-30 border-b border-border/80 bg-bg/85 backdrop-blur-md print:hidden"
      >
        <div className="mx-auto flex h-14 max-w-5xl items-center justify-between gap-3 px-4">
          <Link href="/" className="flex items-baseline gap-2 rounded-md outline-offset-4">
            <span className="font-display text-xl font-medium tracking-tight">砚席</span>
            <span className="hidden text-xs text-subtle sm:inline">AI Learning OS</span>
          </Link>
          {/* 桌面导航 lg（1024）起才显示，与底部导航同一个断点：768–1023 宽放不下
              9 个文字项（曾逐字竖排）。min-w-0 + 横向滚动兜底——项目再多、管理员多出
              「治理」时也只是可滑动，不折行；p-1/-m-1 给焦点环留出不被裁掉的空间。 */}
          <nav aria-label="主导航" className="-m-1 hidden min-w-0 items-center gap-0.5 overflow-x-auto p-1 [scrollbar-width:none] lg:flex">
            {nav.map((item) => (
              <NavLink
                key={item.href}
                href={item.href}
                label={item.label}
                active={isActive(pathname, item.href)}
              />
            ))}
          </nav>
          <div className="flex items-center gap-2">
            <AuthBadge state={auth} onLogout={handleLogout} />
            {/* M14-164：下载/安装入口（header 图标按钮，不挤占移动底栏）。 */}
            <Link
              href="/download"
              aria-label="下载与安装"
              title="下载与安装"
              className="inline-flex min-h-11 w-11 items-center justify-center rounded-lg text-muted transition-colors duration-150 hover:bg-surface-2 hover:text-ink md:min-h-9 md:w-9"
            >
              <Smartphone className="size-4" aria-hidden="true" />
            </Link>
          </div>
        </div>
      </header>
      {/* flex-1：内容不足一屏时把底栏推到视口底部；打印时不留底栏高度（底栏本身 print:hidden） */}
      <main className={cn("mx-auto w-full max-w-5xl flex-1 px-4 py-6", immersive ? "pb-8" : "pb-8 md:pb-10", "print:pb-6")}>
        <PageTransition>{children}</PageTransition>
      </main>
      {/* 底栏留在文档流里贴底，而不是 fixed 浮在内容上。fixed 版靠 main 里写死的
          padding-bottom 让位：导航项涨到两行（113px）后 96px 的留白不够，滚到底会盖住
          最后一张卡的底边。在流里就不存在「盖住」，行数再变也不用回来改 main。 */}
      {!immersive && (
        <nav
          ref={bottomNavRef}
          aria-label="底部导航"
          className="sticky bottom-0 z-30 border-t border-border bg-paper/95 pb-[env(safe-area-inset-bottom)] backdrop-blur-md print:hidden lg:hidden"
        >
          <ul className={cn("grid", governanceVisible ? "grid-cols-6" : "grid-cols-5")}>
            {nav.map((item) => (
              <li key={item.href}>
                <TabLink
                  href={item.href}
                  label={item.label}
                  icon={item.icon}
                  active={isActive(pathname, item.href)}
                />
              </li>
            ))}
          </ul>
        </nav>
      )}
    </div>
  );
}
