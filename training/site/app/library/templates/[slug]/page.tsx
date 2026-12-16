import type { Metadata } from "next";
import Link from "next/link";
import { ChevronLeft, ChevronRight, Download } from "lucide-react";
import { roadmap, readRm, ghBlob, sections } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { PageHead, SecHead } from "@/components/ui";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { TEMPLATE_DESC } from "../desc";
import "../../library.css";

type Params = { params: Promise<{ slug: string }> };
export const dynamicParams = false;
const get = (slug: string) => {
  const t = roadmap().templates.find((x) => x.slug === slug);
  if (!t) throw new Error(`없는 템플릿 ${slug}`);
  return t;
};
export function generateStaticParams() {
  return roadmap().templates.map((t) => ({ slug: t.slug }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const t = get((await params).slug);
  const desc = TEMPLATE_DESC[t.slug] || `AX 프로젝트 실무에서 바로 복사해 쓸 수 있는 '${t.t}' 마크다운 양식이에요.`;
  return pageMeta({
    path: `/library/templates/${t.slug}/`,
    title: `${t.t} · 실무 템플릿`,
    description: desc,
    type: "article",
    section: "실무 템플릿",
    keywords: [t.t, "AX 실무 템플릿", "마크다운 양식", "AI 업무 설계"],
  });
}

export default async function TemplatePage({ params }: Params) {
  const t = get((await params).slug);
  const all = roadmap().templates;
  const k = all.findIndex((x) => x.slug === t.slug);
  const prev = all[k - 1];
  const next = all[k + 1];
  const raw = readRm(t.path);
  // 양식 원문은 제목 줄만 빼고 그대로 보여 줘요(원문 첫 문단도 양식의 일부예요).
  const html = await renderRoadmapMd(t.path, raw.replace(/^# .+\n+/m, ""));
  const heads = sections(raw).map((s) => s.title);
  const slugOf = (h: string) =>
    h
      .toLowerCase()
      .replace(/[^\p{L}\p{N}\s-]/gu, "")
      .trim()
      .replace(/\s/g, "-");
  const same = all.filter((x) => x.when === t.when && x.slug !== t.slug);
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["실무 템플릿", "/library/templates/"],
            [t.t, `/library/templates/${t.slug}/`],
          ]),
          articleJsonLd({
            type: "TechArticle",
            headline: t.t,
            description: TEMPLATE_DESC[t.slug] || `AX 실무용 '${t.t}' 양식이에요.`,
            path: `/library/templates/${t.slug}/`,
            section: "실무 템플릿",
            keywords: [t.t, "AX 템플릿", "실무 양식"],
          }),
        ]}
      />
      <PageHead
        crumb={[["사례·자료", "/cases/"], ["실무 템플릿", "/library/templates/"], [t.t]]}
        title={t.t}
        lede={TEMPLATE_DESC[t.slug]}
        acts={
          <>
            <CopyText text={raw} label="마크다운 복사" className="btn pri" />
            <a className="btn" href={`data:text/markdown;charset=utf-8,${encodeURIComponent(raw)}`} download={`${t.slug}.md`}>
              <Download aria-hidden="true" />
              .md 파일 받기
            </a>
          </>
        }
      />
      <dl className="lb-sum">
        {t.when && (
          <div>
            <dt>언제 쓰나요</dt>
            <dd>{t.when}</dd>
          </div>
        )}
        {same.length > 0 && (
          <div>
            <dt>같은 때 쓰는 양식</dt>
            <dd>
              {same.map((s, n) => (
                <span key={s.slug}>
                  {n > 0 && " · "}
                  <Link className="lk" href={`/library/templates/${s.slug}/`}>
                    {s.t}
                  </Link>
                </span>
              ))}
            </dd>
          </div>
        )}
      </dl>
      <section className="sec">
        <SecHead title="양식" right={<a href={ghBlob(t.path)}>원문</a>} />
        <nav className="chips lb-toc" aria-label="양식 항목">
          {heads.map((h) => (
            <a key={h} className="chip lb-chip" href={`#${slugOf(h)}`}>
              {h}
            </a>
          ))}
        </nav>
        <article className="prose lb-body" dangerouslySetInnerHTML={{ __html: html }} />
      </section>
      <nav className="pn" aria-label="이전, 다음 양식">
        {prev ? (
          <Link href={`/library/templates/${prev.slug}/`}>
            <ChevronLeft className="i" aria-hidden="true" />
            <span>
              <small>이전 양식</small>
              <b>{prev.t}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
        {next ? (
          <Link className="r" href={`/library/templates/${next.slug}/`}>
            <ChevronRight className="i" aria-hidden="true" />
            <span>
              <small>다음 양식</small>
              <b>{next.t}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
      </nav>
    </>
  );
}
