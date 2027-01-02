import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { Fold, PlainTable } from "@/components/Parts";
import { Ic, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { advanced } from "@/lib/ax";
import { getChapter, load } from "@/lib/content";
import { stageOf } from "@/lib/course";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./tips.css";

const DESC =
  "하네스는 AI 에이전트에서 모델을 뺀 나머지예요. 규칙, 도구, 권한과 훅, 검사를 붙이는 방법을 팀 지침, 승인 훅, 데이터 범위, 오안내 복구 네 편으로 배워요.";

export const metadata: Metadata = pageMeta({
  path: "/tips/",
  title: "AI 에이전트 하네스란? · 실전 심화 무료 강의",
  description: DESC,
  keywords: [
    "AI 에이전트 하네스",
    "하네스 엔지니어링",
    "Claude Code 훅",
    "에이전트 승인",
    "에이전트 운영",
  ],
});

/** 하네스의 여섯 칸. 이름과 하는 일은 extras/agent-harness/README.md의 표를 따라요. 뒤는 그 칸을 배우는 강의예요. */
const PARTS: [name: string, does: string, dir: string][] = [
  ["규칙 파일", "매번 지킬 약속을 적어 둬요", "166-harness-rules"],
  ["도구", "읽고, 고치고, 실행해요", "153-tool-calling"],
  ["반복", "결과를 보고 될 때까지 다시 해요", "165-workflow-vs-agent"],
  ["권한과 훅", "묻거나, 바로 하거나, 막아요", "167-harness-skills-hooks"],
  ["검사", "맞았는지 프로그램이 확인해요", "172-eval-ci"],
  ["나눠 맡기기", "큰 일을 나누고 요약만 받아요", "169-subagents"],
];
/** 답은 extras/agent-harness와 하네스 강의에 있는 내용만 써요. */
const FAQ: [q: string, a: string][] = [
  ["프롬프트를 잘 쓰는 것과 무엇이 다른가요?", "프롬프트는 질문 한 번을 다듬는 일이에요. 하네스는 자료, 도구, 반복, 갈림길까지 모델을 둘러싼 환경 전체를 다듬는 일이에요."],
  ["규칙 파일에 하지 말라고 적으면 안 하나요?", "규칙 파일은 부탁이라 모델이 잊을 수 있어요. 고객에게 보내는 일처럼 꼭 막아야 하면 권한과 훅으로 막고, 보내는 권한도 빼 둬요. 훅도 적어 둔 모양만 막아요."],
  ["Claude Code가 아니어도 되나요?", "네. Codex CLI와 Google Antigravity에도 같은 규칙과 스킬을 적용해요. 파일 이름과 두는 자리가 도구마다 달라요."],
];

/** 네 편이 같이 다루는 반품 안내의 흐름. person은 사람이 확인하는 단계예요. */
const FLOW = [["접수 프로그램"], ["분류 모델"], ["초안 붙이기"], ["상담원 확인", "person"], ["발송 직전 다시 대조"]] as const;
const CARD: Record<(typeof advanced)[number]["slug"], [icon: string, sub: string, title?: string]> = {
  start: ["file-pen", "Claude Code, Codex, Antigravity에 같은 규칙 쓰기"],
  workflow: ["hand", "초안을 만든 에이전트가 바로 못 보내게 하기"],
  security: ["shield", "분류에 따라 허용할 곳까지 정하기"],
  operations: ["undo-2", "멈추는 기준 세우기", "오안내를 재고 이전 버전으로 되돌리기"],
};

export default function TipsPage() {
  const harnessExtra = load().extras.find((e) => e.dir === "agent-harness");
  const course = stageOf("ai-agent-harness");

  return (
    <div className="tips-page">
      <JsonLd
        data={[
          breadcrumbJsonLd([["실전 심화", "/tips/"]]),
          collectionPageJsonLd({
            name: "실전 심화 · AI 에이전트 하네스",
            description: DESC,
            path: "/tips/",
            items: [
              ...advanced.map((a) => ({ name: a.title, path: `/tips/harness/${a.slug}/` })),
              ...(harnessExtra ? [{ name: harnessExtra.title, path: `/extras/${harnessExtra.dir}/` }] : []),
            ],
          }),
        ]}
      />

      <PageHead title="실전 심화" lede="AI 에이전트가 지킬 규칙과 멈출 곳을 만들어요. 한 쇼핑몰의 반품 안내를 끝까지 따라가요." />

      <ol className="tips-flow" aria-label="반품 안내의 흐름">
        {FLOW.map(([name, person], i) => (
          <li key={name} className={person ? "is-human" : undefined}>
            <span>{person ? <Ic n="user" /> : i + 1}</span>
            <b>{name}</b>
          </li>
        ))}
      </ol>
      <p className="tips-key"><Ic n="user" />사람이 확인하는 단계</p>

      <section className="sec" id="harness">
        <SecHead title="네 편을 차례로 봐요" />
        <ol className="rows">
          {advanced.map((lesson, i) => (
            <li key={lesson.slug}>
              <Link className="row" href={`/tips/harness/${lesson.slug}/`}>
                <span className="tips-no">{i + 1}</span>
                <span className="ib"><Ic n={CARD[lesson.slug][0]} /></span>
                <span className="tx"><b>{CARD[lesson.slug][2] ?? lesson.title}</b><span>{CARD[lesson.slug][1]}</span></span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ol>
      </section>

      <section className="sec tips-what" id="what">
        <SecHead title="하네스란 무엇인가요?" />
        <p className="sec-sub">AI 에이전트에서 모델을 뺀 나머지예요. 같은 모델이라도 여섯 칸에 무엇을 붙이느냐로 결과가 달라져요.</p>
        <PlainTable
          head={["칸", "하는 일", "배우는 강의"]}
          rows={PARTS.map(([name, does, dir]) => [<b key="n">{name}</b>, does, <Link key="l" href={`/chapters/${dir}/`}>{getChapter(dir).title}</Link>])}
          widths={["22%", "38%", "40%"]}
          mobile={["26%", "37%", "37%"]}
        />
      </section>

      {harnessExtra && (
        <section className="sec" id="extras">
          <SecHead title="이어서 볼 것" />
          <ul className="rows">
            <li>
              <Link className="row" href={course.href}>
                <span className="ib"><Ic n="square-terminal" /></span>
                <span className="tx"><b>{course.title} 과목</b><span>Claude Code를 로컬 모델로 켜고 직접 해 봐요</span></span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
            <li>
              <Link className="row" href={`/extras/${harnessExtra.dir}/`}>
                <span className="ib"><Ic n="presentation" /></span>
                <span className="tx"><b>전체 구조 슬라이드</b><span>새 창이나 PDF로도 볼 수 있어요</span></span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          </ul>
        </section>
      )}

      <section className="sec tips-what" id="faq">
        <SecHead title="자주 묻는 질문" />
        <div className="folds">{FAQ.map(([q, a]) => <Fold key={q} title={q}><p>{a}</p></Fold>)}</div>
      </section>
    </div>
  );
}
