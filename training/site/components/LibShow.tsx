// 사례·자료 화면(/cases/, /library/)이 같이 쓰는 조각이에요. 모양은 app/library/library.css에 있어요.
import Link from "next/link";
import { ArrowUpRight, Check, ChevronRight, UserRound, X } from "lucide-react";
import { ORG_FULL, ORG_LOGO, ORG_NAME, ORG_WIDE } from "@/lib/library";
import type { Step } from "@/lib/library-show";
import { Crumb, Ic, SecHead } from "./ui";

/** 상세 화면 머리: 로고가 있으면 제목 왼쪽에 둬요 */
export function LibHead({ title, lede, icon }: { title: string; lede: string; icon?: React.ReactNode }) {
  return (
    <header className={icon ? "ph lb-head has-ic" : "ph lb-head"}>
      {icon}
      <div>
        <h1>{title}</h1>
        <p className="lede">{lede}</p>
      </div>
    </header>
  );
}

/** 상세 화면 틀: 왼쪽 글(760px)과 오른쪽 옆 칸. 휴대폰에서는 옆 칸이 머리 바로 아래로 와요. */
export function LibRead({ crumb, head, aside, children, toc }: { crumb: [string, string][]; head: React.ReactNode; aside: React.ReactNode; children: React.ReactNode; toc?: boolean }) {
  return (
    <>
      <Crumb items={crumb} />
      <div className={toc ? "lb-read has-toc" : "lb-read"}>
        {head}
        <aside className="lb-side">{aside}</aside>
        <div className="lb-body">{children}</div>
      </div>
    </>
  );
}

/** 절: 제목과 한 줄 설명 */
export function Sec({ title, sub, id, className, right, children }: { title: React.ReactNode; sub?: React.ReactNode; id?: string; className?: string; right?: React.ReactNode; children: React.ReactNode }) {
  return (
    <section className={className ? `sec ${className}` : "sec"} id={id}>
      <SecHead title={title} right={right} />
      {sub && <p className="lb-sub">{sub}</p>}
      {children}
    </section>
  );
}

/** 일이 흘러가는 순서. 파란 사람 표시는 사람이 확인하는 단계예요. */
export function Flow({ steps }: { steps: Step[] }) {
  const n = steps.length;
  const cols = n <= 5 ? n : n === 6 ? 3 : 4;
  return (
    <>
      <ol className={`lb-flow c${cols}`}>
        {steps.map(([t, who], k) => (
          <li key={t} className={who ? "is-human" : undefined}>
            <span className="dot">{who ? <UserRound role="img" aria-label="사람이 확인" /> : k + 1}</span>
            <b>{t}</b>
          </li>
        ))}
      </ol>
      {steps.some(([, who]) => who) && (
        <p className="lb-legend">
          <UserRound aria-hidden="true" />
          사람이 확인하는 단계
        </p>
      )}
    </>
  );
}

/** ✓ 또는 ✕ 목록 */
export function Checks({ items, no }: { items: React.ReactNode[]; no?: boolean }) {
  return (
    <ul className={no ? "lb-checks no" : "lb-checks"}>
      {items.map((x, k) => (
        <li key={k}>
          {no ? <X aria-hidden="true" /> : <Check aria-hidden="true" />}
          <span>{x}</span>
        </li>
      ))}
    </ul>
  );
}

/** 옆 칸의 이름과 값 */
export function Facts({ items }: { items: [string, React.ReactNode][] }) {
  return (
    <dl className="lb-facts">
      {items.map(([k, v]) => (
        <div key={k}>
          <dt>{k}</dt>
          <dd>{v}</dd>
        </div>
      ))}
    </dl>
  );
}

/** 난이도: 막대가 높을수록 어려워요 */
export function Level({ v }: { v: number }) {
  return (
    <span className="lb-level" role="img" aria-label={`난이도 5단계 중 ${v}`} title={`난이도 ${v} / 5`}>
      {[1, 2, 3, 4, 5].map((k) => (
        <i key={k} className={k <= v ? "on" : undefined} />
      ))}
    </span>
  );
}

