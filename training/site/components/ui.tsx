// 여러 화면이 같이 쓰는 작은 조각이에요. 서버에서 그리는 컴포넌트예요(브라우저 쪽 컴포넌트에서는 lucide-react를 직접 불러요).
import { Fragment } from "react";
import Link from "next/link";
import { icons, ChevronRight } from "lucide-react";
import { DARK_LOGOS, LOGOS, logoSrc, type LogoKey } from "@/lib/logos";

export type IconName = string;
const pascal = (n: string) => n.replace(/(^|-)([a-z0-9])/g, (_, __, c: string) => c.toUpperCase());

/** lucide 아이콘을 이름(kebab-case)으로 그려요 */
export function Ic({ n, className = "i" }: { n: IconName; className?: string }) {
  const C = icons[pascal(n) as keyof typeof icons];
  if (!C) throw new Error(`없는 아이콘 ${n}`);
  return <C className={className} aria-hidden="true" />;
}

/** 도구 로고 그림 */
export function Logo({ k, size = 28 }: { k: LogoKey; size?: number }) {
  return (
    // eslint-disable-next-line @next/next/no-img-element
    <img className={`lg${DARK_LOGOS.includes(k) ? " dk" : ""} lg-${k}`} src={logoSrc(k)} alt={LOGOS[k].title} title={LOGOS[k].title} width={size} height={size} style={{ "--s": `${size}px` } as React.CSSProperties} />
  );
}
/** 챕터 표지 그림 주소 */
export const coverSrc = (no: string) => `/img/covers/${no}.jpg`;
export const extraCoverSrc = (dir: string) => `/img/covers/x-${dir}.jpg`;
/** 현재 위치 */
export function Crumb({ items }: { items: [string, string?][] }) {
  return (
    <nav className="crumb" aria-label="현재 위치">
      {items.map(([t, h], n) => (
        <Fragment key={n}>
          {h ? <Link href={h}>{t}</Link> : <span aria-current="page">{t}</span>}
          {n < items.length - 1 && <ChevronRight aria-hidden="true" />}
        </Fragment>
      ))}
    </nav>
  );
}

/** 화면 머리: 아이콘(또는 로고)과 제목, 한 줄 설명 */
/** 화면 머리. DESIGN.md 4.1: 두 단계 아래 화면부터 crumb을 넘기고, 제목 옆에 개수를 쓰지 않는다. */
export function PageHead({ icon, eyebrow, title, lede, crumb, acts }: { icon?: React.ReactNode; eyebrow?: React.ReactNode; title: React.ReactNode; lede?: React.ReactNode; crumb?: [string, string?][]; acts?: React.ReactNode }) {
  return (
    <header className="ph">
      {crumb && <Crumb items={crumb} />}
      <div className="th">
        {icon}
        <div>
          {eyebrow && <span className="eyebrow">{eyebrow}</span>}
          <h1>{title}</h1>
        </div>
      </div>
      {lede && <p className="lede">{lede}</p>}
      {acts && <div className="acts">{acts}</div>}
    </header>
  );
}

/** 절 머리 */
export function SecHead({ title, right, as: H = "h2" }: { title: React.ReactNode; right?: React.ReactNode; as?: "h2" | "h3" }) {
  return (
    <div className="sh">
      <H>{title}</H>
      {right}
    </div>
  );
}

