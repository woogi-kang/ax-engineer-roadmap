import Link from "next/link";
import { LIB_HREF, LIB_NAME, type LibKey } from "@/lib/site";

export default function LibraryTabs({ on, counts }: { on: LibKey; counts: Record<LibKey, number> }) {
  return (
    <nav className="lb-tabs" aria-label="사례와 자료 묶음">
      {(Object.keys(LIB_HREF) as LibKey[]).map((key) => (
        <Link key={key} href={LIB_HREF[key]} aria-current={on === key ? "page" : undefined}>
          {LIB_NAME[key]} <span className="lb-tn">{counts[key]}</span>
        </Link>
      ))}
    </nav>
  );
}
