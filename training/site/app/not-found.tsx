import Link from "next/link";
import { ChevronRight, Search } from "lucide-react";
import { PageHead } from "@/components/ui";

const go = [
  ["홈", "/"],
  ["시작하기", "/start/"],
  ["로드맵", "/roadmap/"],
  ["AX 실무", "/ax/"],
  ["개발 기초", "/lectures/"],
  ["사례·자료", "/cases/"],
  ["용어집", "/glossary/"],
] as const;

export default function NotFound() {
  return (
    <>
      <PageHead
        eyebrow="404"
        title="없는 주소예요"
        lede="주소가 바뀌었거나 아직 없는 화면이에요. 아래에서 검색하거나 주요 화면으로 이동해 보세요."
        acts={
          <button type="button" className="btn pri" data-search>
            <Search aria-hidden="true" />
            사이트 검색하기
          </button>
        }
      />
      <ul className="rows" aria-label="갈 곳">
        {go.map(([t, h]) => (
          <li key={h}>
            <Link className="row" href={h}>
              <span className="tx">
                <b>{t}</b>
              </span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
