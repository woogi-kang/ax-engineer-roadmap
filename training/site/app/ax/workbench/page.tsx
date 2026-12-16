import type { Metadata } from "next";
import Link from "next/link";
import { Code2 } from "lucide-react";
import AxDocOpsWorkbench from "@/components/AxDocOpsWorkbench";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
import { breadcrumbJsonLd, pageMeta, webAppJsonLd } from "@/lib/seo";
import "../study.css";

const DESC =
  "HWPX 최신본 관리, 열람 권한(ACL), 사내 PMS/ERP, 한국 공공 Open API 4종(나라장터·국세청·법제처·기업마당) 교차 검토와 HITL 보고서 승인을 브라우저에서 체험해요.";

export const metadata: Metadata = pageMeta({
  path: "/ax/workbench/",
  title: "한국형 AX 문서·공공 API 워크벤치 · HWPX·ACL·HITL 캡스톤",
  description: DESC,
  keywords: [
    "HWPX 파싱",
    "사내 문서 AI",
    "열람 권한 ACL RAG",
    "나라장터 Open API",
    "법제처 Open API",
    "국세청 사업자상태조회",
    "기업마당 지원사업 API",
  ],
});

export default function WorkbenchPage() {
  return (
    <div className="ax-study">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["AX 엔지니어링", "/ax/"],
            ["한국형 AX 문서·공공 API 워크벤치", "/ax/workbench/"],
          ]),
          webAppJsonLd({
            name: "AX DocOps Workbench — 한국형 사내 문서·공공 API 준서비스",
            description: DESC,
            path: "/ax/workbench/",
          }),
        ]}
      />
      <PageHead
        crumb={[
          ["AX 엔지니어링", "/ax/"],
          ["준서비스 캡스톤"],
        ]}
        title="한국형 AX 문서·공공 API 워크벤치"
        lede="시방서·계약서(HWPX)의 최신본 관리와 열람 권한(ACL)을 반영해 사내 PMS와 공공 Open API 4종을 교차 검토하는 흐름을 확인해 보세요."
      />

      <AxDocOpsWorkbench />

      <section className="ax-guide" aria-labelledby="wb-guide">
        <h2 id="wb-guide">확인해 볼 순서</h2>
        <ol>
          <li>
            <strong>일반 담당자</strong>에서 <strong>법무팀</strong>으로 역할을 바꾸면 ACL로 차단됐던 사내 계약 기준이 열리며 지체상금률 충돌(<code>0.15% &gt; 0.10%</code>)이 탐지돼요.
          </li>
          <li>
            <strong>개정 시방서 v2.1</strong>을 체크해 구버전(<code>v2.0</code>)이 자동 제외되고 리스크가 해소되는 흐름을 확인해요.
          </li>
          <li>
            <strong>HWPX 초안 생성</strong> 후 <code>staff</code>에서는 승인이 차단되고 <code>legal</code>/<code>exec</code>에서만 확정되는지 확인해요.
          </li>
        </ol>
      </section>

      <div className="ax-code-labs" id="capstone-run">
        <div className="ax-code-labs-head">
          <span className="ax-pillar-tag">
            <Code2 aria-hidden />로컬 FastAPI 준서비스 &amp; 재사용 스킬
          </span>
          <h3>
            실제 <code>.hwpx</code> 생성·다운로드 (<code>skills/</code> · <code>capstone/</code>)
          </h3>
          <p>
            로컬에서 실행하면 순수 Python으로 실제 한글/리브레오피스에서 열리는 <code>.hwpx</code> 검토 보고서를 생성·다운로드할 수 있어요.
          </p>
        </div>
        <pre className="ax-code-cmd">
          <code>{`pytest skills/tests capstone/tests
cd capstone && uvicorn app.main:app --reload --port 8000`}</code>
        </pre>
      </div>

      <nav className="pn ax-pager" aria-label="이전, 다음 학습">
        <Link href="/ax/lab/">
          <span>
            <small>이전 실습</small>
            <b>우리 회사에 맞는 AI 설계하기</b>
          </span>
        </Link>
        <Link className="r" href="/ax/">
          <span>
            <small>전체 목록</small>
            <b>AX 엔지니어링 허브</b>
          </span>
        </Link>
      </nav>
    </div>
  );
}
