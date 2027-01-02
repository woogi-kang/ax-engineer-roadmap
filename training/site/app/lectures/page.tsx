import type { Metadata } from "next";
import CurriculumList from "@/components/CurriculumList";
import JsonLd from "@/components/JsonLd";
import { problemCases } from "@/lib/cases";
import { load } from "@/lib/content";
import { breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./lectures.css";

export const metadata: Metadata = pageMeta({
  path: "/lectures/",
  title: "개발 기초 무료 강의 · 파이썬·SQL·Docker·React·Next.js",
  description: "개발 도구, 프로그래밍, 인프라와 데이터베이스, 데이터와 AI, 프런트엔드로 나눈 개발 기초 무료 강의를 기술과 난이도별로 찾아보세요.",
  keywords: ["개발 기초 무료 강의", "파이썬 강의", "Git 강의", "Docker", "SQL", "React", "Next.js", "브라우저 코딩 실습"],
});

export default function LecturesPage() {
  const { areas, stages, extras, projects } = load();
  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([["개발 기초", "/lectures/"]]),
          courseJsonLd({
            name: "개발 기초 무료 강의 커리큘럼",
            description: "터미널, Git, 파이썬, Docker, 데이터베이스, 데이터 분석, React, Next.js를 슬라이드와 브라우저 실습으로 익히는 무료 강의예요.",
            path: "/lectures/",
            items: stages.map((s) => ({ name: s.title, path: s.href })),
          }),
        ]}
      />
      <noscript><style>{`.catalog-results .stage[hidden] { display: grid !important; }`}</style></noscript>
      <CurriculumList areas={areas} extras={extras} projects={projects.length} cases={problemCases().length} />
    </>
  );
}
