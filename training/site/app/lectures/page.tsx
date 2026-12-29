import type { Metadata } from "next";
import CurriculumList from "@/components/CurriculumList";
import JsonLd from "@/components/JsonLd";
import { isNew, load } from "@/lib/content";
import { chapterLogo } from "@/lib/logos";
import startPaths from "@/content/start-paths.json";
import { breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./lectures.css";

export const metadata: Metadata = pageMeta({
  path: "/lectures/",
  title: "개발 기초 무료 강의 · 파이썬·SQL·Docker·React·Next.js",
  description: "개발 도구, 프로그래밍, 인프라와 데이터베이스, 데이터와 AI, 프런트엔드로 나눈 개발 기초 무료 강의를 기술과 난이도별로 찾아보세요.",
  keywords: ["개발 기초 무료 강의", "파이썬 강의", "Git 강의", "Docker", "SQL", "React", "Next.js", "브라우저 코딩 실습"],
});

export default function LecturesPage() {
  const { areas, chapters, extras, projects } = load();
  const fresh = chapters.filter((c) => isNew(c)).map((c) => c.dir);
  const path = startPaths.paths.new.chapters.map((no) => {
    const c = chapters.find((x) => x.no === no)!;
    return { dir: c.dir, title: c.title, logo: chapterLogo(c.no, c.track, c.dir), stageNo: c.stageNo };
  });
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([["개발 기초", "/lectures/"]]),
          courseJsonLd({
            name: "개발 기초 무료 강의 커리큘럼",
            description: "터미널, Git, 파이썬, Docker, 데이터베이스, 데이터 분석, React, Next.js를 슬라이드와 브라우저 실습으로 익히는 무료 강의예요.",
            path: "/lectures/",
            items: chapters.map((c) => ({ name: `${c.label} · ${c.title}`, path: `/chapters/${c.dir}/` })),
          }),
        ]}
      />
      <noscript><style>{`.catalog-results .stage[hidden] { display: grid !important; }`}</style></noscript>
      <CurriculumList areas={areas} extras={extras} fresh={fresh} path={path} projects={projects.length} />
    </>
  );
}
