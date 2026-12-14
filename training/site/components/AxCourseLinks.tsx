import "@/app/ax/study.css";
import Link from "next/link";
import { ArrowLeft, ArrowRight, ChevronRight, FileSpreadsheet, MessagesSquare, FileSearch, type LucideIcon } from "lucide-react";
import { projects } from "@/lib/ax";

export function Entry({href, title, summary, icon: Icon, label}: {
  href: string; title: string; summary?: string; icon?: LucideIcon; label?: string;
}) {
  return (
    <Link className="study-entry" href={href}>
      {Icon && <Icon aria-hidden size={25} strokeWidth={1.7} />}
      {label && <span className="study-no">{label}</span>}
      <span className="study-info"><strong>{title}</strong>{summary && <span>{summary}</span>}</span>
      <ChevronRight size={17} aria-hidden />
    </Link>
  );
}

export function ProjectList() {
  const icons = { report: FileSpreadsheet, support: MessagesSquare, intranet: FileSearch };
  return <nav className="study-list" aria-label="AX 프로젝트">
    {projects.map(p => <Entry key={p.slug} href={`/ax/projects/${p.slug}/`} icon={icons[p.slug]} {...p}/>)}
  </nav>;
}

type Destination = { href: string; title: string };
export function Sequence({prev, next}: {prev: Destination; next: Destination}) {
  return <nav aria-label="학습 순서" className="study-sequence">
    <Link href={prev.href}><ArrowLeft size={17} /> {prev.title}</Link>
    <Link href={next.href}>{next.title} <ArrowRight size={17} /></Link>
  </nav>;
}

export function PageLabel({href, area, label}: {href: string; area: string; label: string}) {
  return <nav className="study-label" aria-label="현재 위치"><Link href={href}>{area}</Link><ChevronRight size={14}/>{label}</nav>;
}
