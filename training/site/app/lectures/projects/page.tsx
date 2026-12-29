import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load } from "@/lib/content";
import FilterChips from "@/components/FilterChips";
import display from "@/content/course-display.json";
import { Logo, PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "./projects.css";

export const metadata: Metadata = pageMeta({
  path: "/lectures/projects/",
  title: "과목별 미니 프로젝트 · 배운 걸 혼자 다시 써 보기",
  description: "터미널과 Git, 파이썬 같은 과목을 마친 뒤 혼자 만들어 보는 복습 프로젝트예요. 단계마다 할 일과 확인 방법, 힌트, 예시 답안이 있어요.",
  keywords: ["미니 프로젝트", "복습 과제", "파이썬 실습 과제", "Git 실습", "개발 기초 무료 강의"],
});

/** 목록에 쓰는 짧은 설명. 자세한 목표는 프로젝트 화면에 있어요. */
const goals: Record<string, string> = display.projectGoals;

export default function ProjectsPage() {
  const { stages, projects } = load();
  const list = [...projects].sort((a, b) => a.stageNo - b.stageNo);
  return (
    <>
      <JsonLd data={[breadcrumbJsonLd([["개발 기초", "/lectures/"], ["미니 프로젝트", "/lectures/projects/"]])]} />
      <PageHead
        crumb={[["개발 기초", "/lectures/"], ["미니 프로젝트"]]}
        title="미니 프로젝트"
        lede="과목 하나를 마칠 때마다 하나씩 만들어 봐요."
      />
      <div className="filters">
        <FilterChips target="#proj-list" param="level" label="난이도" options={[...new Set(list.map((p) => p.level))].map((v) => ({ value: v, label: v }))} />
      </div>
      <ul className="rows" id="proj-list">
        {list.map((p) => (
          <li key={p.dir} data-f={p.level}>
            <Link className="row" href={`/lectures/projects/${p.dir}/`}>
              <span className="ib"><Logo k={p.dir === "offline-inbox" ? "ollama" : stages[p.stageNo - 1].logo} size={28} /></span>
              <span className="tx">
                <b>{p.title}</b>
                <span>{goals[p.dir] ?? `${p.stageTitle} 복습`}</span>
              </span>
              <span className="lv pj-lv" data-lv={p.level}>{p.level}</span>
              <span className="pj-n">{p.hours}시간</span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
