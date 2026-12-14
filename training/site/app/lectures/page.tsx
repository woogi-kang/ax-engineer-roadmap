import type { Metadata } from "next";
import CurriculumList from "@/components/CurriculumList";
import { isNew, load } from "@/lib/content";
import "./lectures.css";

export const metadata: Metadata = {
  title: "개발 기초",
  description: "터미널부터 파이썬, 데이터베이스, React, Next.js까지 과목과 난이도별로 강의를 찾아보세요.",
};

export default function LecturesPage() {
  const { stages, chapters, extras } = load();
  const fresh = chapters.filter((c) => isNew(c)).map((c) => c.dir);
  return <CurriculumList stages={stages} extras={extras} fresh={fresh} />;
}
