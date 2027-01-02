import type { Metadata } from "next";
import Link from "next/link";
import JsonLd from "@/components/JsonLd";
import AxPart from "@/components/ax/AxParts";
import Fold from "@/components/ax/Fold";
import HashFold from "@/components/ax/HashFold";
import { Ic, PageHead, SecHead } from "@/components/ui";
import { axNumber, lessons, parts, projects, shortName } from "@/lib/ax";
import { REPO_URL, breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import { SIMS } from "@/lib/sims";
import "./study.css";

export const metadata: Metadata = pageMeta({
  path: "/ax/",
  title: `AX 엔지니어링 무료 강의 ${lessons.length}강`,
  description:
    `오리엔테이션부터 운영과 정착까지 여섯 파트로 AX 엔지니어링 ${lessons.length}강과 브라우저 실습, 로컬 코드 랩을 익혀요.`,
  keywords: ["AX 엔지니어링", "AI 업무 자동화 강의", "RAG 실습", "LLM 평가 Eval", "로컬 LLM", "AI 에이전트 MCP"],
});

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

      <PageHead title="AX 엔지니어링" lede="업무를 고르고, 만들고, 넘겨주는 순서예요." />
      <p className="ax-key"><Ic n="briefcase" />직접 만들어 보는 실무 과제</p>
      <noscript><style>{`.ax-part > ul { display: grid !important; }`}</style></noscript>

      <div id="lessons">
        {parts.map((part) => (
          <AxPart
            id={`part-${part.id}`}
            key={part.id}
            title={part.title}
            start={part.id === 1}
            head={<>
              <span className="ib"><Ic n={part.icon} /></span>
              <div>
                <h2>{part.title}</h2>
                <p><Ic n="file-check-corner" />{part.output}</p>
              </div>
            </>}
          >
            {lessons.filter((l) => l.part === part.id).map((l) => (
              <li key={l.slug}><Link href={`/ax/${l.slug}/`}>{shortName(l)}</Link></li>
            ))}
            {projects.filter((p) => part.projects.includes(p.slug)).map((p, i) => (
              <li key={p.slug} id={part.id === 1 && i === 0 ? "projects" : undefined}>
                <Link className="pj" href={`/ax/projects/${p.slug}/`}><Ic n="briefcase" />{shortName(p)}</Link>
              </li>
            ))}
          </AxPart>
        ))}
      </div>

      <section className="sec" id="lab">
        <SecHead title="직접 해 보기" />
        <ul className="rows">
          {([
            ["/ax/sim/", "users", `도입 시뮬레이션 ${SIMS.length}편`, "가상 회사의 담당자가 되어 결정해요"],
            ["/ax/lab/", "sliders-horizontal", "우리 회사에 맞는 AI 고르기", "예산과 요청 수를 바꾸며 견줘요"],
            ["/ax/workbench/", "file-search", "계약 전에 입찰 서류 검토하기", "역할마다 보이는 위험이 달라요"],
          ] as const).map(([href, icon, title, text]) => (
            <li key={href}>
              <Link className="row" href={href}>
                <span className="ib"><Ic n={icon} /></span>
                <span className="tx"><b>{title}</b><span>{text}</span></span>
                <Ic n="chevron-right" className="go" />
              </Link>
            </li>
          ))}
        </ul>
        <Fold id="code-labs" title="내 컴퓨터에서 하는 코드 랩">
          <p>완성된 코드로 테스트를 모두 통과시킨 다음, <code>starter/</code>의 빈 함수를 채워 같은 테스트를 통과시켜요. API 키와 GPU는 없어도 돼요. 설치는 <Link href="/ax/setup/">실습 환경 준비</Link>에서 하고, 코드는 <a href={`${REPO_URL}/tree/main/labs`} target="_blank" rel="noopener noreferrer">GitHub</a>에 있어요.</p>
          <pre className="ax-cmd"><code>{`cd labs
pytest
AX_LAB_TARGET=starter pytest`}</code></pre>
        </Fold>
        <Fold title="어디부터 볼지 모르겠다면">
          <p>파이썬 기초를 마쳤다면 <Link href="/ax/orientation/">과정 지도</Link>부터 {lessons.length}강을 차례로 봐요. 개발이 처음이면 <Link href="/lectures/">개발 기초</Link>가 먼저예요.</p>
        </Fold>
      </section>
      <HashFold />
    </div>
  );
}
