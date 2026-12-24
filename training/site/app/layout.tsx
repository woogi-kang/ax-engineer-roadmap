import type { Metadata, Viewport } from "next";
import Link from "next/link";
import { Search } from "lucide-react";
import "pretendard/dist/web/variable/pretendardvariable-dynamic-subset.css";
import "./tokens.css";
import "./globals.css";
import "./navigation.css";
import JumpMenu from "@/components/JumpMenu";
import SideNav from "@/components/SideNav";
import TopMenu from "@/components/TopMenu";
import ThemeToggle from "@/components/ThemeToggle";
import GitHubStars from "@/components/GitHubStars";
import SideToggle from "@/components/SideToggle";
import MermaidRenderer from "@/components/MermaidRenderer";
import SearchDialog from "@/components/SearchDialog";
import Footer from "@/components/Footer";
import JsonLd from "@/components/JsonLd";
import { COPYRIGHT, NAME } from "@/lib/site";
import { CORE_KEYWORDS, DEFAULT_DESCRIPTION, DEFAULT_OG_IMAGE, SITE_ALT_NAME, SITE_URL, absUrl, siteGraphJsonLd } from "@/lib/seo";

const googleVerification = process.env.NEXT_PUBLIC_GOOGLE_SITE_VERIFICATION;
const naverVerification = process.env.NEXT_PUBLIC_NAVER_SITE_VERIFICATION;
const bingVerification = process.env.NEXT_PUBLIC_BING_SITE_VERIFICATION;
const cfAnalyticsToken = process.env.NEXT_PUBLIC_CF_ANALYTICS_TOKEN?.trim();

const verificationOther: Record<string, string> = {
  ...(naverVerification ? { "naver-site-verification": naverVerification } : {}),
  ...(bingVerification ? { "msvalidate.01": bingVerification } : {}),
};

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  applicationName: NAME,
  manifest: "/site.webmanifest",
  icons: { icon: [{ url: "/favicon.ico" }, { url: "/favicon.svg", type: "image/svg+xml" }], apple: "/apple-touch-icon.png" },
  title: { default: `${NAME} · AI/AX 엔지니어 무료 로드맵`, template: `%s · ${NAME}` },
  description: DEFAULT_DESCRIPTION,
  keywords: CORE_KEYWORDS,
  authors: [{ name: COPYRIGHT, url: SITE_URL }],
  creator: COPYRIGHT,
  publisher: COPYRIGHT,
  category: "technology",
  formatDetection: { telephone: false, email: false, address: false },
  alternates: {
    types: {
      "application/rss+xml": [{ url: "/feed.xml", title: `${NAME} 새 소식 RSS` }],
    },
  },
  openGraph: {
    type: "website",
    locale: "ko_KR",
    url: `${SITE_URL}/`,
    siteName: NAME,
    title: `${NAME} · AI/AX 엔지니어 무료 로드맵`,
    description: DEFAULT_DESCRIPTION,
    images: [{ url: absUrl(DEFAULT_OG_IMAGE), width: 1200, height: 630, alt: NAME }],
  },
  twitter: {
    card: "summary_large_image",
    title: `${NAME} · AI/AX 엔지니어 무료 로드맵`,
    description: DEFAULT_DESCRIPTION,
    images: [absUrl(DEFAULT_OG_IMAGE)],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
  ...(googleVerification || Object.keys(verificationOther).length
    ? {
        verification: {
          ...(googleVerification ? { google: googleVerification } : {}),
          ...(Object.keys(verificationOther).length ? { other: verificationOther } : {}),
        },
      }
    : {}),
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#f7f8fa" },
    { media: "(prefers-color-scheme: dark)", color: "#0b0f19" },
  ],
};

// 처음에는 밝은 화면이에요. 오른쪽 위 버튼으로 고른 화면은 이 브라우저에 남겨 둬요.
const boot = `try{var t=localStorage.getItem('theme');document.documentElement.dataset.theme=t==='dark'?'dark':'light'}catch(e){}try{if(localStorage.getItem('side-closed')==='1')document.documentElement.dataset.side='closed'}catch(e){}`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko" data-theme="light" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: boot }} />
        <JsonLd data={siteGraphJsonLd()} />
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
              <span className="sf-label">검색</span>
              <kbd className="sf-kbd" aria-hidden="true">/</kbd>
            </button>
            <GitHubStars />
            <ThemeToggle />
            <SideToggle />
          </div>
        </header>
        <div className="shell">
          <SideNav />
          <div className="body">
            <main className="main" id="main">
              {children}
            </main>
            <JumpMenu />
            <Footer />
          </div>
        </div>
        <SearchDialog />
        <MermaidRenderer />
        {cfAnalyticsToken ? (
          <script
            defer
            src="https://static.cloudflareinsights.com/beacon.min.js"
            data-cf-beacon={JSON.stringify({ token: cfAnalyticsToken })}
          />
        ) : null}
      </body>
    </html>
  );
}
