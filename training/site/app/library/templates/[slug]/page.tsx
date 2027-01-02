import type { Metadata } from "next";
import Link from "next/link";
import { Check, UserRound } from "lucide-react";
import { roadmap, readRm, ghBlob, sections } from "@/lib/roadmap";
import { renderRoadmapMd, uniqueIds } from "@/lib/markdown";
import { TEMPLATES, TEMPLATE_GROUPS, headIcon } from "@/lib/library-show";
import { Fold, LibHead, LibRead, PrevNext, Sec } from "@/components/LibShow";
import { Ic } from "@/components/ui";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { changedOn } from "@/lib/lastmod";
import LibToc from "@/components/LibToc";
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

/** 두 칸 표의 빈칸에 보여 주는 안내. 화면에만 보이고 복사하는 원문에는 들어가지 않아요. */
const HINT: Record<string, string> = {
  "문서 이름·버전": "어느 업무의 몇 번째 규칙인가요",
  "업무 목적": "무엇이 끝나면 성공인가요",
  "주요 사용자": "결과를 받아서 쓰는 사람",
  "업무 책임자": "결과를 책임지는 사람",
  "데이터 소유자": "자료를 써도 되는지 정하는 사람",
  "기술 운영자": "멈추고 되돌리는 사람",
  "승인자": "실행을 허락하는 사람",
  "보안·정책 책임자": "지킬 규칙을 정하는 사람",
  "업무 이름": "동료가 알아듣는 이름",
  "작성일": "적은 날",
  "작성자": "적은 사람",
  "시작 신호": "무엇이 오면 일이 시작되나요",
  "종료 상태": "어떻게 되면 끝난 건가요",
  "확인한 사실": "직접 보거나 물어서 안 것",
  "가설·미확인": "아직 확인하지 못한 것",
  "실험 이름": "무엇을 바꿔 보는지",
  "기간": "시작하는 날과 끝내는 날",
  "책임자": "계속할지 정하는 사람",
  "관련 업무": "어느 업무에서 해 보나요",
  "관련 업무 실행 규칙": "함께 지킬 규칙 문서",
};

/** 여러 칸 표의 칸 이름에 붙이는 안내. 빈 줄만 있는 표는 칸 이름을 목록으로 보여 줘요. */
const COL: Record<string, string> = {
  "입력": "무엇을 받나요",
  "출처": "어디에서 온 자료인가요",
  "필수": "없으면 멈춰야 하나요",
  "최신성": "얼마나 새것이어야 하나요",
  "누락·오류 처리": "비어 있거나 틀리면 어떻게 하나요",
  "민감도": "개인정보나 비밀이 들어 있나요",
  "출력": "무엇을 만들어 내나요",
  "형식·스키마": "어떤 모양으로 내보내나요",
  "품질 기준": "어떠면 받아들이나요",
  "다음 사용자·시스템": "누가 이어서 쓰나요",
  "지표": "무엇을 재나요",
  "기준선": "바꾸기 전 값은 얼마인가요",
  "목표·판정 기준": "얼마면 계속하나요",
  "측정 방법": "어떻게 재나요",
  "수치": "적을 숫자와 단위",
  "기간": "언제부터 언제까지인가요",
  "분모·표본": "몇 건 가운데인가요",
  "계산": "어떻게 셈했나요",
  "제외": "무엇을 뺐나요",
  "결정": "무엇으로 정했나요",
  "대안": "다른 방법은 무엇이었나요",
  "선택 이유": "왜 이것을 골랐나요",
  "위험": "무엇이 잘못될 수 있나요",
  "근거": "무엇을 보고 알았나요",
};

/** 업무 실행 규칙의 권한 칸을 채운 예시(1이면 AI, 2이면 사람) */
const PERMIT: [string, 1 | 2][] = [["읽기", 1], ["분류와 초안", 1], ["제안", 1], ["상태 바꾸기", 2], ["밖으로 보내기", 2]];

