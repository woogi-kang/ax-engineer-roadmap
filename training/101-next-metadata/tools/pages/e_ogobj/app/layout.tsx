import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: {
    default: "우리 카페",
    template: "%s | 우리 카페",
  },
  description: "매일 9시부터 21시까지 여는 동네 카페예요. 원두는 매일 아침 볶아요",
  openGraph: {
    title: "우리 카페",
    description: "매일 9시부터 21시까지 여는 동네 카페예요. 원두는 매일 아침 볶아요",
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="ko"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">
        <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
          <Link href="/">홈</Link>
          <Link href="/menu">메뉴</Link>
          <Link href="/about">소개</Link>
        </nav>
        {children}
      </body>
    </html>
  );
}
