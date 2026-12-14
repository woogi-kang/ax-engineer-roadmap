import Link from "next/link";
import { LIB_HREF, LIB_NAME, type LibKey } from "@/lib/site";

/** 사례·자료 묶음의 형제 화면 탭(DESIGN.md 4절 .tabs). 개수는 넣지 않아요. */
export default function LibraryTabs({ on }: { on: LibKey }) {
  return (
    <nav className="tabs" aria-label="사례·자료 묶음">
      {(Object.keys(LIB_HREF) as LibKey[]).map((key) => (
        <Link key={key} href={LIB_HREF[key]} aria-current={on === key ? "page" : undefined}>
          {LIB_NAME[key]}
        </Link>
      ))}
    </nav>
  );
}
