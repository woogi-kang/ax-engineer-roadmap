import type { Metadata } from "next";
import Link from "next/link";
import { ChevronLeft, ChevronRight, Download } from "lucide-react";
import { roadmap, readRm, ghBlob, sections } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { PageHead, SecHead } from "@/components/ui";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { changedOn } from "@/lib/lastmod";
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
    title: `${t.t} · AX 실무 템플릿`,
    description: joinDescription([desc, "AX 프로젝트에서 복사해 쓰는 무료 마크다운 양식이에요."]),
    modifiedTime: changedOn(t.path),
    type: "article",
    section: "실무 템플릿",
    keywords: [t.t, "AX 실무 템플릿", "마크다운 양식", "AI 업무 설계"],
  });
}

/** 사례 양식의 빈칸 예시. 화면에만 보이고 복사하는 원문에는 들어가지 않아요. */
const EG: Record<string, string> = {
  "실제 / 익명화 / 시뮬레이션": "시뮬레이션",
  "공개 가능한 범위": "처리 건수와 시간만, 고객 이름은 빼고",
  "확인한 사실": "반품 문의가 하루 40건 들어온다",
  "가설·미확인": "절반은 정해진 답으로 끝날 것 같다",
  "문제": "주문을 찾느라 답이 늦다",
  "주요 사용자": "상담원 5명",
  "업무 책임자": "고객지원 팀장",
  "현재 기준선": "하루 40건, 건당 12분",
  "실패 시 예상 피해": "잘못 안내한 고객이 반품 기한을 넘긴다",
  "데이터 계약": "주문 번호와 접수일은 비어 있으면 안 된다",
  "업무 실행 규칙": "AI는 초안만 쓰고 발송하지 않는다",
  "시스템 통합": "주문 조회만 연결",
  "자율성": "제안까지만",
  "권한·승인": "환불은 팀장이 승인",
  "평가": "지난 문의 60건으로 채점",
  "관측성": "입력, 결과, 승인한 사람을 기록",
  "복구": "오안내가 1건 나오면 자동 안내를 끈다",
  "사용자 검수": "상담원 2명이 일주일 사용",
  "교육·지원": "30분 설명과 질문 채널",
  "수정 부담": "초안 10개 중 3개를 고쳤다",
  "기존 절차": "한 달 동안 함께 유지",
  "운영 책임": "고객지원 팀장",
};

export default async function TemplatePage({ params }: Params) {
  const t = get((await params).slug);
  const all = roadmap().templates;
  const k = all.findIndex((x) => x.slug === t.slug);
  const prev = all[k - 1];
  const next = all[k + 1];
  const raw = readRm(t.path);
  // 양식 원문은 제목 줄만 빼고 그대로 보여 줘요(원문 첫 문단도 양식의 일부예요).
  // 빈 코드 칸과 빈 표 줄은 화면에서만 채워 넣을 자리로 바꿔 보여 줘요. 복사하는 원문은 그대로예요.
  // 사례 양식의 0번은 저장소에 올릴 때만 써서 화면에서는 맨 뒤로 보내요.
  const zero = t.slug === "case-study-template" ? (/## 0\.[\s\S]*?(?=\n## 1\.)/.exec(raw)?.[0] ?? "") : "";
  const shown = zero ? `${raw.replace(zero, "")}\n\n${zero}` : raw;
  const html = (await renderRoadmapMd(t.path, shown.replace(/^# .+\n+/m, "").replace(/```text\n([^`]*?→[^`]*?)```/g, (_, x: string) =>
    `<ol class="lb-blankflow">${x.trim().split("\n").map((l) => `<li>${l.replace("→", "").trim() || "<i>할 일</i>"}</li>`).join("")}</ol>`)))
    .replace(/<li>\s*<\/li>/g, '<li class="lb-blank"></li>')
    .replace(/<li>([^<:]+):\s*<\/li>/g, (all, k: string) => (zero && EG[k] ? `<li>${k}:<i class="lb-eg">예: ${EG[k]}</i></li>` : all))
    .replace(/(<h2 id="0-[^"]*">)([\s\S]*)$/, (all, h: string, body: string) => (zero ? `<details class="lb-zero"><summary>이 저장소에 사례를 올릴 때만 채우는 항목</summary>${h}${body}</details>` : all));
  const heads = sections(shown).map((s) => s.title);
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
            dateModified: changedOn(t.path),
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
            <CopyText text={raw} label="양식 복사" className="btn pri" />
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
        <SecHead title="채울 항목" right={<a href={ghBlob(t.path)}>원문</a>} />
        <p className="lb-note lb-lead">
          복사한 글은 노션이나 깃허브처럼 마크다운을 읽는 곳에 붙여 넣어 채워요.
          {t.slug === "case-study-template" && <> 맨 뒤의 0번은 이 저장소에 사례를 올릴 때만 채워요. 완성한 모습은 <Link className="lk" href="/library/cases/beauty-d2c-voc/">업무 사례</Link>에서 봐요.</>}
        </p>
        <div className="lb-form">
          <nav className="lb-toc" aria-label="양식 항목">
            {heads.map((h) => (
              <a key={h} href={`#${slugOf(h)}`}>
                {h}
              </a>
            ))}
          </nav>
          <article className="prose lb-body lb-sheet" dangerouslySetInnerHTML={{ __html: html }} />
        </div>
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
