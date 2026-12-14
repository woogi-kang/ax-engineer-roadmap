import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { PageHead, SecHead } from "@/components/ui";
import { advanced, axNumber } from "@/lib/ax";

export const metadata = { title: "에이전트 심화" };
export default function Tips() {
  return (
    <>
      <PageHead
        crumb={[["실전 심화", "/tips/"], ["에이전트 심화"]]}
        title="에이전트 심화"
        lede="팀에서 쓰는 AI 에이전트가 무엇을 읽고, 어떤 일을 실행할 수 있을지 정해요."
      />
      <ul className="rows" aria-label="에이전트 심화 강의">
        {advanced.map((h, i) => (
          <li key={h.slug}>
            <Link className="row" href={`/tips/harness/${h.slug}/`}>
              <span className="no">{axNumber(i)}</span>
              <span className="tx"><b>{h.title}</b><span>{h.summary}</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
      <section className="sec">
        <SecHead title="실습에 쓰는 데이터" />
        <ul className="rows">
          <li>
            <Link className="row" href="/ax/projects/support/">
              <span className="tx"><b>고객 문의 처리 시스템</b><span>반품 문의 20건과 정답표로 분류 결과를 확인해요.</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        </ul>
      </section>
    </>
  );
}
