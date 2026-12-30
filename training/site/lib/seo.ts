import type { Metadata } from "next";
import { clipText, fitTitle } from "./seo-text";
import { CONTACT, COPYRIGHT, NAME } from "./site";

export const SITE_URL = "https://axroadmap.com";
export const SITE_NAME = NAME;
export const SITE_ALT_NAME = "풀스택 AI/AX 엔지니어";
/** 첫 화면의 제목이에요. 검색 결과와 공유 카드에 같은 글을 써요. */
export const HOME_TITLE = `${NAME} · AI/AX 엔지니어 무료 로드맵`;
export const REPO_URL = "https://github.com/woogi-kang/ax-engineer-roadmap";
export const LICENSE_URL = "https://opensource.org/licenses/MIT";
export const DEFAULT_OG_IMAGE = "/og-default.png";
export const DEFAULT_DESCRIPTION =
  "AI/AX 엔지니어 5단계 로드맵, 개발 기초 강의, AX 엔지니어링 실습, 업무 사례와 공개 자료를 로그인 없이 무료로 브라우저에서 바로 학습할 수 있어요.";

export const CORE_KEYWORDS = [
  "AX 엔지니어",
  "AX 엔지니어 로드맵",
  "AI 엔지니어 로드맵",
  "AI Transformation",
  "AX Engineer Roadmap",
  "AI 업무 자동화",
  "LLM 실무",
  "AI 에이전트",
  "RAG",
  "MCP",
  "Eval",
  "무료 개발 강의",
  "파이썬 기초",
  "SQL 실습",
  "React",
  "Next.js",
];

