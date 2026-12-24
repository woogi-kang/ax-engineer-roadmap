import type { Metadata } from "next";
import Link from "next/link";
import AxDocOpsWorkbench from "@/components/AxDocOpsWorkbench";
import JsonLd from "@/components/JsonLd";
import { More, PageHead } from "@/components/ui";
import { lessons } from "@/lib/ax";
import { REPO_URL, breadcrumbJsonLd, pageMeta, webAppJsonLd } from "@/lib/seo";
import "../study.css";

// 워크벤치는 캡스톤 실행 단계라 마지막 강의(증거 패키지 작성) 바로 앞에 둬요.
const evidenceIndex = lessons.findIndex((l) => l.slug === "evidence");
const lastLesson = lessons[evidenceIndex > 0 ? evidenceIndex - 1 : lessons.length - 1];
const nextLesson = evidenceIndex >= 0 ? lessons[evidenceIndex] : undefined;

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
        crumb={[["AX 엔지니어링", "/ax/"], ["캡스톤 실습"]]}
        title="계약 전에 입찰 서류 검토하기"
        lede="공공 사업에 입찰하려는 회사의 담당자가 되어 두 가지를 확인해요. 늦으면 무는 돈의 비율이 회사 상한을 넘는지, 협력사가 지금도 영업하는지예요."
      />

      <div className="ax-bench">
        <section className="ax-guide" aria-labelledby="wb-guide">
          <h2 id="wb-guide">확인해 볼 순서</h2>
          <ol>
            <li>결과 맨 위의 <strong>위험</strong> 줄에서 계약을 미뤄야 하는 까닭을 읽어요.</li>
            <li>역할을 <strong>법무팀</strong>으로 바꾸고 새로 생긴 위험을 봐요.</li>
            <li><strong>개정 시방서 v2.1</strong>을 체크하고 어떤 위험이 사라지는지 봐요.</li>
            <li><strong>초기화</strong>한 뒤 <strong>HWPX 초안 생성</strong>을 누르고, 누가 승인할 수 있는지 역할을 바꿔 가며 눌러 봐요.</li>
            <li>승인한 뒤 협력사를 바꿔요. 보고서 상태가 실제 업무에서도 그대로여도 될지 적어 두세요. 다음 강의에서 써요.</li>
          </ol>
          <More label="화면에 나오는 말">
            <p>시방서는 만들 것과 계약 조건을 적은 문서예요. 지체상금률은 약속한 날보다 늦을 때 하루마다 무는 돈의 비율이에요. 0.15%면 계약 금액 1억 원에 하루 15만 원, 0.10%면 10만 원이에요.</p>
            <p>문서마다 볼 수 있는 역할이 정해져 있어요(ACL). <code>[시방서 v2.0 · C03]</code>은 시방서 v2.0의 세 번째 조항을 근거로 썼다는 뜻이에요.</p>
          </More>
        </section>
        <AxDocOpsWorkbench />
      </div>

      <p className="ax-note">이 화면은 결과가 코드에 정해져 있는 시뮬레이션이고, 역할도 버튼으로 고를 뿐이에요. 실제 서비스라면 서버가 로그인한 사람과 승인자 목록을 맞춰 봐야 해요. 화면 값과 감사 로그는 옮겨 적어 두었다가 <Link href="/ax/evidence/">캡스톤 증거 패키지 작성</Link>에서 써요.</p>

      <section className="ax-guide" id="capstone-run" aria-labelledby="wb-run">
        <h2 id="wb-run">더 해 보기</h2>
        <p>화면 실습은 여기까지예요. 개발 환경이 있다면 같은 검토를 내 컴퓨터의 서버로도 돌려 볼 수 있어요.</p>
        <More label="내 컴퓨터에서 서버로 실행하기">
        <p>
          서버는 HWPX 파일을 실제로 읽고 검색해서 검토 보고서를 <code>.hwpx</code> 파일로 만들어요. API 키는 없어도 돼요. 공공 API는 저장해 둔 응답을 쓰는 Replay 모드로 돌아가요. 코드는 <a href={`${REPO_URL}/tree/main/capstone`} target="_blank" rel="noopener"><code>capstone/</code></a>과 <a href={`${REPO_URL}/tree/main/skills`} target="_blank" rel="noopener"><code>skills/</code></a> 폴더에 있어요.
        </p>
        <ol>
          <li>
            <strong>준비해요.</strong> 저장소를 받고 가상 환경을 만드는 방법은 <Link href="/ax/setup/">실습 환경 준비</Link> 2절에 있어요. 마쳤다면 <code>labs</code> 폴더에서 가상 환경을 켜고 패키지를 설치한 다음, 저장소 맨 위 폴더로 나와요. Windows PowerShell에서는 첫 줄 대신 <code>.venv\Scripts\Activate.ps1</code>을 쳐요. uv 없이 준비했다면 둘째 줄을 <code>python -m pip install fastapi uvicorn httpx</code>로 바꿔요.
            <pre className="ax-code-cmd">
              <code>{`source .venv/bin/activate
uv pip install fastapi uvicorn httpx
cd ..`}</code>
            </pre>
          </li>
          <li>
            <strong>테스트를 돌려요.</strong> 같은 폴더에서 쳐요. 마지막 줄에 <code>39 passed</code>가 나와야 해요.
            <pre className="ax-code-cmd">
              <code>{`pytest skills/tests capstone/tests`}</code>
            </pre>
          </li>
          <li>
            <strong>서버를 켜요.</strong> <code>Uvicorn running on http://127.0.0.1:8000</code>이 나오면 켜진 거예요. 이 터미널은 그대로 둬요.
            <pre className="ax-code-cmd">
              <code>{`cd capstone
uvicorn app.main:app --port 8000`}</code>
            </pre>
          </li>
          <li>
            <strong>브라우저에서 열어요.</strong> 주소창에 <code>http://127.0.0.1:8000</code>을 쳐요. 역할을 법무팀으로 바꾸고 협력사를 (주)구일엔지니어링으로 고른 뒤 ‘교차 검토 실행’을 누르면 고위험(HIGH) 항목이 2건 나와요. 서버는 문서가 아니라 조항 수를 세요. 그래서 구버전 제외가 2건이고, 일반 담당자로 보면 권한 차단이 3건이에요.
          </li>
          <li>
            <strong>서버를 꺼요.</strong> 서버를 켠 터미널에서 <kbd>Ctrl</kbd>+<kbd>C</kbd>를 눌러요. 만든 보고서와 감사 로그는 <code>capstone/.runtime</code> 폴더에 남아요. 처음 상태로 돌아가려면 서버를 끈 뒤 이 폴더를 지워요.
          </li>
        </ol>
        </More>
      </section>

      <nav className="pn ax-pager" aria-label="이전, 다음 학습">
        <Link href={`/ax/${lastLesson.slug}/`}>
          <span>
            <small>이전 강의</small>
            <b>{lastLesson.title}</b>
          </span>
        </Link>
        {nextLesson ? (
          <Link className="r" href={`/ax/${nextLesson.slug}/`}>
            <span>
              <small>다음 강의</small>
              <b>{nextLesson.title}</b>
            </span>
          </Link>
        ) : (
          <Link className="r" href="/ax/">
            <span>
              <small>전체 목록</small>
              <b>AX 엔지니어링 허브</b>
            </span>
          </Link>
        )}
      </nav>
    </div>
  );
}
