import type { Metadata } from "next";
import Link from "next/link";
import { Code2 } from "lucide-react";
import AxDocOpsWorkbench from "@/components/AxDocOpsWorkbench";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
import { breadcrumbJsonLd, pageMeta, webAppJsonLd } from "@/lib/seo";
import "../study.css";

const DESC =
  "HWPX 문서 파싱·최신본 버전 관리·Pre-Retrieval 열람 권한(ACL)·사내 PMS/ERP·한국 공공 Open API 4종(나라장터·국세청·법제처·기업마당) 교차 검토와 HITL 보고서 승인을 브라우저에서 직접 체험해 보세요.";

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
        lede="시방서·계약서(HWPX)의 최신본 관리와 열람 권한(ACL)을 반영해 사내 PMS/ERP와 공공 Open API 4종을 교차 검토하고, HITL 승인을 거쳐 보고서를 확정하는 흐름을 직접 확인해 보세요."
      />

      <AxDocOpsWorkbench />

      <section className="ax-guide" aria-labelledby="wb-guide">
        <h2 id="wb-guide">확인해 볼 순서</h2>
        <p>아래 네 단계를 차례로 눌러 보며 일반 RAG 데모와 실무형 사내 문서 AI 서비스의 차이를 확인해 보세요.</p>
        <ol>
          <li>
            <strong>일반 담당자 (staff)</strong> 상태에서 사내 법무 기준 문서가 <strong>ACL 차단</strong>되고, 구버전 시방서(<code>v1.0</code>)가 자동 제외되는지 확인해요.
          </li>
          <li>
            역할을 <strong>법무팀 (legal)</strong>으로 바꾸면 사내 지체상금 상한(<code>0.10%</code>)과 시방서(<code>0.15%</code>) 충돌, 그리고 폐업 협력사 리스크가 <strong>HIGH</strong>로 탐지되는지 봐요.
          </li>
          <li>
            <strong>개정본 시방서 v2.1 (0.09%) 업로드 시뮬레이션</strong>을 눌러 <code>v2.0</code>이 구버전 제외되고 계약 리스크가 해소되는 흐름을 확인해요.
          </li>
          <li>
            <strong>HWPX 검토 보고서 초안 생성</strong> 후 <code>staff</code> 권한에서는 승인이 차단되고, <code>legal</code>/<code>exec</code> 권한에서만 승인되며 감사 로그에 남는지 확인해요.
          </li>
        </ol>
      </section>

      <div className="ax-code-labs" id="capstone-run">
        <div className="ax-code-labs-head">
          <span className="ax-pillar-tag">
            <Code2 aria-hidden />로컬 FastAPI 준서비스 &amp; 재사용 스킬 실행
          </span>
          <h3>
            실제 <code>.hwpx</code> 생성·다운로드 &amp; 공공 Open API Live 모드 (<code>skills/</code> · <code>capstone/</code>)
          </h3>
          <p>
            브라우저 체험판과 동일한 아키텍처가 저장소의 <code>skills/hwpx-kit</code>, <code>skills/kr-public-api</code>,{" "}
            <code>capstone/</code>에 FastAPI + SQLite 앱으로 구현되어 있습니다. 로컬에서 실행하면 실제 한글/리브레오피스에서 열리는{" "}
            <code>.hwpx</code> 검토 보고서를 다운로드할 수 있어요.
          </p>
        </div>
        <pre className="ax-code-cmd">
          <code>{`# 1) 스킬 & 캡스톤 통합 테스트 (10 passed)
pytest skills/tests capstone/tests

# 2) 로컬 준서비스 실행 (API 키 없이 Replay 모드로 즉시 동작)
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