const slugOf = (h: string) =>
  h
    .toLowerCase()
    .replace(/[^\p{L}\p{N}\s-]/gu, "")
    .trim()
    .replace(/\s/g, "-");

/** 글을 덩이(빈 줄 사이)로 나눠요. 코드 칸 안의 빈 줄은 나누지 않아요. */
function chunks(md: string) {
  const out: string[] = [];
  let cur: string[] = [];
  let code = false;
  for (const line of md.split("\n")) {
    if (/^```/.test(line)) code = !code;
    if (!line.trim() && !code) {
      if (cur.length) out.push(cur.join("\n"));
      cur = [];
    } else cur.push(line);
  }
  if (cur.length) out.push(cur.join("\n"));
  return out;
}
/** 적는 칸(표, 목록, 흐름, 인용) */
const isField = (x: string) => /^(\||- |```|> )/.test(x);

/** 양식 원문을 화면에 맞게 다듬어요: 빈칸 안내, 끝의 콜론 빼기, 흐름 그림 */
const dress = (md: string, eg: boolean) =>
  md
    .replace(/```text\n([^`]*?→[^`]*?)```/g, (_, x: string) => `<ol class="lb-blankflow">${x.trim().split("\n").map((l) => `<li>${l.replace("→", "").trim() || "<i>할 일</i>"}</li>`).join("")}</ol>`)
    .replace(/^\|(.+\|.+\|.+)\|\n\|[-| :]+\|\n\|[ |]+\|$/gm, (_, x: string) =>
      x
        .split("|")
        .map((c) => c.trim())
        .map((c) => (COL[c] ? `- ${COL[c]} <small>${c}</small>` : `- ${c}`))
        .join("\n"),
    )
    .replace(/^\| (항목) \| 내용 \|$/gm, "| $1 | 적을 내용 |")
    .replace(/^\| ([^|]+?) \|\s*\|$/gm, (all, k: string) => (HINT[k] ? `| ${k} | ${HINT[k]} |` : all))
    .replace(/^- \[ \] /gm, "- ")
    .replace(/^-\s*$/gm, "- 여기에 적어요")
    .replace(/^- (.+):\s*$/gm, (_, k: string) => (eg && EG[k] ? `- ${k} <small>예: ${EG[k]}</small>` : `- ${k}`));

export default async function TemplatePage({ params }: Params) {
  const t = get((await params).slug);
  const show = TEMPLATES[t.slug];
  const all = TEMPLATE_GROUPS.flatMap((g) => g.ids).map(get);
  const k = all.findIndex((x) => x.slug === t.slug);
  const link = (x?: (typeof all)[number]) => x && { t: x.t, h: `/library/templates/${x.slug}/` };
  const raw = readRm(t.path);
  const isCase = t.slug === "case-study-template";
  const html = (md: string) => renderRoadmapMd(t.path, dress(md, isCase));

  // 원문 첫 문단은 "쓰는 방법", 작성 예시와 저장소에만 쓰는 0번 항목은 맨 뒤의 접는 줄로 보내요.
  // 항목마다 첫 적는 칸까지만 바로 보이고 나머지 칸은 접어 둬요. 복사하는 원문은 그대로예요.
  const intro = raw.replace(/^# .+\n+/m, "").split(/\n(?=## )|^(?=## )/m)[0].trim();
  const secs = sections(raw);
  const isLast = (h: string) => /^작성 예시/.test(h) || (isCase && /^0\./.test(h));
  const main = await Promise.all(
    secs
      .filter((s) => !isLast(s.title))
      .map(async (s) => {
        const parts = chunks(s.body);
        const n = parts.findIndex(isField) + 1;
        const permit = t.slug === "execution-contract" && /^5\./.test(s.title);
        const [front, back] = permit ? [[], parts] : [parts.slice(0, n || undefined), n ? parts.slice(n) : []];
        const title = permit ? "5. 권한" : s.title;
        return { title, id: slugOf(s.title), t: title.replace(/^\d+\.\s*/, ""), permit, front: front.length ? await html(front.join("\n\n")) : "", back: back.length ? await html(back.join("\n\n")) : "" };
      }),
  );
  const last = await Promise.all(secs.filter((s) => isLast(s.title)).map(async (s) => ({ title: /^0\./.test(s.title) ? "이 저장소에 사례를 올릴 때만 채우는 항목" : "작성 예시", body: await html(s.body) })));
  // 화면에 놓는 순서대로 id를 맞춰요. 차례가 가리키는 항목 제목이 먼저예요
  const ids = new Set(main.map((s) => s.id));
  for (const s of main) {
    s.front = uniqueIds(s.front, ids);
    s.back = uniqueIds(s.back, ids);
  }
  const introHtml = intro ? uniqueIds(await html(intro), ids) : "";
  for (const s of last) s.body = uniqueIds(s.body, ids);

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
      <LibRead
        toc
        crumb={[["사례·자료", "/cases/"], ["템플릿", "/library/templates/"]]}
        head={<LibHead title={t.t} lede={show.lede} />}
        aside={<LibToc items={main.map((s) => ({ id: s.id, t: s.t }))} />}
      >
        <div className="lb-acts">
          <CopyText text={raw} label="양식 복사" className="btn pri lb-b48" />
          <a className="btn weak lb-b48" href={`data:text/markdown;charset=utf-8,${encodeURIComponent(raw)}`} download={`${t.slug}.md`}>
            파일로 받기
          </a>
        </div>
        <ul className="lb-ov">
          {main.map((s) => (
            <li key={s.id}>
              <a href={`#${encodeURIComponent(s.id)}`}>
                <Ic n={headIcon(s.t)} />
                {s.t}
              </a>
            </li>
          ))}
        </ul>
        {main.map((s) => (
          <Sec key={s.id} id={s.id} title={s.title} sub={s.permit ? "반품 안내 업무를 채운 예시예요." : undefined}>
            {s.permit && (
              <ul className="lb-permit">
                {PERMIT.map(([a, who]) => (
                  <li key={a} className={who === 2 ? "is-human" : undefined}>
                    <span>{a}</span>
                    <b>
                      {who === 1 ? <Check aria-hidden="true" /> : <UserRound aria-hidden="true" />}
                      {who === 1 ? "AI가 해요" : "사람이 승인해요"}
                    </b>
                  </li>
                ))}
              </ul>
            )}
            {s.front && <div className="prose lb-sheet" dangerouslySetInnerHTML={{ __html: s.front }} />}
            {s.back && (
              <Fold title={s.permit ? "권한을 적을 칸" : "더 적을 칸"}>
                <div className="prose lb-sheet" dangerouslySetInnerHTML={{ __html: s.back }} />
              </Fold>
            )}
          </Sec>
        ))}
        {(introHtml || last.length > 0) && (
          <div className="lb-folds sec">
            {introHtml && (
              <Fold title="쓰는 방법">
                <div className="prose lb-sheet" dangerouslySetInnerHTML={{ __html: introHtml }} />
              </Fold>
            )}
            {last.map((x) => (
              <Fold key={x.title} title={x.title}>
                <div className="prose lb-sheet" dangerouslySetInnerHTML={{ __html: x.body }} />
              </Fold>
            ))}
          </div>
        )}
        <p className="lb-note">
          복사한 글은 노션이나 깃허브처럼 마크다운을 읽는 곳에 붙여 넣어요. 옅은 안내 글은 복사되지 않아요.
          {isCase && (
            <>
              {" "}완성한 모습은 <Link className="lk" href="/library/cases/beauty-d2c-voc/">업무 사례</Link>에서 봐요.
            </>
          )}{" "}
          <a className="lk" href={ghBlob(t.path)}>원문</a>
        </p>
        <PrevNext label="이전, 다음 양식" prev={link(all[k - 1])} next={link(all[k + 1])} />
      </LibRead>
    </>
  );
}
