import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { ghBlob } from "@/lib/roadmap";
import { library, homeOf, regionKo, stageTone, IND_KO } from "@/lib/library";
import { PageHead } from "@/components/ui";
import LibTiles from "@/components/LibTiles";
import LibFilter from "@/components/LibFilter";
import OrgMark from "@/components/OrgMark";
import "../library.css";

export const metadata: Metadata = { title: "공개 AX 사례" };

const count = <T,>(xs: T[], f: (x: T) => string) => {
  const m = new Map<string, number>();
  for (const x of xs) m.set(f(x), (m.get(f(x)) ?? 0) + 1);
  return [...m.entries()].sort((a, b) => b[1] - a[1]);
};
const STAGE_ORDER = ["operation", "limited-operation", "pilot", "adjusted-operation", "unknown"];
const VERIFY_ORDER = ["cross-checked", "self-reported", "none"];

export default function PublicPage() {
  const lib = library();
  const P = lib.pub;
  const src = "research/public-ax-cases.md";
  const stages = count(P, (p) => p.stage).sort((a, b) => STAGE_ORDER.indexOf(a[0]) - STAGE_ORDER.indexOf(b[0]));
  const verifies = count(P, (p) => p.verify).sort((a, b) => VERIFY_ORDER.indexOf(a[0]) - VERIFY_ORDER.indexOf(b[0]));
  const inds = count(P, (p) => p.ind);

  return (
    <>
      <PageHead crumb={[["사례·자료", "/cases/"], ["공개 AX 사례"]]} title="공개 AX 사례" lede="회사와 기관이 직접 공개한 AX 업무 사례예요. 사례를 누르면 업무 흐름과 근거를 볼 수 있어요." />
      <LibTiles on="public" />

      <LibFilter
        target="#pub-list"
        search="회사, 업무 찾기"
        unit="개"
        groups={[
          { key: "home", label: "국내/해외", options: [{ value: "kr", label: "국내" }, { value: "abroad", label: "해외" }] },
          { key: "ind", label: "산업", kind: "select", options: inds.map(([i]) => ({ value: i, label: IND_KO[i] ?? i })) },
          { key: "stage", label: "도입 단계", kind: "select", options: stages.map(([s]) => ({ value: s, label: lib.stageKo(s) })) },
          { key: "verify", label: "성과 검증", kind: "select", options: verifies.map(([v]) => ({ value: v, label: lib.verifyKo(v) })) },
        ]}
      />

      <ul className="rows" id="pub-list">
        {P.map((p) => (
          <li key={p.id} id={p.id} data-item="" data-home={homeOf(p.region)} data-stage={p.stage} data-verify={p.verify} data-ind={p.ind} data-q={`${p.id} ${p.org} ${p.w} ${IND_KO[p.ind] ?? ""}`}>
            <Link className="row" href={`/library/public/${p.id}/`}>
              <span className="tx">
                <b>{p.org}</b>
                <span>{p.w}</span>
                <small>
                  {regionKo(p.region)} · {IND_KO[p.ind] ?? p.ind}
                </small>
              </span>
              <span className="meta">
                <OrgMark id={p.id} org={p.org} />
                <span className={`badge ${stageTone(p.stage)}`}>{lib.stageKo(p.stage)}</span>
              </span>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
      <p className="lb-note">
        성과는 회사가 직접 밝힌 내용이고 독립 검증이 아니에요. 상표는 각 회사의 것이에요(<Link className="lk" href="/legal/">이용 안내</Link>). 원본: <a className="lk" href={ghBlob(src)}>research/public-ax-cases.md</a>
      </p>
    </>
  );
}