/** 옆 칸의 이어 볼 것 */
export function SideLinks({ title, items }: { title: string; items: { t: string; s?: string; h: string }[] }) {
  if (!items.length) return null;
  return (
    <div className="lb-also">
      <h2>{title}</h2>
      <ul>
        {items.map((x) => (
          <li key={x.h}>
            <Link href={x.h}>
              <span>
                <b>{x.t}</b>
                {x.s && <small>{x.s}</small>}
              </span>
              <ChevronRight aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** 아이콘이 붙은 한 줄 값 */
export function IconRows({ items }: { items: [string, string, string][] }) {
  return (
    <ul className="lb-irows">
      {items.map(([ic, a, b]) => (
        <li key={a + b}>
          <Ic n={ic} />
          <b>{a}</b>
          <span>{b}</span>
        </li>
      ))}
    </ul>
  );
}

/** 접는 줄 */
export function Fold({ title, id, children }: { title: React.ReactNode; id?: string; children: React.ReactNode }) {
  return (
    <details className="lb-fold" id={id}>
      <summary>
        <span>{title}</span>
        <ChevronRight aria-hidden="true" />
      </summary>
      <div>{children}</div>
    </details>
  );
}

/** 출처 */
export function Sources({ items, children }: { items: { t: string; s: string; h: string }[]; children?: React.ReactNode }) {
  return (
    <section className="sec lb-src">
      <SecHead title="출처" />
      <ul className="rows">
        {items.map((x) => (
          <li key={x.h}>
            <a className="row" href={x.h} target="_blank" rel="noopener">
              <span className="tx">
                <b>{x.t}</b>
                <span>{x.s}</span>
              </span>
              <ArrowUpRight className="lb-out" aria-hidden="true" />
            </a>
          </li>
        ))}
      </ul>
      {children}
    </section>
  );
}

/** 이전, 다음 */
export function PrevNext({ label, prev, next }: { label: string; prev?: { t: string; h: string }; next?: { t: string; h: string } }) {
  return (
    <nav className="pn lb-pn" aria-label={label}>
      {prev ? (
        <Link href={prev.h}>
          <span>
            <small>이전</small>
            <b>{prev.t}</b>
          </span>
        </Link>
      ) : (
        <span className="empty" />
      )}
      {next && (
        <Link className="r" href={next.h}>
          <span>
            <small>다음</small>
            <b>{next.t}</b>
          </span>
        </Link>
      )}
    </nav>
  );
}

/** 줄 앞의 조직 로고 칸. 로고 파일이 없으면 이름 첫 글자를 적어요(가짜 로고처럼 꾸미지 않아요). */
export function OrgTile({ id, org, size }: { id: string; org: string; size?: "sm" | "lg" }) {
  const f = ORG_LOGO[id];
  const name = (f && ORG_NAME[f]) || org.replace(/\s*\([^)]*\)\s*/g, "");
  return (
    <span className={["lb-org", size, f && ORG_WIDE.has(f) && "wide", f && ORG_FULL.has(f) && "full"].filter(Boolean).join(" ")} title={f ? `${name} 로고` : name}>
      {f ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={`/img/orgs/${f}`} alt={size === "sm" ? "" : `${name} 로고`} loading="lazy" decoding="async" />
      ) : (
        <span aria-hidden="true">{org[0]}</span>
      )}
    </span>
  );
}

export const orgShort = (org: string) => org.replace(/ 외$/, "").replace(/\s*\([^)]*\)$/, "");

/** 가로 막대. 가장 큰 값이 끝까지 차요. */
export function Bars({ items, max }: { items: { t: string; n: number; h: string }[]; max: number }) {
  return (
    <ul className="lb-bars">
      {items.map((x) => (
        <li key={x.t}>
          <Link className="lb-bar" href={x.h}>
            <span>{x.t}</span>
            <i>
              <i style={{ width: `${((x.n / max) * 100).toFixed(1)}%` }} />
            </i>
            <b>{x.n}</b>
          </Link>
        </li>
      ))}
    </ul>
  );
}
