import type { Metadata } from "next";
import { CONTACT, COPYRIGHT as OWNER } from "@/lib/site";
import { ChevronRight } from "lucide-react";
import { Fold, PlainTable } from "@/components/Parts";
import { Ic, PageHead, SecHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "./legal.css";

export const metadata: Metadata = pageMeta({
  path: "/legal/",
  title: "라이선스와 이용 안내",
  description: "AX Engineer Roadmap 사이트와 저장소 전체의 MIT 오픈소스 라이선스, 사용한 오픈 소스, 상표 안내예요.",
});

const REPO = "https://github.com/woogi-kang/ax-engineer-roadmap";
const FREE: [string, string][] = [
  ["eye", "보고, 인쇄하고, PDF로 받기"],
  ["pencil", "고치고 번역해서 다시 나누기"],
  ["school", "학교 수업과 사내 교육에 쓰기"],
  ["briefcase", "돈을 받는 서비스와 제품에 넣기"],
];
const KEEP: [string, string][] = [
  ["circle-letter-c", "다시 나눌 때 저작권 표시와 허가문 남기기"],
  ["badge-check", "로고와 상표는 각 회사의 조건 따르기"],
  ["shield", "실무에 쓰기 전에 공식 문서와 회사 규칙 확인하기"],
];
/** 많이 쓰는 것만 추린 표. 모두 적은 표는 아래 접어 둔 줄에 있어요. */
const MAIN_OSS = [
  ["Pretendard, D2Coding", "글꼴", "SIL OFL 1.1"],
  ["Lucide", "선 아이콘", "ISC"],
  ["devicon", "언어와 도구 로고", "MIT"],
  ["Simple Icons", "언어와 도구 로고, 회사 로고", "CC0 1.0"],
  ["KRDS", "정부 상징", "KRDS 약관"],
  ["Next.js, React", "사이트", "MIT"],
  ["Pyodide", "브라우저 파이썬", "MPL-2.0"],
  ["PGlite", "브라우저 PostgreSQL", "Apache-2.0"],
  ["CodeMirror, shiki", "코드 편집과 색", "MIT"],
];
const OSS = [
  ["Pretendard, Noto Sans KR", "본문과 슬라이드 글꼴", "SIL OFL 1.1"],
  ["D2Coding, JetBrains Mono", "코드·터미널 글꼴 (JetBrains Mono는 슬라이드)", "SIL OFL 1.1"],
  ["Lucide", "아이콘", "ISC"],
  ["devicon", "도구 컬러 로고", "MIT"],
  ["Simple Icons", "uv, Ollama, MCP, LangChain 로고와 일부 사례 회사 로고", "CC0 1.0"],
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
    <div className="lg-page">
      <JsonLd data={breadcrumbJsonLd([["라이선스와 이용 안내", "/legal/"]])} />
      <PageHead title="이용 안내" lede="강의와 코드는 모두 MIT 라이선스예요." />
      <div className="lg-two">
        <section>
          <h2>마음껏 하세요</h2>
          <ul>{FREE.map(([ic, t]) => <li key={ic}><Ic n={ic} /><span>{t}</span></li>)}</ul>
        </section>
        <section className="is-keep">
          <h2>이것만 지켜 주세요</h2>
          <ul>{KEEP.map(([ic, t]) => <li key={ic}><Ic n={ic} /><span>{t}</span></li>)}</ul>
        </section>
      </div>
      <p className="lg-private"><Ic n="lock" />진도와 화면 설정은 쓰는 브라우저에만 남아요. 운영자에게 보내지 않아요.</p>

      <section className="sec" id="oss">
        <SecHead title="사용한 오픈 소스" />
        <PlainTable head={["이름", "쓰는 곳", "조건"]} rows={MAIN_OSS} widths={["38%", "36%", "26%"]} mobile={["34%", "32%", "34%"]} />
      </section>

      <section className="sec">
        <SecHead title="잘못된 곳을 찾았나요?" />
        <ul className="rows">
          <li>
            <a className="row" href={`${REPO}/issues`}>
              <span className="ib"><Ic n="message-circle" /></span>
              <span className="tx"><b>GitHub에 남기기</b><span>오류와 개선 제안을 받아요</span></span>
              <ChevronRight className="go" aria-hidden />
            </a>
          </li>
          <li>
            <a className="row" href={`mailto:${CONTACT}`}>
              <span className="ib"><Ic n="mail" /></span>
              <span className="tx"><b>메일 보내기</b><span>저작권 문의도 여기로 주세요</span></span>
              <ChevronRight className="go" aria-hidden />
            </a>
          </li>
        </ul>
      </section>

      <section className="sec" id="terms">
        <SecHead title="자세한 조건" />
        <div className="folds">
          <Fold title="라이선스와 보증">
            <div className="prose">
              <p>사이트와 저장소에서 직접 만든 코드, 로드맵, 강의 교안과 슬라이드, PDF, 퀴즈, 실습 자료는 모두 <a href={`${REPO}/blob/main/LICENSE`}>MIT 라이선스</a>를 따라요. 검색 색인, 평가, 자동화, AI 워크플로에도 자유롭게 쓸 수 있어요.</p>
              <p>모든 자료와 코드는 있는 그대로(&quot;AS IS&quot;) 드리고, 따로 보증하지 않아요. 외부 글꼴, 로고, 상표, 라이브러리는 각 권리자의 라이선스와 약관을 따라요. 자세한 조건은 <a href={`${REPO}/blob/main/NOTICE.md`}>NOTICE.md</a>에 있어요.</p>
              <p>저작권 © 2026 Woogi Kang ({OWNER}) · axroadmap.com · MIT License · 마지막으로 고친 날 <time dateTime="2026-12-17">2026년 12월 17일</time></p>
            </div>
          </Fold>
          <Fold title={`오픈 소스와 자산 ${OSS.length}가지 모두 보기`}>
            <PlainTable className="lg-all" head={["이름", "쓰는 곳", "조건"]} rows={OSS} widths={["38%", "36%", "26%"]} mobile={["34%", "32%", "34%"]} />
          </Fold>
          <Fold title="로고와 상표">
            <div className="prose">
              <p>Git, GitHub, Python, uv, Jupyter, Docker, NGINX, MySQL, PostgreSQL, NumPy, pandas, scikit-learn, JavaScript, TypeScript, React, Next.js, TanStack, Zustand, Supabase, Firebase, FastAPI 로고와 이름은 각 상표권자의 것이에요. 이 사이트는 어떤 도구를 배우는지 알려 주는 데만 쓰고, 상표권자와 제휴하거나 후원받지 않아요.</p>
              <p>사례와 자료의 조직 로고는 어느 조직의 공개 기록인지 알아보는 데만 써요. 국내 정부 기관 사례에는 대한민국 정부 상징을 붙였어요. 로고가 없는 조직은 이름 첫 글자로 보여 줘요. 상표와 상징은 각 소유자의 것이고, 이 사이트는 그 조직들과 관계가 없어요.</p>
            </div>
          </Fold>
        </div>
      </section>
    </div>
  );
}
