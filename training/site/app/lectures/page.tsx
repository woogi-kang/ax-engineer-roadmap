import type { Metadata } from "next";
import CurriculumList from "@/components/CurriculumList";
import { PageHead } from "@/components/ui";
import JsonLd from "@/components/JsonLd";
import { isNew, load } from "@/lib/content";
import { breadcrumbJsonLd, courseJsonLd, pageMeta } from "@/lib/seo";
import "./lectures.css";

export const metadata: Metadata = pageMeta({
  path: "/lectures/",
  title: "개발 기초 무료 강의 · 파이썬·SQL·Docker·React·Next.js",
  description: "개발 도구, 프로그래밍, 인프라와 데이터베이스, 데이터와 AI, 프런트엔드로 나눈 개발 기초 무료 강의를 기술과 난이도별로 찾아보세요.",
  keywords: ["개발 기초 무료 강의", "파이썬 강의", "Git 강의", "Docker", "SQL", "React", "Next.js", "브라우저 코딩 실습"],
});

export default function LecturesPage() {
  const { areas, chapters, extras } = load();
  const fresh = chapters.filter((c) => isNew(c)).map((c) => c.dir);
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
      <PageHead title="개발 기초" lede="분야별로 과목을 나눠 두었어요. 위에서부터 차례로 들으면 되고, 기술이나 강의 이름으로 찾을 수도 있어요." />
      <CurriculumList areas={areas} extras={extras} fresh={fresh} />
    </>
  );
}
