import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { Ic, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { advanced } from "@/lib/ax";
import { load } from "@/lib/content";
import { breadcrumbJsonLd, collectionPageJsonLd, pageMeta } from "@/lib/seo";
import "./tips.css";

const DESC =
  "팀 지침과 스킬, 승인 훅, 데이터 전송 범위, 오안내 복구까지 AX 강의와 이어지는 팀 에이전트 하네스 4편을 모았어요.";

export const metadata: Metadata = pageMeta({
  path: "/tips/",
  title: "실전 심화 · AI 에이전트 하네스와 로컬 코드 랩",
  description: DESC,
  keywords: [
    "AI 에이전트 하네스",
    "에이전트 운영",
    "AX 코드 랩",
    "HWPX 스킬",
    "AX 캡스톤",
    "AX 실전 심화",
  ],
});

/** 네 편이 같이 다루는 반품 안내의 흐름. person은 사람이 확인하는 단계예요. */
const FLOW = [["접수 프로그램"], ["분류 모델"], ["초안 붙이기"], ["상담원 확인", "person"], ["발송 직전 다시 대조"]] as const;
const CARD: Record<(typeof advanced)[number]["slug"], [string, string]> = {
  start: ["file-pen-line", "Claude Code, Codex, Gemini에 같은 규칙 쓰기"],
  workflow: ["hand", "초안을 만든 에이전트가 바로 못 보내게 하기"],
  security: ["shield", "분류에 따라 허용할 곳까지 정하기"],
  operations: ["undo-2", "멈추는 기준 세우기"],
};

export default function TipsPage() {
  const harnessExtra = load().extras.find((e) => e.dir === "agent-harness");

  return (
    <div className="tips-page">
      <JsonLd
        data={[
          breadcrumbJsonLd([["실전 심화", "/tips/"]]),
          collectionPageJsonLd({
            name: "실전 심화 · AI 에이전트 하네스와 로컬 코드 랩",
            description: DESC,
            path: "/tips/",
            items: [
              ...advanced.map((a) => ({ name: a.title, path: `/tips/harness/${a.slug}/` })),
              ...(harnessExtra ? [{ name: harnessExtra.title, path: `/extras/${harnessExtra.dir}/` }] : []),
            ],
          }),
        ]}
      />

      <PageHead title="실전 심화" lede="한 쇼핑몰의 반품 안내를 끝까지 만들어요." />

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
                <span className="tx"><b>{lesson.title}</b><span>{CARD[lesson.slug][1]}</span></span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ol>
      </section>

      {harnessExtra && (
        <section className="sec" id="extras">
          <SecHead title="전체 구조 슬라이드" />
          <Link className="row" href={`/extras/${harnessExtra.dir}/`}>
            <span className="ib"><Ic n="presentation" /></span>
            <span className="tx"><b>{harnessExtra.title}</b><span>규칙, 도구, 권한, 훅, 스킬이 맞물리는 모습을 한 장씩 봐요</span></span>
            <ChevronRight className="go" aria-hidden="true" />
          </Link>
        </section>
      )}

      <p className="note" id="labs">
        코드 랩은 <Link href="/ax/setup/">실습 환경 준비</Link>에, 단계별 통과 기준은 <Link href="/ax/orientation/" id="gates">과정 지도</Link>에 있어요.
      </p>
    </div>
  );
}
