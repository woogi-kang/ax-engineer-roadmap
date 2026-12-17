import Link from "next/link";
import type { Chapter } from "@/lib/content";
import { Cover, coverSrc } from "./ui";

/** 챕터 표지 카드. 표지 그림이 있으니 공통 카드(.card) 모양이에요. */
export default function LecCard({ c, sub }: { c: Chapter; sub?: React.ReactNode }) {
  return (
    <Link className="card lec-card" href={`/chapters/${c.dir}/`}>
      <Cover src={coverSrc(c.no)} />
      <span className="bd">
        <b>
          <span className="lc-seq">{c.seq}</span> {c.title}
        </b>
        <small>{sub ?? c.stageTitle}</small>
      </span>
    </Link>
  );
}
