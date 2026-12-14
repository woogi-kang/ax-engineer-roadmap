import type { Metadata, Viewport } from "next";
import Link from "next/link";
import { Search } from "lucide-react";
import "pretendard/dist/web/variable/pretendardvariable-dynamic-subset.css";
import "@fontsource-variable/jetbrains-mono";
import "./tokens.css";
import "./globals.css";
import "./navigation.css";
import SideNav from "@/components/SideNav";
import TopMenu from "@/components/TopMenu";
import ThemeToggle from "@/components/ThemeToggle";
import NavToggle from "@/components/NavToggle";
import SideToggle from "@/components/SideToggle";
import SearchDialog from "@/components/SearchDialog";
import Footer from "@/components/Footer";
import { NAME } from "@/lib/site";

export const metadata: Metadata = {
  metadataBase: new URL("https://axroadmap.com"),
  manifest: "/site.webmanifest",
  icons: { icon: [{ url: "/favicon.ico" }, { url: "/favicon.svg", type: "image/svg+xml" }], apple: "/apple-touch-icon.png" },
  title: { default: NAME, template: `%s · ${NAME}` },
  description: "AX 엔지니어가 되는 길(로드맵)과 그 길에 필요한 기초 강의, 업무 사례를 한곳에 모은 공개 자료예요.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [{ color: "#FFFFFF" }],
};

// 처음에는 밝은 화면이에요. 오른쪽 위 버튼으로 고른 화면은 이 브라우저에 남겨 둬요.
const boot = `try{var t=localStorage.getItem('theme');document.documentElement.dataset.theme=t==='dark'?'dark':'light'}catch(e){}try{if(localStorage.getItem('side-closed')==='1')document.documentElement.dataset.side='closed'}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko" data-theme="light" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: boot }} />
      </head>
      <body>
        <a className="skip-link" href="#main">
          본문으로 건너뛰기
        </a>
        <header className="top">
          <Link className="brand" href="/" aria-label={`${NAME} 홈`}>
            <span className="mk" aria-hidden="true" />
            <b>풀스택 AI/AX <span>엔지니어</span></b>
          </Link>
          <nav className="tn" aria-label="학습 메뉴">
            <TopMenu />
          </nav>
          <div className="top-tools">
            <button className="icon-btn sf" type="button" data-search aria-label="찾기" title="찾기 (/)">
              <Search aria-hidden="true" />
            </button>
            <ThemeToggle />
            <SideToggle />
            <NavToggle />
          </div>
        </header>
        <div className="shell">
          <SideNav />
          <div className="scrim" aria-hidden="true" />
          <div className="body">
            <main className="main" id="main">
              {children}
            </main>
            <Footer />
          </div>
        </div>
        <SearchDialog />
      </body>
    </html>
  );
}