/** 사이트 상대 경로를 trailingSlash가 맞는 절대 URL로 바꿔요. */
export function absUrl(path = "/"): string {
  if (/^https?:\/\//.test(path)) return path;
  const clean = path.startsWith("/") ? path : `/${path}`;
  if (clean === "/") return `${SITE_URL}/`;
  if (/\.[a-z0-9]+$/i.test(clean) || clean.includes("#") || clean.includes("?")) {
    return `${SITE_URL}${clean}`;
  }
  return `${SITE_URL}${clean.endsWith("/") ? clean : `${clean}/`}`;
}

/** 상대 경로를 canonical용 경로(/로 시작, /로 끝)로 정리해요. */
export function canonicalPath(path = "/"): string {
  const clean = path.startsWith("/") ? path : `/${path}`;
  if (clean === "/") return "/";
  return clean.endsWith("/") ? clean : `${clean}/`;
}

/** 설명 문장에서 줄바꿈·여분 공백을 정리하고, 길면 문장이나 쉼표에서 잘라요. */
export function cleanDescription(text: string | undefined, maxLen = 160): string {
  const normalized = (text ?? "").replace(/\s+/g, " ").trim();
  if (!normalized) return DEFAULT_DESCRIPTION;
  return clipText(normalized, maxLen);
}

/* 공유 카드 그림의 크기예요. 표지는 만드는 스크립트가 크기를 정해 두어서 폴더로 알 수 있어요. */
const OG_SIZES: Array<[prefix: string, width: number, height: number]> = [
  [DEFAULT_OG_IMAGE, 1200, 630],
  ["/img/covers/", 960, 540],
  ["/ax/covers/", 1344, 756],
];

/** 날짜만 있는 값에 한국 시간대를 붙여요. 시간대가 없으면 구글은 크롤러의 시간대로 읽어요. */
export function isoDate(date?: string | null): string | undefined {
  if (!date) return undefined;
  return /^\d{4}-\d{2}-\d{2}$/.test(date) ? `${date}T00:00:00+09:00` : date;
}

/** 브라우저와 검색 엔진이 RSS를 찾는 <link rel="alternate"> 값이에요. */
export const FEED_TYPES = { "application/rss+xml": [{ url: "/feed.xml", title: `${SITE_NAME} 새 소식 RSS` }] };

export type PageMetaOptions = {
  path: string;
  title?: string;
  description?: string;
  keywords?: string[];
  image?: string;
  imageAlt?: string;
  type?: "website" | "article";
  publishedTime?: string;
  modifiedTime?: string;
  section?: string;
  tags?: string[];
  noindex?: boolean;
  /** 글쓴이 GitHub 아이디. 없으면 사이트 저작권자예요 */
  author?: string;
  /** 이 화면에서 구독할 RSS. alternates는 화면 값이 레이아웃 값을 통째로 덮어써서 여기서 같이 넣어요 */
  feed?: { url: string; title: string };
};

/** 페이지별 canonical, Open Graph, Twitter Card, robots 메타데이터를 일관되게 만들어요. */
export function pageMeta(opts: PageMetaOptions): Metadata {
  const canonical = canonicalPath(opts.path);
  const fullUrl = absUrl(canonical);
  const description = cleanDescription(opts.description);
  // 제목이 길면 사이트 이름을 빼요. 검색 결과에는 사이트 이름이 주소 옆에 따로 나와요.
  // "AX 엔지니어 로드맵"이 이미 있는 제목에는 같은 뜻의 영문 이름을 덧붙이지 않아요.
  const named = opts.title?.endsWith("AX 엔지니어 로드맵");
  const fullTitle = opts.title ? fitTitle(named ? [opts.title] : [`${opts.title} · ${SITE_NAME}`, opts.title]) : HOME_TITLE;
  const image = opts.image ?? DEFAULT_OG_IMAGE;
  const imageAlt = opts.imageAlt ?? (opts.title ? `${opts.title} — ${SITE_NAME}` : SITE_NAME);
  const size = OG_SIZES.find(([prefix]) => image.startsWith(prefix));
  const ogImages = [
    {
      url: absUrl(image),
      alt: imageAlt,
      ...(size ? { width: size[1], height: size[2] } : {}),
    },
  ];

  const baseOg = {
    title: fullTitle,
    description,
    url: fullUrl,
    siteName: SITE_NAME,
    locale: "ko_KR",
    images: ogImages,
  };

  const openGraph: Metadata["openGraph"] =
    opts.type === "article"
      ? {
          ...baseOg,
          type: "article",
          ...(opts.publishedTime ? { publishedTime: isoDate(opts.publishedTime) } : {}),
          ...(opts.modifiedTime ? { modifiedTime: isoDate(opts.modifiedTime) } : {}),
          ...(opts.section ? { section: opts.section } : {}),
          ...(opts.tags?.length ? { tags: opts.tags } : {}),
          authors: [opts.author ?? COPYRIGHT],
        }
      : {
          ...baseOg,
          type: "website",
        };

  return {
    title: { absolute: fullTitle },
    description,
    ...(opts.keywords?.length ? { keywords: opts.keywords } : {}),
    // 페이지가 alternates를 적으면 layout의 값이 통째로 바뀌어서 RSS 주소도 여기에 같이 적어요.
    alternates: { canonical, types: opts.feed ? { "application/rss+xml": [...FEED_TYPES["application/rss+xml"], opts.feed] } : FEED_TYPES },
    openGraph,
    twitter: {
      card: "summary_large_image",
      title: fullTitle,
      description,
      images: [absUrl(image)],
    },
    ...(opts.noindex
      ? { robots: { index: false, follow: true } }
      : {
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
        }),
  };
}

/* ---------- JSON-LD (Schema.org) 도우미 ---------- */

export const ORG_ID = `${SITE_URL}/#organization`;
export const WEBSITE_ID = `${SITE_URL}/#website`;

const providerRef = { "@id": ORG_ID };

export function siteGraphJsonLd() {
  return {
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "Organization",
        "@id": ORG_ID,
        name: SITE_NAME,
        alternateName: [SITE_ALT_NAME, COPYRIGHT],
        url: `${SITE_URL}/`,
        logo: {
          "@type": "ImageObject",
          url: absUrl("/brand/icon-512.png"),
          width: 512,
          height: 512,
        },
        email: CONTACT,
        sameAs: [REPO_URL],
      },
      {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        url: `${SITE_URL}/`,
        name: SITE_NAME,
        // 구글이 name을 쓰지 않을 때 앞에서부터 고르는 이름이에요
        alternateName: ["AI/AX 엔지니어 로드맵", "AX 엔지니어 로드맵", SITE_ALT_NAME],
        description: DEFAULT_DESCRIPTION,
        inLanguage: "ko-KR",
        publisher: providerRef,
      },
    ],
  };
}

/** 빵 부스러기예요. 같은 화면의 위치를 가리키는 # 주소는 따로 열리는 페이지가 아니라서 빼요. */
export function breadcrumbJsonLd(items: Array<[string, string?]>) {
  const pages = items.filter(([, href]) => !href?.includes("#"));
  // 구글은 항목이 둘 이상이어야 읽어요. 메뉴의 첫 화면은 사이트 이름을 앞에 둬요.
  const list: Array<[string, string?]> = pages.length > 1 ? pages : [[SITE_NAME, "/"], ...pages];
  return {
    "@context": "https://schema.org",
    "@type": "BreadcrumbList",
    itemListElement: list.map(([name, href], idx) => ({
      "@type": "ListItem",
      position: idx + 1,
      name,
      ...(href ? { item: absUrl(href) } : {}),
    })),
  };
}

export function courseJsonLd(opts: {
  name: string;
  description: string;
  path: string;
  educationalLevel?: string;
  items?: Array<{ name: string; path: string }>;
}) {
  return {
    "@context": "https://schema.org",
    "@type": "Course",
    name: opts.name,
    description: cleanDescription(opts.description, 300),
    url: absUrl(opts.path),
    inLanguage: "ko",
    isAccessibleForFree: true,
    license: LICENSE_URL,
    provider: providerRef,
    ...(opts.educationalLevel ? { educationalLevel: opts.educationalLevel } : {}),
    ...(opts.items?.length
      ? {
          hasPart: opts.items.slice(0, 50).map((item) => ({
            "@type": "LearningResource",
            name: item.name,
            url: absUrl(item.path),
          })),
        }
      : {}),
  };
}

