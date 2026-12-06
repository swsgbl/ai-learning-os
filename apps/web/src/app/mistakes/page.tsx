import { Suspense } from "react";
import { MistakeBookView } from "@/components/mistakes/mistake-book";

// 错题本：页面保持路由职责，筛选（地址栏）与导出在 client leaf（MistakeBookView）。
// 筛选条件读自 useSearchParams，需要 Suspense 边界（与 /library 同款）。
export default function MistakesPage() {
  return (
    <Suspense>
      <MistakeBookView />
    </Suspense>
  );
}
