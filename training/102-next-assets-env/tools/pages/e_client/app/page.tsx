import Image from "next/image";
import { Jua } from "next/font/google";
import CallButton from "@/components/CallButton";

const jua = Jua({
  weight: "400",
  subsets: ["latin"],
});

export default function Home() {
  console.log("서버에서 읽은 값:", process.env.SHOP_PHONE);
  return (
    <main className="p-10">
      <h1 className={`text-4xl font-bold text-amber-900 ${jua.className}`}>우리 카페</h1>
      <p className="mt-4 text-lg text-amber-700">
        매일 9시부터 21시까지 열어요
      </p>
      <Image
        src="/images/mocha.jpg"
        alt="오늘의 추천 모카"
        width={480}
        height={360}
        className="mt-6 rounded-xl"
      />
      <p className="mt-4 text-xl font-bold text-amber-900">오늘의 추천: 모카 5500원</p>
      <CallButton />
    </main>
  );
}
