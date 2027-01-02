import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { problemCases } from "@/lib/cases";
import { PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "../projects/projects.css";

export const metadata: Metadata = pageMeta({
  path: "/lectures/cases/",
  title: "문제 해결 사례 · 고장 난 앱을 켜서 원인 찾고 고치기",
  description: "트래픽이 몰릴 때 느려지는 쇼핑몰처럼 실무에서 만나는 문제를 내 컴퓨터에서 재현해요. 증상을 재고, 원인을 찾아 고치고, 다시 만든다면 어떤 구조로 할지 정해요.",
  keywords: ["문제 해결 사례", "트래픽 처리", "성능 개선", "장애 원인 분석", "백엔드 특강"],
});

export default function CasesPage() {
  return (
    <>
      <JsonLd data={[breadcrumbJsonLd([["개발 기초", "/lectures/"], ["문제 해결 사례", "/lectures/cases/"]])]} />
      <PageHead
        crumb={[["개발 기초", "/lectures/"], ["문제 해결 사례"]]}
        title="문제 해결 사례"
        lede="고장 난 앱을 내 컴퓨터에서 켜고, 원인을 찾아 고친 다음, 다시 만든다면 어떤 구조로 할지 정해요."
      />
      <ul className="rows" id="proj-list">
        {problemCases().map((c) => (
          <li key={c.dir}>
            <Link className="row" href={`/lectures/cases/${c.dir}/`}>
              <span className="tx">
                <b>{c.title}</b>
                <span>{c.summary}</span>
              </span>
              <span className="lv pj-lv" data-lv={c.level}>{c.level}</span>
              <span className="pj-n">{c.hours}시간</span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
