import type { Metadata } from "next";
import Link from "next/link";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
import { axNumber, lessons, parts, projects, type PartId } from "@/lib/ax";
import { REPO_URL, breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./study.css";

export const metadata: Metadata = pageMeta({
  path: "/ax/",
  title: `AX 엔지니어링 무료 강의 ${lessons.length}강`,
  description:
    `오리엔테이션부터 운영과 정착까지 여섯 파트로 AX 엔지니어링 ${lessons.length}강과 브라우저 실습, 로컬 코드 랩을 익혀요.`,
  keywords: ["AX 엔지니어링", "AI 업무 자동화 강의", "RAG 실습", "LLM 평가 Eval", "로컬 LLM", "AI 에이전트 MCP"],
});

/** 파트를 마치고 해 볼 실습. 브라우저에서 바로 열려요. */
const project = (slug: (typeof projects)[number]["slug"]) => {
  const p = projects.find((x) => x.slug === slug)!;
  return { href: `/ax/projects/${slug}/`, title: p.title, text: p.summary };
};
const PRACTICE: Record<PartId, { href: string; title: string; text: string }[]> = {
  0: [],
  1: [project("report")],
  2: [project("support"), project("intranet")],
  3: [project("tools"), project("approval")],
  4: [{ href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기", text: "예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해요." }],
  5: [{ href: "/ax/workbench/", title: "계약 전에 입찰 서류 검토하기", text: "문서 판별부터 권한, 규정 대조, 담당자 승인까지 이어서 해 봐요." }],
};

/** 실습 뒤에 듣는 강의. 강의 화면의 이전·다음 순서와 같아요. */
const AFTER = new Set(["cost-control", "evidence"]);

export default function Ax() {
  return (
    <div className="ax-study ax-hub">
      <JsonLd
        data={[
          breadcrumbJsonLd([["AX 엔지니어링", "/ax/"]]),
          courseJsonLd({
            name: `AX 엔지니어링 ${lessons.length}강 & 실무 실습`,
            description:
              "문제 정의, 자동화, LLM·평가, RAG, 데이터·통합, 에이전트·워크플로우, 보안·인프라, 운영과 정착을 슬라이드와 브라우저 실습으로 익히는 과정이에요.",
            path: "/ax/",
            items: [
              ...lessons.map((l, i) => ({ name: `${axNumber(i)}강 · ${l.title}`, path: `/ax/${l.slug}/` })),
              ...projects.map((p) => ({ name: p.title, path: `/ax/projects/${p.slug}/` })),
            ],
          }),
        ]}
      />

      <PageHead
        title="AX 엔지니어링"
        lede={<>업무를 고르는 일부터 운영까지 {lessons.length}강이에요. 파이썬 기초를 마쳤다면 <Link href="/ax/orientation/">과정 지도</Link>부터 봐요. 개발이 처음이면 <Link href="/lectures/">개발 기초</Link>가 먼저예요. 네모 표시는 브라우저에서 하는 실습이에요.</>}
        acts={<Link className="btn pri" href={`/ax/${lessons[0].slug}/`}>1강부터 시작</Link>}
      />

      <div id="lessons">
        {parts.map((part) => (
          <section className="ax-part" id={`part-${part.id}`} key={part.id} style={{ "--rt": "var(--rt-2)" } as React.CSSProperties}>
            <header>
              <h2>{part.title}</h2>
              <p>{part.summary}</p>
              <h3>마치면 남는 것</h3>
              <ul>
                {part.deliverable.split(/ · /).map((d) => (
                  <li key={d}>{d}</li>
                ))}
              </ul>
            </header>
            <ol className="line">
              {lessons
                .filter((l) => l.part === part.id && !AFTER.has(l.slug))
                .map((l) => (
                  <li key={l.slug}>
                    <Link className="stop" href={`/ax/${l.slug}/`}>
                      <span className="no">{axNumber(lessons.indexOf(l))}</span>
                      <b>{l.title}</b>
                      <span className="ds">{l.summary}</span>
                    </Link>
                  </li>
                ))}
              {PRACTICE[part.id].map((p, i) => (
                <li key={p.href} className="is-proj" id={part.id === 1 && i === 0 ? "projects" : part.id === 4 ? "lab" : part.id === 5 ? "workbench" : undefined}>
                  <Link className="stop" href={p.href}>
                    <span className="no">실습</span>
                    <b>{p.title}</b>
                    <span className="ds">{p.text}</span>
                  </Link>
                </li>
              ))}
              {lessons.filter((l) => l.part === part.id && AFTER.has(l.slug)).map((l) => (
                <li key={l.slug}>
                  <Link className="stop" href={`/ax/${l.slug}/`}>
                    <span className="no">{axNumber(lessons.indexOf(l))}</span>
                    <b>{l.title}</b>
                    <span className="ds">{l.summary}</span>
                  </Link>
                </li>
              ))}
            </ol>
          </section>
        ))}
      </div>

      <section className="ax-labs" id="code-labs">
        <div>
          <h2>내 컴퓨터에서 하는 코드 랩</h2>
          <p>
            먼저 완성된 코드로 테스트를 모두 통과시켜요. 그다음 <code>starter/</code>의 빈 함수를 직접 채워 같은 테스트를 통과시켜요. API 키와 GPU는 없어도 돼요.
          </p>
          <p>
            <Link href="/ax/setup/">설치 방법과 Windows 명령 보기</Link>
            <a href={`${REPO_URL}/tree/main/labs`} target="_blank" rel="noopener noreferrer">GitHub에서 코드 보기</a>
          </p>
        </div>
        <pre className="ax-code-cmd">
          <code>{`cd labs
pytest
AX_LAB_TARGET=starter pytest`}</code>
        </pre>
      </section>
    </div>
  );
}
