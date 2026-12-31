import Link from "next/link";
import { ChevronRight, Search } from "lucide-react";
import { Ic, PageHead } from "@/components/ui";
import "./not-found.css";

const go = [
  ["시작하기", "/start/", "flag"],
  ["개발 기초", "/lectures/", "code-xml"],
  ["AX 엔지니어링", "/ax/", "workflow"],
  ["사례·자료", "/cases/", "folder-open"],
] as const;

/** 배우는 순서 노선이 여기서 끊겼다는 그림. 좁은 화면은 역 사이를 좁혀요 */
function CutLine({ w, className }: { w: number; className: string }) {
  const mid = w / 2;
  return (
    <svg className={`nf-pic ${className}`} viewBox={`0 0 ${w} 100`} width={w} height={100} aria-hidden="true">
      <path d={`M10 60H${mid - 40}`} />
      <circle cx="24" cy="60" r="9" />
      <circle cx={mid - 90} cy="60" r="9" />
      <path className="cut" d={`M${mid - 40} 60H${mid + 30}`} />
      <circle className="here" cx={mid + 56} cy="60" r="20" />
      <text x={mid + 56} y="67">?</text>
    </svg>
  );
}

export default function NotFound() {
  return (
    <div className="nf">
      <CutLine className="wide" w={420} />
      <CutLine className="narrow" w={350} />
      <PageHead title="없는 주소예요" lede="주소가 바뀌었거나 아직 없는 화면이에요." />
      <button type="button" className="search-in nf-find" data-search>
        <Search aria-hidden="true" />
        찾는 내용을 적어 주세요
      </button>
      <ul className="rows" aria-label="갈 곳">
        {go.map(([title, href, icon]) => (
          <li key={href}>
            <Link className="row" href={href}>
              <span className="ib"><Ic n={icon} /></span>
              <span className="tx"><b>{title}</b></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
