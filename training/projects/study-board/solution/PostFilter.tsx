"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";

export default function PostFilter() {
  const searchParams = useSearchParams();
  const pathname = usePathname();
  const router = useRouter();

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
        className="flex-1 rounded-lg border border-indigo-300 bg-white px-4 py-2"
        defaultValue={searchParams.get("q") ?? ""}
        onChange={(e) => update("q", e.target.value)}
        placeholder="제목이나 주제로 찾기"
      />
      <select
        className="rounded-lg border border-indigo-300 bg-white px-4 py-2"
        defaultValue={searchParams.get("sort") ?? ""}
        onChange={(e) => update("sort", e.target.value)}
      >
        <option value="">최신순</option>
        <option value="seats">남은 자리 많은 순</option>
      </select>
    </div>
  );
}
