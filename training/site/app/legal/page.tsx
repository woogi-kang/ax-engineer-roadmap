import type { Metadata } from "next";
import { CONTACT, COPYRIGHT as OWNER } from "@/lib/site";
import { PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";

export const metadata: Metadata = pageMeta({
  path: "/legal/",
  title: "이용 안내와 저작권",
  description: "AX Engineer Roadmap 사이트의 무료 이용 범위, 저작권, 오픈 소스 라이선스, 상표 안내예요.",
});

const OSS = [
  ["Pretendard, Noto Sans KR", "본문과 슬라이드 글꼴", "SIL OFL 1.1"],
  ["D2Coding, JetBrains Mono", "코드·터미널 글꼴 (JetBrains Mono는 슬라이드)", "SIL OFL 1.1"],
  ["Lucide", "아이콘", "ISC"],
  ["devicon", "도구 컬러 로고", "MIT"],
  ["Simple Icons", "uv, HTML5, React, Next.js, Supabase 로고와 일부 사례 회사 로고", "CC0 1.0"],
  ["svg-logos, ticker-logos, VectorLogoZone, CNCF Landscape, GitHub 조직 프로필 그림", "사례 회사 로고", "로고는 각 회사의 상표"],
  ["KRDS", "대한민국 정부 상징(국내 정부 기관 사례)", "KRDS 이용약관"],
  ["ax-engineer-roadmap", "로드맵, 사례, 템플릿, 채용 현황 내용", "MIT"],
  ["Next.js, React", "사이트 틀", "MIT"],
  ["unified, remark, rehype", "README를 화면으로 바꾸기", "MIT"],
  ["Pyodide", "브라우저 Python 실행 환경", "MPL-2.0"],
  ["@electric-sql/pglite", "브라우저 PostgreSQL 실행 환경", "Apache-2.0"],
  ["@codemirror/*", "브라우저 코드 편집기", "MIT"],
  ["Sucrase", "브라우저 TypeScript·JSX 변환", "MIT"],
  ["shiki", "코드 구문 강조", "MIT"],
  ["parse5", "HTML 구문 분석과 빌드 검사", "MIT"],
];

export default function LegalPage() {
  return (
    <>
      <JsonLd data={breadcrumbJsonLd([["이용 안내와 저작권", "/legal/"]])} />
      <PageHead title="이용 안내와 저작권" lede={<>모든 강의는 무료예요. 아래 이용 조건은 {OWNER}의 교안, 그림, 슬라이드, PDF, 문제와 예제에 적용돼요.</>} />
      <div className="prose">
        <p>
          로드맵과 직접 개발한 웹앱, 실습 엔진, 슬라이드 도구는 MIT 라이선스로 공개해요. 파일마다 다른 조건은{" "}
          <a href="https://github.com/woogi-kang/ax-engineer-roadmap/blob/main/NOTICE.md">파일별 이용 조건</a>에 정리했어요.
        </p>
        <h2>할 수 있어요</h2>
        <ul>
          <li>사이트에서 슬라이드와 노트를 보고 따라 치기</li>
          <li>PDF를 받아 혼자 보거나 인쇄해서 공부하기</li>
          <li>예제 코드를 내 컴퓨터에서 따라 치고 고쳐 보기</li>
          <li>친구에게 사이트 주소(링크) 알려 주기</li>
          <li>출처와 사이트 주소를 함께 적고 짧게 인용하기</li>
        </ul>
        <h2>허락 없이는 할 수 없어요</h2>
        <ul>
          <li>슬라이드, PDF, 글, 그림을 다른 사이트, 카페, 블로그, 메신저 방, 사내 시스템에 올리기</li>
          <li>고치거나 번역해서 다시 배포하기</li>
          <li>판매하거나 유료 강의, 다른 교육 자료, 회사 교육에 쓰기</li>
          <li>저작권 표시와 출처를 지우고 쓰기</li>
          <li>교안을 한꺼번에 내려받아 모으기(크롤링)</li>
          <li>교안을 AI 모델 학습, 미세 조정, 평가 데이터나 검색용 색인(RAG)에 쓰기</li>
        </ul>
        <h2 id="ask">허락이 필요할 때</h2>
        <p>
          쓰려는 곳과 범위를 적어 <a href={`mailto:${CONTACT}`}>{CONTACT}</a>로 메일을 보내 주세요. 허락받은 뒤에도 &quot;출처: AX Engineer Roadmap&quot;와 사이트 주소를 함께 적어 주세요.
        </p>
        <h2 id="terms">그 밖의 조건</h2>
        <ol>
          <li>공개 저장소에서 MIT 라이선스가 적용되는 파일은 그 조건에 따라 쓰실 수 있어요.</li>
          <li><a href="/robots.txt">robots.txt</a>에 검색 엔진과 수집 봇의 접근 기준을 적어 두었어요. 목록에 없는 봇도 AI 학습이나 대량 수집을 위해 교안을 가져가려면 허락이 필요해요.</li>
          <li>내용은 공부를 돕는 자료예요. 실무에 쓰기 전에 공식 문서와 회사 정책을 확인해 주세요. 예제를 따라 하다 생긴 손해는 운영자에게 고의나 중대한 과실이 없으면 책임지지 않아요.</li>
          <li>진도와 화면 설정은 방문한 브라우저에만 남고 운영자에게 보내지 않아요.</li>
          <li>이용 조건을 고치면 시행 7일 전에 <a href="/updates/">소식</a>에 알려요.</li>
        </ol>
        <p className="note">
          운영자 {OWNER} · axroadmap.com · 최종 업데이트 <time dateTime="2026-12-15">2026-12-15</time>
        </p>
        <h2 id="oss">사용한 오픈 소스</h2>
        <p>아래는 각 라이선스대로 쓰고, 이 사이트의 저작권 범위에 들어가지 않아요.</p>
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
          Git, GitHub, Python, uv, Jupyter, Docker, NGINX, MySQL, PostgreSQL, NumPy, pandas, scikit-learn, JavaScript, TypeScript, React, Next.js, TanStack, Zustand 로고와 이름은 각 상표권자의 것이에요. 이 사이트는 어떤 도구를 배우는지 알려 주는 데만 쓰고, 상표권자와 제휴하거나 후원받지 않아요.
        </p>
        <p className="note">
          사례와 자료의 조직 로고는 어느 조직의 공개 기록인지 알아보는 데만 써요. 국내 정부 기관 사례에는 대한민국 정부 상징을 붙였어요. 로고가 없는 조직은 이름 첫 글자로 보여 줘요. 상표와 상징은 각 소유자의 것이고, 이 사이트는 그 조직들과 관계가 없어요.
        </p>
      </div>
    </>
  );
}
