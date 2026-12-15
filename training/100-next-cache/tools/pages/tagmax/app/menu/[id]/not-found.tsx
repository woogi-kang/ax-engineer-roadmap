import Link from "next/link";

export default function NotFound() {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-amber-900">찾는 메뉴가 없어요.</p>
      <Link href="/menu" className="mt-4 inline-block text-amber-800 underline">
        ← 메뉴 목록
      </Link>
    </main>
  );
}
