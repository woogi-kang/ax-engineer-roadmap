import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { roadmap, readRm, sections } from "@/lib/roadmap";
import { PageHead, SecHead } from "@/components/ui";
import LibTiles from "@/components/LibTiles";
import { TEMPLATE_DESC } from "./desc";
import "../library.css";

export const metadata: Metadata = { title: "실무 템플릿" };

export default function TemplatesPage() {
  const r = roadmap();
  const whens = [...new Set(r.templates.map((t) => t.when))];
  return (
    <>
      <PageHead crumb={[["사례·자료", "/cases/"], ["실무 템플릿"]]} title="실무 템플릿" lede="업무를 바꿀 때 빠뜨리기 쉬운 판단과 책임을 확인하는 양식이에요. 업무 위험과 규모에 맞게 줄여 써요." />
      <LibTiles on="templates" />
      {whens.map((w, k) => (
        <section key={w} className="lb-when">
          <SecHead
            title={
              <>
                <span className="lb-wn">{k + 1}</span>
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
