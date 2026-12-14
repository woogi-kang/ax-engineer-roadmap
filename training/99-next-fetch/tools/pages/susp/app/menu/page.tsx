import { Suspense } from "react";
import MenuList from "@/components/MenuList";
import Notice from "@/components/Notice";

export default function MenuPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <div className="mt-6 space-y-3">
        <Notice />
        <Suspense fallback={<p className="text-xl text-amber-700">메뉴를 불러오는 중이에요…</p>}>
          <MenuList />
        </Suspense>
      </div>
    </main>
  );
}
