import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { projects } from "@/lib/ax";
import { LIB_HREF, LIB_NAME, type LibKey } from "@/lib/site";
import { PageHead, SecHead } from "@/components/ui";
import "./cases.css";

export const metadata = { title: "사례·자료" };

/** 묶음마다 한 줄 설명. 각 화면 머리 설명과 같은 내용이에요. */
const GROUP_DESC: Record<LibKey, string> = {
  cases: "업무 하나를 처음부터 끝까지 설계해 본 연습용 사례예요.",
  public: "회사와 기관이 직접 공개한 AX 업무 사례와 근거예요.",
  failures: "AI를 도입했다가 멈추거나 되돌린 공개 기록과 점검표예요.",
  templates: "업무를 바꿀 때 빠뜨리기 쉬운 판단과 책임을 확인하는 양식이에요.",
  jobs: "AX, AI Agent, FDE 채용 공고를 달마다 모았어요.",
};

export default function Cases() {
  return (
    <>
      <PageHead title="사례·자료" lede="업무 사례, 공개 기록, 양식, 채용 공고를 모았어요. 볼 묶음을 골라요." />
      <ul className="rows">
        {(Object.keys(LIB_HREF) as LibKey[]).map((k) => (
          <li key={k}>
            <Link className="row" href={LIB_HREF[k]}>
              <span className="tx">
                <b>{LIB_NAME[k]}</b>
                <span>{GROUP_DESC[k]}</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>

      <section className="sec">
        <SecHead title="실습 데이터와 코드" />
        <ul className="rows">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="row" href={`/ax/projects/${p.slug}/`}>
                <span className="tx">
                  <b>{p.title}</b>
                  <span>{p.summary}</span>
                </span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
          <li>
            <Link className="row" href="/ax/lab/">
              <span className="tx">
                <b>우리 회사에 맞는 AI 설계하기</b>
                <span>예산, 외부 통신, GPU 조건을 바꿔 시스템 구성을 비교해 봐요.</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        </ul>
      </section>
    </>
  );
}
