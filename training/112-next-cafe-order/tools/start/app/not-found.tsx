import Link from "next/link";

export default function NotFound() {
  return (
    <main className="p-10">
      <p className="text-xl font-bold text-amber-900">없는 주소예요.</p>
      <Link href="/" className="mt-4 inline-block text-amber-800 underline">
        홈으로
      </Link>
    </main>
  );
}