export function learningResourceJsonLd(opts: {
  name: string;
  description: string;
  path: string;
  image?: string;
  educationalLevel?: string;
  datePublished?: string | null;
  dateModified?: string | null;
  teaches?: string;
  isPartOfName?: string;
  isPartOfPath?: string;
  keywords?: string[];
}) {
  return {
    "@context": "https://schema.org",
    "@type": "LearningResource",
    name: opts.name,
    description: cleanDescription(opts.description, 300),
    url: absUrl(opts.path),
    inLanguage: "ko",
    isAccessibleForFree: true,
    license: LICENSE_URL,
    provider: providerRef,
    author: providerRef,
    image: absUrl(opts.image ?? DEFAULT_OG_IMAGE),
    ...(opts.educationalLevel ? { educationalLevel: opts.educationalLevel } : {}),
    ...(opts.datePublished ? { datePublished: isoDate(opts.datePublished) } : {}),
    ...(opts.dateModified ? { dateModified: isoDate(opts.dateModified) } : {}),
    ...(opts.teaches ? { teaches: opts.teaches } : {}),
    ...(opts.isPartOfName && opts.isPartOfPath
      ? {
          isPartOf: {
            "@type": "Course",
            name: opts.isPartOfName,
            url: absUrl(opts.isPartOfPath),
          },
        }
      : {}),
    ...(opts.keywords?.length ? { keywords: opts.keywords.join(", ") } : {}),
  };
}

export function articleJsonLd(opts: {
  type?: "Article" | "TechArticle" | "BlogPosting";
  headline: string;
  description: string;
  path: string;
  image?: string;
  datePublished?: string | null;
  dateModified?: string | null;
  section?: string;
  keywords?: string[];
  author?: { name: string; url: string };
}) {
  return {
    "@context": "https://schema.org",
    "@type": opts.type ?? "TechArticle",
    headline: opts.headline,
    description: cleanDescription(opts.description, 300),
    url: absUrl(opts.path),
    mainEntityOfPage: { "@type": "WebPage", "@id": absUrl(opts.path) },
    inLanguage: "ko",
    isAccessibleForFree: true,
    license: LICENSE_URL,
    author: opts.author ? { "@type": "Person", ...opts.author } : providerRef,
    publisher: providerRef,
    image: absUrl(opts.image ?? DEFAULT_OG_IMAGE),
    ...(opts.datePublished ? { datePublished: isoDate(opts.datePublished) } : {}),
    ...(opts.dateModified ? { dateModified: isoDate(opts.dateModified) } : {}),
    ...(opts.section ? { articleSection: opts.section } : {}),
    ...(opts.keywords?.length ? { keywords: opts.keywords.join(", ") } : {}),
  };
}

export function collectionPageJsonLd(opts: {
  name: string;
  description: string;
  path: string;
  items?: Array<{ name: string; path: string }>;
}) {
  return {
    "@context": "https://schema.org",
    "@type": "CollectionPage",
    name: opts.name,
    description: cleanDescription(opts.description, 300),
    url: absUrl(opts.path),
    inLanguage: "ko",
    isPartOf: { "@id": WEBSITE_ID },
    ...(opts.items?.length
      ? {
          mainEntity: {
            "@type": "ItemList",
            numberOfItems: opts.items.length,
            itemListElement: opts.items.slice(0, 50).map((item, idx) => ({
              "@type": "ListItem",
              position: idx + 1,
              name: item.name,
              url: absUrl(item.path),
            })),
          },
        }
      : {}),
  };
}

export function definedTermSetJsonLd(opts: {
  name: string;
  description: string;
  path: string;
  terms: Array<{ name: string; description: string; id: string }>;
}) {
  const base = absUrl(opts.path);
  return {
    "@context": "https://schema.org",
    "@type": "DefinedTermSet",
    name: opts.name,
    description: cleanDescription(opts.description, 300),
    url: base,
    inLanguage: "ko",
    hasDefinedTerm: opts.terms.map((t) => ({
      "@type": "DefinedTerm",
      name: t.name,
      description: cleanDescription(t.description, 240),
      url: `${base}#${t.id}`,
      inDefinedTermSet: base,
    })),
  };
}

export function webAppJsonLd(opts: {
  name: string;
  description: string;
  path: string;
}) {
  return {
    "@context": "https://schema.org",
    "@type": "WebApplication",
    name: opts.name,
    description: cleanDescription(opts.description, 300),
    url: absUrl(opts.path),
    applicationCategory: "EducationalApplication",
    operatingSystem: "Web Browser",
    inLanguage: "ko",
    isAccessibleForFree: true,
    license: LICENSE_URL,
    offers: {
      "@type": "Offer",
      price: "0",
      priceCurrency: "KRW",
    },
    provider: providerRef,
  };
}
