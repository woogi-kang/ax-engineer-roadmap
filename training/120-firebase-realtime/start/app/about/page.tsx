import type { Metadata } from "next";
import Image from "next/image";
import Reviews from "@/components/Reviews";

const LATTE =
  "https://raw.githubusercontent.com/woogi-kang/fullstack-ax-ai-engineer/main/56-html-links-images/example/cafe-site/images/latte.png";

export const metadata: Metadata = {
  title: "가게 소개",
  description: "작은 동네 카페예요. 원두는 매일 아침 볶아요",
};

export default function About() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">가게 소개</h1>
      <p className="mt-4 text-lg text-amber-700">
        작은 동네 카페예요. 원두는 매일 아침 볶아요
      </p>
      <Image
        src={LATTE}
        alt="우리 카페 라떼"
        width={480}
        height={360}
        className="mt-6 rounded-xl"
      />
      <Reviews />
    </main>
  );
}
