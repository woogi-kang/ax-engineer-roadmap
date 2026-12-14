import type { Metadata } from "next";
import CurriculumList from "@/components/CurriculumList";
import { PageHead } from "@/components/ui";
import { isNew, load } from "@/lib/content";
import "./lectures.css";

export const metadata: Metadata = {
  title: "개발 기초",
  description: "터미널부터 파이썬, 데이터베이스, React, Next.js까지 과목과 난이도별로 강의를 찾아보세요.",
};

export default function LecturesPage() {
  const { stages, chapters, extras } = load();
  const fresh = chapters.filter((c) => isNew(c)).map((c) => c.dir);
  return (
    <>
      <PageHead title="개발 기초" lede="터미널부터 파이썬, 데이터베이스, React, Next.js까지 단계 순서대로 들어요. 과목이나 강의 이름으로 찾을 수도 있어요." />
      <CurriculumList stages={stages} extras={extras} fresh={fresh} />
    </>
  );
}
