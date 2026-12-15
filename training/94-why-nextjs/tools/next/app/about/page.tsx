import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "가게 정보 | 우리 카페",
  description: "우리구 커피로 1, 매일 9시부터 21시까지 열어요",
};

export default function About() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">
        가게 정보
      </h1>
      <p className="mt-4 text-center text-amber-700">우리구 커피로 1</p>
    </main>
  );
}
