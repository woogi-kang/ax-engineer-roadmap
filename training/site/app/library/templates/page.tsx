import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { roadmap, readRm, sections } from "@/lib/roadmap";
import { PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import LibTiles from "@/components/LibTiles";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import { TEMPLATE_DESC } from "./desc";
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
  const whens = [...new Set(r.templates.map((t) => t.when))];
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
      <PageHead crumb={[["사례·자료", "/cases/"], ["실무 템플릿"]]} title="실무 템플릿" lede="업무를 바꿀 때 빠뜨리기 쉬운 판단과 책임을 확인하는 양식이에요. 업무 위험과 규모에 맞게 줄여 써요." />
      <LibTiles on="templates" />
      {whens.map((w, k) => (
        <section key={w} className="lb-when">
          <SecHead
            title={
              <>
                {w && <span className="lb-wn">{k + 1}</span>}
                {w || "그 밖의 양식"}
              </>
            }
          />
          <ul className="rows">
            {r.templates
              .filter((t) => t.when === w)
              .map((t) => (
                <li key={t.slug}>
                  <Link className="row lb-tplc" href={`/library/templates/${t.slug}/`}>
                    <span className="tx">
                      <b>{t.t}</b>
                      {TEMPLATE_DESC[t.slug] && <span>{TEMPLATE_DESC[t.slug]}</span>}
                    </span>
                    <span className="meta">항목 {sections(readRm(t.path)).length}개</span>
                    <ChevronRight className="go" aria-hidden="true" />
                  </Link>
                </li>
              ))}
          </ul>
        </section>
      ))}
      <section className="sec">
        <SecHead title="함께 쓰는 점검표" />
        <ul className="rows">
          <li>
            <Link className="row" href="/library/failures/#캡스톤-설계에-쓰는-점검표">
              <span className="tx">
                <b>캡스톤 설계 점검표</b>
                <span>공개 실패·중단 사례에서 뽑은 여덟 질문이에요. 답은 업무 실행 규칙과 실험 카드에 옮겨요.</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        </ul>
      </section>
    </>
  );
}
