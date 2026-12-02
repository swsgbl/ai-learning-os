import { LoaderCircle } from "lucide-react";
import { cn } from "@/lib/utils";

/**
 * 加载转圈（纯装饰：忙状态由调用处的文字表达，本图标对读屏隐藏）。
 *
 * 减少动效下放慢到 6 s/圈，而不是停住——停住的转圈看起来像「卡死」；1 s/圈的持续
 * 旋转对前庭敏感的用户又太快。全局不再用 `* { animation-duration: 0.01ms }` 一刀切
 * （见 globals.css），所以这条策略只写在这里：需要转圈一律用本组件。
 */
export function Spinner({ className }: { className?: string }) {
  return (
    <LoaderCircle
      aria-hidden="true"
      className={cn("size-4 animate-spin motion-reduce:animate-[spin_6s_linear_infinite]", className)}
    />
  );
}
