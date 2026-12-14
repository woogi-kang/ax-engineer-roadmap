import type { Metadata } from "next";
import CurriculumList from "@/components/CurriculumList";
import { PageHead } from "@/components/ui";
import { isNew, load } from "@/lib/content";
import "./lectures.css";

export const metadata: Metadata = {
  title: "개발 기초",
  description: "개발 도구, 프로그래밍, 인프라와 데이터베이스, 데이터와 AI, 프런트엔드로 나눈 개발 기초 강의를 기술과 난이도별로 찾아보세요.",
};

export default function LecturesPage() {
  const { areas, chapters, extras } = load();
  const fresh = chapters.filter((c) => isNew(c)).map((c) => c.dir);
  return (
    <>
      <PageHead title="개발 기초" lede="분야별로 과목을 나눠 두었어요. 위에서부터 차례로 들으면 되고, 기술이나 강의 이름으로 찾을 수도 있어요." />
      <CurriculumList areas={areas} extras={extras} fresh={fresh} />
    </>
  );
}
