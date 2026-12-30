import type { Metadata } from "next";
import Link from "next/link";
import AxDesignLab from "@/components/AxDesignLab";
import Fold from "@/components/ax/Fold";
import JsonLd from "@/components/JsonLd";
import { PageHead } from "@/components/ui";
import { breadcrumbJsonLd, pageMeta, webAppJsonLd } from "@/lib/seo";
import "../study.css";

const TITLE = "우리 회사에 맞는 AI 고르기";
const DESC = "월 예산, 하루 요청 수, 개인정보와 사내 GPU 보유 여부에 따라 사내 검색·외부 API·사내 모델 중 가능한 구조를 비교해요.";

export const metadata: Metadata = pageMeta({
  path: "/ax/lab/",
  title: "기업 AI 아키텍처 설계 · GPU·예산·보안 시뮬레이터",
  description: DESC,
  keywords: ["기업 AI 아키텍처 설계", "로컬 LLM vs 외부 API", "사내 RAG 설계", "AI 인프라 비용 시뮬레이터"],
});

export default function Lab() {
  return (
    <div className="ax-study">
      <JsonLd data={[breadcrumbJsonLd([["AX 엔지니어링", "/ax/"], [TITLE, "/ax/lab/"]]), webAppJsonLd({ name: TITLE, description: DESC, path: "/ax/lab/" })]} />
      <PageHead crumb={[["AX 엔지니어링", "/ax/"], ["실험실"]]} title={TITLE} lede="조건을 바꾸면 쓸 수 있는 방법이 달라져요." />
      <AxDesignLab>
      <section className="ax-sec" aria-labelledby="lab-guide">
        <h2 id="lab-guide">바꿔 보세요</h2>
        <ol className="ax-try">
          <li>사내 GPU와 개인정보를 모두 꺼 봐요</li>
          <li>외부 API를 켜면 무엇이 바뀌는지 봐요</li>
          <li>사내 GPU를 켜고 하루 요청을 3000건으로 늘려 봐요</li>
        </ol>
        <Fold title="풀이 확인하기">
          <p>처음 상태는 사내 모델이고 월 35만 원, 1.5초예요. 외부 API는 쓰지 않기로 했고 개인정보도 밖으로 보낼 수 없어서 빠져요.</p>
          <ol>
            <li>문서 검색만 남고 월 5만 원이에요. 개인정보를 꺼도 외부 API는 여전히 막혀 있어요.</li>
            <li>외부 API로 바뀌고 월 20만 원, 2.5초예요.</li>
            <li>다시 문서 검색이에요. 사내 모델은 하루 2,000건을 넘어서, 외부 API는 월 95만 원으로 예산 50만 원을 넘어서 빠져요. 담당자가 찾은 원문을 읽고 답을 써요.</li>
          </ol>
          <p>회사 규칙과 권한까지 넣은 과제는 <Link href="/ax/enterprise/">기업 환경과 보안</Link>의 실습 2에, 하루 요청 수에 따라 한 건 비용을 셈하는 과제는 <Link href="/ax/cost-control/">비용 한도와 사용량 통제</Link>에 있어요.</p>
        </Fold>
      </section>
      </AxDesignLab>
    </div>
  );
}
