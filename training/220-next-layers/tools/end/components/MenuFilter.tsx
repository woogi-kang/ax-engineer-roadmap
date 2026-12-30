"use client";

import { useEffect, useRef } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";

export default function MenuFilter() {
  const searchParams = useSearchParams();
  const pathname = usePathname();
  const router = useRouter();
  const q = searchParams.get("q") ?? "";
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (input.current && input.current !== document.activeElement) {
      input.current.value = q;
    }
  }, [q]);

  function update(key: string, value: string) {
    const params = new URLSearchParams(searchParams);
    if (value) {
      params.set(key, value);
    } else {
      params.delete(key);
    }
    const query = params.toString();
    router.replace(query ? `${pathname}?${query}` : pathname);
  }

  return (
    <div className="mt-6 flex gap-3">
      <input
        ref={input}
        className="flex-1 rounded-lg border border-amber-300 bg-white px-4 py-2"
        defaultValue={q}
        onChange={(e) => update("q", e.target.value)}
        placeholder="메뉴 이름으로 찾기"
      />
      <select
        className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        value={searchParams.get("sort") ?? ""}
        onChange={(e) => update("sort", e.target.value)}
      >
        <option value="">기본 순서</option>
        <option value="price-asc">낮은 가격순</option>
        <option value="price-desc">높은 가격순</option>
      </select>
    </div>
  );
}
