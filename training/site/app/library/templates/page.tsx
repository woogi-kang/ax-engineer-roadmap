import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { roadmap, readRm } from "@/lib/roadmap";
import { TEMPLATES, TEMPLATE_GROUPS } from "@/lib/library-show";
import { Ic, PageHead } from "@/components/ui";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import LibraryTabs from "@/components/LibraryTabs";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "../library.css";

const DESC = "업무 발굴 카드, 유스케이스 스코어카드, 실행 계약서, 실험 카드, 근거 원장 등 AX 프로젝트에서 바로 복사해 쓰는 실무 마크다운 템플릿이에요.";

export const metadata: Metadata = pageMeta({
  path: "/library/templates/",
  title: "AX 실무 템플릿 · AI 프로젝트 마크다운 양식",
  description: DESC,
  keywords: ["AX 실무 템플릿", "AI 프로젝트 양식", "유스케이스 스코어카드", "실행 계약서", "실험 카드"],
});

export default function TemplatesPage() {
  const r = roadmap();
  const byId = new Map(r.templates.map((t) => [t.slug, t]));
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["실무 템플릿", "/library/templates/"],
          ]),
          collectionPageJsonLd({
            name: "AX 실무 템플릿",
            description: DESC,
            path: "/library/templates/",
            items: r.templates.map((t) => ({ name: t.t, path: `/library/templates/${t.slug}/` })),
          }),
        ]}
      />
      <PageHead title="템플릿" lede={`복사해서 바로 채워 쓰는 양식 ${r.templates.length}개예요.`} />
      <LibraryTabs on="templates" />
      {TEMPLATE_GROUPS.map((g) => (
        <section key={g.t} className="lb-group">
          <h2>{g.t}</h2>
          <ul className="rows">
            {g.ids.map((slug) => {
              const t = byId.get(slug)!;
              return (
                <li key={slug} className="lb-tp">
                  <Link className="row lb-tplc" href={`/library/templates/${slug}/`}>
                    <span className="ib">
                      <Ic n={TEMPLATES[slug].ic} />
                    </span>
                    <span className="tx">
                      <b>{t.t}</b>
                      <span>{TEMPLATES[slug].s}</span>
                    </span>
                    <span className="lb-cs lb-d" />
                    <ChevronRight className="go lb-d" aria-hidden="true" />
                  </Link>
                  <CopyText text={readRm(t.path)} className="lb-copy lb-d" label="복사" done="복사했어요" />
                </li>
              );
            })}
          </ul>
        </section>
      ))}
      <p className="lb-note">
        양식을 채우기 전에 <Link className="lk" href="/library/failures/#캡스톤-설계에-쓰는-점검표">여덟 가지 점검 질문</Link>에 먼저 답하면 빠뜨리는 것이 줄어요.
      </p>
    </>
  );
}
