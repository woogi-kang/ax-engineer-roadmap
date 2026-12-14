import Link from "next/link";
import { PageHead, SecHead } from "@/components/ui";
import { days } from "./week";
import Workshop from "./Workshop";
import "../study.css";

export const metadata = { title: "AX 엔지니어의 첫 출근" };

export default function FirstWeek() {
  return (
    <div className="ax-study">
      <PageHead
        crumb={[["AX 엔지니어링", "/ax/"], ["첫 출근"]]}
        title={metadata.title}
        lede="가상의 생활용품 회사에 첫 AX 엔지니어로 합류했어요. 세 팀의 요청을 듣고 금요일까지 한 팀과 진행할 실험을 제안해 보세요."
      />
      <Workshop headings={days.map(({ title }) => <SecHead key={title} title={title} />)} />
      <nav className="pn ax-pager" aria-label="이어서 볼 학습">
        <Link href="/ax/#lessons"><span><small>강의 목록</small><b>AX 엔지니어링</b></span></Link>
        <Link className="r" href="/ax/scenarios/"><span><small>다음 실습</small><b>기업별 실무 시뮬레이션</b></span></Link>
      </nav>
    </div>
  );
}
