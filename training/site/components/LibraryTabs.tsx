import Link from "next/link";
import { LIB_GROUP, LIB_HREF, LIB_NAME, type LibKey } from "@/lib/site";

/** 사례·자료 묶음의 형제 화면 탭(DESIGN.md 4절 .tabs). 개수는 넣지 않아요. */
export default function LibraryTabs({ on }: { on: LibKey | "all" }) {
  return (
    <nav className="tabs" data-lib="" aria-label="사례·자료 묶음">
      <Link href="/cases/" aria-current={on === "all" ? "page" : undefined}>
        전체
      </Link>
      {LIB_GROUP.map((key) => (
        <Link key={key} href={LIB_HREF[key]} aria-current={on === key ? "page" : undefined}>
          {LIB_NAME[key]}
        </Link>
      ))}
    </nav>
  );
}
