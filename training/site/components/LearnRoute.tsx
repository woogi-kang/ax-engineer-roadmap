import Link from "next/link";
import { Ic, Logo, type IconName } from "@/components/ui";
import type { LogoKey } from "@/lib/logos";
import "./learn-route.css";

export type RouteStop = { href: string; name: string; count: string; pin?: string; items: { href: string; name: string; logo?: LogoKey; icon?: IconName }[] };

/** 첫 화면의 배우는 순서. 분야가 역이고, 시작하기 좋은 역에는 깃발을 달아요. 좁은 화면에서는 세로 노선이에요. */
export default function LearnRoute({ stops, className = "" }: { stops: RouteStop[]; className?: string }) {
  return (
    <ol className={`lr ${className}`}>
      {stops.map((s) => (
        <li key={s.href} className={s.pin ? "is-pin" : undefined}>
          <Link className="lr-stop" href={s.href}>
            <b>{s.name}</b>
            <small>{s.count}</small>
          </Link>
          {s.pin && <span className="lr-pin">{s.pin}</span>}
          <ul>
            {s.items.map((x) => (
              <li key={x.name}>
                <Link href={x.href}>
                  {x.logo ? <Logo k={x.logo} size={26} /> : <Ic n={x.icon!} className="lr-ic" />}
                  <span className="lr-name">{x.name}</span>
                </Link>
              </li>
            ))}
          </ul>
        </li>
      ))}
    </ol>
  );
}
