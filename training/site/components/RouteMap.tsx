import Link from "next/link";
import "./route-map.css";

export type RouteStop = { href: string; name: string; sub?: string };
export type Route = { href: string; name: string; note: string; stops: RouteStop[] };

/** 커리큘럼 노선도. 과정이 노선, 분야나 파트가 역이에요. 위에서 아래, 왼쪽에서 오른쪽이 듣는 순서예요. */
export default function RouteMap({ routes, className = "" }: { routes: Route[]; className?: string }) {
  return (
    <nav className={`rmap ${className}`} aria-label="교육 과정">
      {routes.map((r, i) => (
        <section className="rmap-route" key={r.href} style={{ "--rt": `var(--rt-${i + 1})`, "--n": r.stops.length } as React.CSSProperties}>
          <h2>
            <Link href={r.href}>{r.name}</Link>
          </h2>
          <p>{r.note}</p>
          <ol>
            {r.stops.map((s, k) => (
              <li key={s.href} style={{ "--k": k } as React.CSSProperties}>
                <Link href={s.href}>
                  <b>{s.name}</b>
                  {s.sub && <span>{s.sub}</span>}
                </Link>
              </li>
            ))}
          </ol>
        </section>
      ))}
    </nav>
  );
}
