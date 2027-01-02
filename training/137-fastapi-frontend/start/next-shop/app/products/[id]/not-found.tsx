import Link from "next/link";

export default function NotFound() {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-amber-900">찾는 상품이 없어요.</p>
      <Link href="/products" className="mt-4 inline-block text-amber-800 underline">
        ← 상품 목록
      </Link>
    </main>
  );
}
