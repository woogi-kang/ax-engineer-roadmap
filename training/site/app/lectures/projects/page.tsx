import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { load } from "@/lib/content";
import { renderInline } from "@/lib/inline";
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

export default function ProjectsPage() {
  const { stages, projects } = load();
  const list = [...projects].sort((a, b) => a.stageNo - b.stageNo);
  return (
    <>
      <JsonLd data={[breadcrumbJsonLd([["개발 기초", "/lectures/"], ["미니 프로젝트", "/lectures/projects/"]])]} />
      <PageHead
        crumb={[["개발 기초", "/lectures/"], ["미니 프로젝트"]]}
        title="미니 프로젝트"
        lede="과목을 마친 뒤 혼자 만들어 보는 과제예요. 막히면 힌트를 열고, 다 만든 뒤에 예시 답안과 비교해요."
      />
      <ul className="rows proj-list">
        {list.map((p) => (
          <li key={p.dir}>
            <Link className="row" href={`/lectures/projects/${p.dir}/`}>
              <span className="tx">
                <b>{p.title}</b>
                <span dangerouslySetInnerHTML={{ __html: renderInline(p.goal) }} />
              </span>
              <span className="meta"><span>{p.stageTitle}</span><span className="pj-h"><i aria-hidden style={{ width: `${(Number(p.hours) / 6) * 100}%` }} /></span><span className="pj-n">{p.hours}시간</span></span>
              <ChevronRight className="go" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
    </>
  );
}
