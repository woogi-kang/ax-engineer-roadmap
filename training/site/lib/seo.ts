import type { Metadata } from "next";
import { CONTACT, COPYRIGHT, NAME } from "./site";

export const SITE_URL = "https://axroadmap.com";
export const SITE_NAME = NAME;
export const SITE_ALT_NAME = "풀스택 AI/AX 엔지니어";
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

/** 설명 문장에서 줄바꿈·여분 공백을 정리하고 적정 길이로 다듬어요. */
export function cleanDescription(text: string | undefined, maxLen = 160): string {
  const normalized = (text ?? "").replace(/\s+/g, " ").trim();
  if (!normalized) return DEFAULT_DESCRIPTION;
  if (normalized.length <= maxLen) return normalized;
  return `${normalized.slice(0, maxLen - 1).trimEnd()}…`;
}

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
};

/** 페이지별 canonical, Open Graph, Twitter Card, robots 메타데이터를 일관되게 만들어요. */
export function pageMeta(opts: PageMetaOptions): Metadata {
  const canonical = canonicalPath(opts.path);
  const fullUrl = absUrl(canonical);
  const description = cleanDescription(opts.description);
  const fullTitle = opts.title ? `${opts.title} · ${SITE_NAME}` : `${SITE_NAME} · ${SITE_ALT_NAME}`;
  const image = opts.image ?? DEFAULT_OG_IMAGE;
  const imageAlt = opts.imageAlt ?? (opts.title ? `${opts.title} — ${SITE_NAME}` : SITE_NAME);
  const isDefaultOg = image === DEFAULT_OG_IMAGE;
  const ogImages = [
    {
      url: absUrl(image),
      alt: imageAlt,
      ...(isDefaultOg ? { width: 1200, height: 630 } : {}),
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
          ...(opts.publishedTime ? { publishedTime: opts.publishedTime } : {}),
          ...(opts.modifiedTime ? { modifiedTime: opts.modifiedTime } : {}),
          ...(opts.section ? { section: opts.section } : {}),
          ...(opts.tags?.length ? { tags: opts.tags } : {}),
          authors: [COPYRIGHT],
        }
      : {
          ...baseOg,
          type: "website",
        };

  return {
    ...(opts.title ? { title: opts.title } : {}),
    description,
    ...(opts.keywords?.length ? { keywords: opts.keywords } : {}),
    alternates: { canonical },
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
        alternateName: SITE_ALT_NAME,
        description: DEFAULT_DESCRIPTION,
        inLanguage: "ko-KR",
        publisher: providerRef,
        potentialAction: {
          "@type": "SearchAction",
          target: {
            "@type": "EntryPoint",
            urlTemplate: `${SITE_URL}/?q={search_term_string}`,
          },
          "query-input": "required name=search_term_string",
        },
      },
    ],
  };
}

export function breadcrumbJsonLd(items: Array<[string, string?]>) {
  const list: Array<[string, string?]> =
    items[0]?.[1] === "/" ? items : [["홈", "/"], ...items];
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
    ...(opts.datePublished ? { datePublished: opts.datePublished } : {}),
    ...(opts.dateModified ? { dateModified: opts.dateModified } : {}),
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
    author: providerRef,
    publisher: providerRef,
    image: absUrl(opts.image ?? DEFAULT_OG_IMAGE),
    ...(opts.datePublished ? { datePublished: opts.datePublished } : {}),
    ...(opts.dateModified ? { dateModified: opts.dateModified } : {}),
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
