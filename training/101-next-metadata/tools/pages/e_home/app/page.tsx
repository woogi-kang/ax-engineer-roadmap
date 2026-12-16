import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "홈",
};

export default function Home() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">우리 카페</h1>
      <p className="mt-4 text-lg text-amber-700">
        매일 9시부터 21시까지 열어요
      </p>
    </main>
  );
}
