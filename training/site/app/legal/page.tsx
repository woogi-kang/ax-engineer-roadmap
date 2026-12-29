import type { Metadata } from "next";
import { CONTACT, COPYRIGHT as OWNER } from "@/lib/site";
import { PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";

export const metadata: Metadata = pageMeta({
  path: "/legal/",
  title: "라이선스와 이용 안내",
  description: "AX Engineer Roadmap 사이트와 저장소 전체의 MIT 오픈소스 라이선스, 사용한 오픈 소스, 상표 안내예요.",
});

const OSS = [
  ["Pretendard, Noto Sans KR", "본문과 슬라이드 글꼴", "SIL OFL 1.1"],
  ["D2Coding, JetBrains Mono", "코드·터미널 글꼴 (JetBrains Mono는 슬라이드)", "SIL OFL 1.1"],
  ["Lucide", "아이콘", "ISC"],
  ["devicon", "도구 컬러 로고", "MIT"],
  ["Simple Icons", "uv, HTML5, React, Next.js, FastAPI, Ollama, MCP, LangChain 로고와 일부 사례 회사 로고", "CC0 1.0"],
  ["svg-logos, ticker-logos, VectorLogoZone, CNCF Landscape, GitHub 조직 프로필 그림", "사례 회사 로고", "로고는 각 회사의 상표"],
  ["KRDS", "대한민국 정부 상징(국내 정부 기관 사례)", "KRDS 이용약관"],
  ["ax-engineer-roadmap", "로드맵, 사례, 템플릿, 채용 현황, 강의 교안·슬라이드·퀴즈, 코드 랩·스킬·캡스톤, 실습 엔진", "MIT"],
  ["Next.js, React", "사이트 틀", "MIT"],
  ["unified, remark, rehype", "README를 화면으로 바꾸기", "MIT"],
  ["Pyodide", "브라우저 Python 실행 환경", "MPL-2.0"],
  ["@electric-sql/pglite", "브라우저 PostgreSQL 실행 환경", "Apache-2.0"],
  ["@codemirror/*", "브라우저 코드 편집기", "MIT"],
  ["Sucrase", "브라우저 TypeScript·JSX 변환", "MIT"],
  ["Tailwind CSS", "React 실습 칸의 스타일", "MIT"],
  ["Mermaid", "흐름도와 다이어그램 렌더링", "MIT"],
  ["shiki", "코드 구문 강조", "MIT"],
  ["parse5", "HTML 구문 분석과 빌드 검사", "MIT"],
];

export default function LegalPage() {
  return (
    <>
      <JsonLd data={breadcrumbJsonLd([["라이선스와 이용 안내", "/legal/"]])} />
      <PageHead
        title="라이선스와 이용 안내"
        lede={<>이 사이트와 저장소의 모든 자체 제작 코드, 로드맵, 강의 교안·슬라이드·PDF·퀴즈·실습 자료는 MIT 오픈소스 라이선스로 공개해요.</>}
      />
      <div className="prose">
        <p>
          전체 저장소는{" "}
          <a href="https://github.com/woogi-kang/ax-engineer-roadmap/blob/main/LICENSE">MIT 라이선스</a>를 따르며, 외부 글꼴·아이콘·라이브러리 등 제3자 자산의 조건은{" "}
          <a href="https://github.com/woogi-kang/ax-engineer-roadmap/blob/main/NOTICE.md">NOTICE.md</a>와 아래 표에 정리했어요.
        </p>
        <h2>MIT 라이선스로 할 수 있어요</h2>
        <ul>
          <li>사이트에서 로드맵, 슬라이드, 교안, 실습, PDF를 자유롭게 보고 인쇄하기</li>
          <li>교안·슬라이드·예제 코드·실습 엔진·코드 랩을 복제하고 수정·번역해 다시 배포하기</li>
          <li>학교 수업, 스터디, 사내 교육, 상업적 서비스나 제품에 활용하기</li>
          <li>검색 색인, 평가, 자동화, AI 워크플로에 자유롭게 활용하기</li>
        </ul>
        <h2>지켜야 할 한 가지</h2>
        <ul>
          <li>
            복제하거나 수정·재배포할 때{" "}
            <a href="https://github.com/woogi-kang/ax-engineer-roadmap/blob/main/LICENSE">MIT 저작권 표시와 허가문</a>을 함께 남겨 주세요.
          </li>
          <li>외부 글꼴, 로고, 상표, 서드파티 오픈 소스 라이브러리는 각 권리자의 라이선스와 약관을 따릅니다.</li>
        </ul>
        <h2 id="terms">그 밖의 안내</h2>
        <ol>
          <li>모든 자료와 코드는 있는 그대로(&quot;AS IS&quot;) 제공하며, 별도 보증을 포함하지 않아요. 실무에 적용하기 전에 공식 문서와 조직의 보안·운영 정책을 확인해 주세요.</li>
          <li>진도와 화면 설정은 방문한 브라우저에만 남고 운영자에게 보내지 않아요.</li>
          <li>오류 제보나 개선 제안은 <a href="https://github.com/woogi-kang/ax-engineer-roadmap/issues">GitHub Issues</a> 또는 <a href={`mailto:${CONTACT}`}>{CONTACT}</a>으로 보내 주세요.</li>
        </ol>
        <p className="note">
          저작권 © 2026 Woogi Kang ({OWNER}) · axroadmap.com · MIT License · 최종 업데이트 <time dateTime="2026-12-17">2026-12-17</time>
        </p>
        <h2 id="oss">사용한 오픈 소스</h2>
        <p>아래는 각 라이선스대로 쓰고, 제3자 자산에는 각 권리자의 조건이 적용돼요.</p>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>이름</th>
                <th>쓰는 곳</th>
                <th>라이선스</th>
              </tr>
            </thead>
            <tbody>
              {OSS.map(([a, b, c]) => (
                <tr key={a}>
                  <td>{a}</td>
                  <td>{b}</td>
                  <td>{c}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="note">
          Git, GitHub, Python, uv, Jupyter, Docker, NGINX, MySQL, PostgreSQL, NumPy, pandas, scikit-learn, JavaScript, TypeScript, React, Next.js, TanStack, Zustand, Supabase, Firebase, FastAPI 로고와 이름은 각 상표권자의 것이에요. 이 사이트는 어떤 도구를 배우는지 알려 주는 데만 쓰고, 상표권자와 제휴하거나 후원받지 않아요.
        </p>
        <p className="note">
          사례와 자료의 조직 로고는 어느 조직의 공개 기록인지 알아보는 데만 써요. 국내 정부 기관 사례에는 대한민국 정부 상징을 붙였어요. 로고가 없는 조직은 이름 첫 글자로 보여 줘요. 상표와 상징은 각 소유자의 것이고, 이 사이트는 그 조직들과 관계가 없어요.
        </p>
      </div>
    </>
  );
}
