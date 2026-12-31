import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import JsonLd from "@/components/JsonLd";
import PageToc from "@/components/PageToc";
import { Checks, Fold, PlainTable } from "@/components/Parts";
import { Ic, Logo, PageHead, SecHead } from "@/components/ui";
import { stageOf } from "@/lib/course";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { WorkLoop } from "../roadmap/[slug]/RolePictures";
import "../roadmap/[slug]/topic.css";
import "./ax-engineer.css";

// 내용은 roadmap/role-model.md, research/hiring-signals.md, learning-paths/entry-routes.md, README.ko.md의 자주 묻는 질문에 있는 것만 써요.
const TITLE = "AX 엔지니어란? 하는 일과 필요한 역량, 공부 순서";
const DESC = "AX 엔지니어는 회사의 일에서 AI가 도울 부분을 찾아 기존 시스템에 연결하고 결과를 확인하는 엔지니어예요. 하는 일, 필요한 역량, 비전공자와 개발자의 공부 순서를 정리했어요.";

export const metadata: Metadata = pageMeta({
  path: "/ax-engineer/",
  title: TITLE,
  description: DESC,
  type: "article",
  keywords: ["AX 엔지니어", "AX 엔지니어란", "AX 엔지니어 하는 일", "AX 뜻", "AX 엔지니어 역량", "AX 엔지니어 되는 법"],
});

const OWN = [
  ["업무가 막히는 곳을 찾고 기술 범위를 정해요", "업무 목표와 최종 판단은 업무 책임자"],
  ["데이터와 시스템을 잇고 직접 만들어 배포해요", "데이터의 뜻과 기준은 데이터 담당자"],
  ["평가, 권한, 기록, 되돌리는 방법을 만들어요", "보안 예외 승인은 보안·법무 담당자"],
  ["현업이 이어서 쓰도록 넘겨요", "일하는 절차를 바꾸는 결정은 현업 책임자"],
];
const NEED = [
  "Python이나 TypeScript로 프로그램과 API를 만들어요",
  "LLM API, RAG, 에이전트로 업무 도구를 만들어요",
  "Docker로 배포하고 기록을 보며 문제를 풀어요",
  "개발을 모르는 동료와 업무 기준을 맞춰요",
];
const KIND = [
  ["회사 안의 AX 엔지니어", "우리 회사의 업무를 바꿔요", "만든 도구를 현업이 이어서 써요"],
  ["FDE(Forward Deployed Engineer)", "고객사의 문제를 고객과 함께 풀어요", "고객사 시스템에 맞춰 배포해요"],
  ["프리세일즈·기술 제안", "도입하기 전에 기술을 검토해요", "맞는 구성을 제안하고 보여 줘요"],
];
const PATH: { title: string; text: string; courses?: string[]; links?: [title: string, href: string, icon: string][] }[] = [
  { title: "개발 기초", text: "코드를 실행하고 오류를 읽을 수 있을 만큼 익혀요. 개발자라면 건너뛰어도 돼요.", courses: ["terminal-git", "python", "sql"] },
  { title: "AI를 붙이는 기술", text: "모델에 묻고, 자료를 찾아 넣고, 도구를 연결하고, 멈출 곳을 만들어요.", courses: ["llm-prompting", "rag", "mcp", "ai-agent-harness"] },
  { title: "업무를 바꾸는 방법", text: "무엇을 맡기고 무엇을 사람에게 남길지 정하고, 결과를 재요.", links: [["AX 엔지니어링 강의", "/ax/", "layers"], ["회사 일로 해 보는 과제", "/ax/projects/support/", "messages-square"]] },
  { title: "보여 줄 결과물", text: "출처를 달아 답하는 도우미부터 만들고, 승인과 실제 시스템으로 넓혀요.", links: [["첫 프로젝트", "/roadmap/01-safe-assistant/", "flag"], ["업무 사례", "/library/", "briefcase"]] },
];
const FAQ: { q: string; a: string; to?: [string, string] }[] = [
  { q: "AX는 무슨 뜻인가요?", a: "AI Transformation을 줄인 말로, 회사가 일하는 방식을 AI로 바꾸는 것을 가리켜요. 직함과 맡는 범위는 회사마다 달라요.", to: ["역할 모델 읽기", "/roadmap/role-model/"] },
  { q: "비전공자나 비개발자도 될 수 있나요?", a: "업무를 잘 아는 사람은 먼저 업무 기준과 검수를 맡아 참여할 수 있어요. 엔지니어로 옮기려면 코드 실행, 오류 수정, 테스트를 따로 익히고 작은 도우미부터 직접 만들어요.", to: ["내 상황에 맞는 시작점 찾기", "/start/"] },
  { q: "공부를 마치면 취업할 수 있나요?", a: "채용을 약속할 수는 없어요. 기간이나 써 본 도구의 수보다 맡은 일과 확인한 결과로 실력을 보여 줘요. 공고마다 요구하는 경력도 달라서 원문을 함께 봐요.", to: ["채용 공고 보기", "/library/jobs/"] },
  { q: "회사 자료가 없어도 연습할 수 있나요?", a: "네. 첫 프로젝트는 공개 자료와 지어낸 자료만 쓰고 회사 시스템을 바꾸지 않아요. 다만 연습 결과를 실제 회사의 성과라고 말하지 않아요.", to: ["첫 프로젝트 보기", "/roadmap/01-safe-assistant/"] },
];
const TOC = [["what", "맡는 일"], ["end", "일이 끝나는 곳"], ["kind", "비슷한 직무"], ["need", "필요한 역량"], ["path", "공부 순서"], ["faq", "자주 묻는 질문"]].map(([id, text]) => ({ id, text }));

