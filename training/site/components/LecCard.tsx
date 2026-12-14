import Link from "next/link";
import type { Chapter } from "@/lib/content";
import { Cover, coverSrc } from "./ui";

/** 챕터 표지 카드 */
export default function LecCard({ c, sub }: { c: Chapter; sub?: React.ReactNode }) {
  return (
    <Link className="lc" href={`/chapters/${c.dir}/`}>
      <Cover src={coverSrc(c.no)} />
      <div className="bd">
        <b>
          <span className="lc-seq">{c.seq}</span> {c.title}
        </b>
        <small>{sub ?? c.stageTitle}</small>
      </div>
    </Link>
  );
}
