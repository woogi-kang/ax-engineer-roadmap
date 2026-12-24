import type { Metadata } from "next";
import Link from "next/link";
import { Cover, PageHead, extraCoverSrc } from "@/components/ui";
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

      <PageHead title="실전 심화" lede="Claude Code 같은 AI 코딩 도구를 써 본 사람에게 맞아요. 팀에서 함께 쓸 때 필요한 지침, 승인, 권한, 복구를 차례로 정해요." />

      <ol className="line tips-line" id="harness">
        {advanced.map((lesson, i) => (
          <li key={lesson.slug}>
            <Link className="tips-stop" href={`/tips/harness/${lesson.slug}/`}>
              <span>{i + 1}</span>
              <b>{lesson.title}</b>
              <p>{lesson.summary}</p>
            </Link>
          </li>
        ))}
      </ol>

      {harnessExtra && (
        <section className="tips-extra" id="extras">
          <Link href={`/extras/${harnessExtra.dir}/`}>
            <Cover src={extraCoverSrc(harnessExtra.dir)} />
          </Link>
          <div>
            <h2><Link href={`/extras/${harnessExtra.dir}/`}>{harnessExtra.title}</Link></h2>
            <p>규칙, 도구, 권한, 훅, 스킬이 어떻게 맞물리는지 슬라이드로 먼저 볼 수 있어요.</p>
          </div>
        </section>
      )}

      <p className="note" id="labs">
        코드 랩은 <Link href="/ax/setup/">실습 환경 준비</Link>에, 단계별 통과 기준은 <Link href="/ax/orientation/" id="gates">과정 지도</Link>에 있어요.
      </p>
    </div>
  );
}