export default function AxEngineerPage() {
  return (
    <div className="axe">
      <JsonLd
        data={[
          breadcrumbJsonLd([["로드맵", "/roadmap/"], ["AX 엔지니어란?", "/ax-engineer/"]]),
          articleJsonLd({ type: "Article", headline: TITLE, description: DESC, path: "/ax-engineer/", section: "직무 이해", keywords: ["AX 엔지니어", "AI Transformation"] }),
        ]}
      />
      <div className="two">
        <div>
          <PageHead
            crumb={[["로드맵", "/roadmap/"], ["AX 엔지니어란?"]]}
            title="AX 엔지니어란?"
            lede="회사의 일에서 AI가 도울 부분을 찾아 기존 시스템에 연결하고, 결과를 확인해서 현업이 이어서 쓰게 만드는 엔지니어예요."
          />

          <section id="what">
            <SecHead title="맡는 일" right={<Link href="/roadmap/role-model/">역할 모델 <ChevronRight aria-hidden /></Link>} />
            <PlainTable head={["AX 엔지니어가 하는 일", "함께 정하는 사람"]} rows={OWN.map(([a, b]) => [<b key="a">{a}</b>, b])} widths={["54%", "46%"]} />
          </section>

          <section className="sec" id="end">
            <SecHead title="일이 끝나는 곳" />
            <p className="sec-sub">프로그램이 돌아가면 끝나는 일이 아니에요. 넘겨받을 사람이 정해져야 끝나요.</p>
            <WorkLoop />
          </section>

          <section className="sec" id="kind">
            <SecHead title="비슷한 직무와 어떻게 다른가요?" />
            <PlainTable head={["직무", "누구의 일인가요", "끝나면"]} rows={KIND.map(([a, b, c]) => [<b key="a">{a}</b>, b, c])} widths={["34%", "33%", "33%"]} />
            <p className="axe-note">같은 이름이라도 회사마다 범위가 달라요. 공고의 직함보다 맡기는 일을 먼저 봐요.</p>
          </section>

          <section className="sec" id="need">
            <SecHead title="필요한 역량" right={<Link href="/library/jobs/">채용 공고 <ChevronRight aria-hidden /></Link>} />
            <Checks items={NEED} />
            <p className="axe-note">공고 39개의 본문에서 되풀이된 조건을 추렸어요(2026-10-27 확인). 경력은 연차를 안 보는 곳부터 8년 이상을 찾는 곳까지 있었어요.</p>
          </section>

          <section className="sec" id="path">
            <SecHead title="공부 순서" right={<Link href="/roadmap/">5단계 로드맵 <ChevronRight aria-hidden /></Link>} />
            <ol className="axe-path">
              {PATH.map((p, i) => (
                <li key={p.title}>
                  <span aria-hidden="true">{i + 1}</span>
                  <b>{p.title}</b>
                  <p>{p.text}</p>
                  <div className="axe-links">
                    {p.courses?.map((slug) => { const s = stageOf(slug); return <Link key={slug} href={s.href}><Logo k={s.logo} size={20} />{s.title}</Link>; })}
                    {p.links?.map(([t, h, ic]) => <Link key={h} href={h}><Ic n={ic} />{t}</Link>)}
                  </div>
                </li>
              ))}
            </ol>
          </section>

          <section className="sec" id="faq">
            <SecHead title="자주 묻는 질문" />
            <div className="folds">
              {FAQ.map(({ q, a, to }) => (
                <Fold key={q} title={q}>
                  <p>{a}</p>
                  {to && <Link href={to[1]}>{to[0]}</Link>}
                </Fold>
              ))}
            </div>
          </section>
        </div>
        <PageToc items={TOC} />
      </div>
    </div>
  );
}
