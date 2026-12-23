import type { Metadata } from "next";
import { Noto_Sans_KR } from "next/font/google";
import Link from "next/link";
import { Suspense } from "react";
import "./globals.css";
import CartCount from "@/components/CartCount";
import UserMenu from "@/components/UserMenu";
import Providers from "./providers";
import { siteUrl } from "@/data/site";

const notoSansKr = Noto_Sans_KR({
  subsets: ["latin"],
});

export const metadata: Metadata = {
  metadataBase: new URL(siteUrl),
  title: {
    default: "우리 카페",
    template: "%s | 우리 카페",
  },
  description:
    "매일 9시부터 21시까지 여는 동네 카페예요. 원두는 매일 아침 볶아요",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ko" className="h-full antialiased">
      <body className={`${notoSansKr.className} min-h-full flex flex-col`}>
        <Providers>
          <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
            <Link href="/">홈</Link>
            <Link href="/menu">메뉴</Link>
            <Link href="/about">소개</Link>
            <Link href="/orders">주문 현황</Link>
            <Link href="/admin">관리</Link>
            <Link href="/my-orders">내 주문</Link>
            <CartCount />
            <div className="ml-auto">
              <Suspense fallback={null}>
                <UserMenu />
              </Suspense>
            </div>
          </nav>
          {children}
        </Providers>
      </body>
    </html>
  );
}
