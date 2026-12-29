"use client";
import { useState } from "react";
import Link from "next/link";
import { Building2, ChevronRight, Factory, Landmark, Rocket, Scale, Store, Wrench, type LucideIcon } from "lucide-react";
import { SIMS, type Org } from "@/lib/sims";

const ICON: Record<Org, LucideIcon> = { "1인 사업자": Store, 스타트업: Rocket, 중소기업: Wrench, 중견기업: Factory, 공기업: Landmark, 정부기관: Scale, 대기업: Building2 };
const FIRST = 12;

/** 조직별로 거르고, 처음에는 열두 편만 보여 줘요. 접힌 편도 HTML에는 들어 있어요. */
export default function SimList() {
  const [org, setOrg] = useState<Org | null>(null);
  const [all, setAll] = useState(false);
  const shown = (i: number) => (org ? SIMS[i].org === org : all || i < FIRST);
  return (
    <>
      <div className="fchips ax-chips" role="group" aria-label="조직">
        <button type="button" aria-pressed={!org} onClick={() => setOrg(null)}>전체</button>
        {(Object.keys(ICON) as Org[]).map((o) => <button key={o} type="button" aria-pressed={org === o} onClick={() => setOrg(o)}>{o}</button>)}
      </div>
      <ul className="rows ax-rows">
        {SIMS.map((s, i) => {
          const I = ICON[s.org];
          return (
            <li key={s.slug} hidden={!shown(i)}>
              <Link className="row" href={`/ax/sim/${s.slug}/`}>
                <span className="ib"><I aria-hidden="true" /></span>
                <span className="tx"><b>{s.title}</b><span><i>{s.org} · </i>{s.what}</span></span>
                <span className="org">{s.org}</span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          );
        })}
      </ul>
      {!org && !all && <button type="button" className="btn ax-more" onClick={() => setAll(true)}>{SIMS.length - FIRST}편 더 보기</button>}
    </>
  );
}
