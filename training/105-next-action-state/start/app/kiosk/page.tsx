import type { Metadata } from "next";
import KioskBoard from "@/components/KioskBoard";

export const metadata: Metadata = {
  title: "키오스크",
  robots: {
    index: false,
  },
};

export default function KioskPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">
        지금 주문할 수 있어요
      </h1>
      <KioskBoard />
    </main>
  );
}
