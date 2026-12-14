import { ChevronRight } from "lucide-react";
import Link from "next/link";

export type StudyLink = { href: string; title: string; summary: string; no?: string; group?: string };

export default function StudyRows({ label, items }: { label: string; items: StudyLink[] }) {
  return (
    <nav className="rows" aria-label={label}>
      {items.map(({ href, title, summary, no, group }) => (
        <Link className="row" href={href} data-f={group} key={href}>
          {no && <span className="no">{no}</span>}
          <span className="tx"><strong>{title}</strong><span>{summary}</span></span>
          <ChevronRight className="go" aria-hidden />
        </Link>
      ))}
    </nav>
  );
}
