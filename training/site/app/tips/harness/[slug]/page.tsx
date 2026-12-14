import { notFound } from "next/navigation";
import { Entry, PageLabel, Sequence } from "@/components/AxCourseLinks";
import { advanced, axNumber, lessons } from "@/lib/ax";
import { pageText } from "@/lib/study";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => advanced.map(({slug}) => ({slug}));
const find = (slug: string) => advanced.find(h => h.slug === slug) ?? notFound();
export async function generateMetadata({params}: Props) {
  const {title, summary} = find((await params).slug);
  return {title, description: summary};
}
export default async function Deep({params}: Props) {
  const lesson = find((await params).slug);
  const i = advanced.indexOf(lesson);
  const to = (n: number) => ({href: `/tips/harness/${advanced[n].slug}/`, title: advanced[n].title});
  return <div className="ax-study">
    <PageLabel area="실전 심화" href="/tips/harness/" label={`하네스 ${axNumber(i)}`} />
    <h1 className="page-title">{lesson.title}</h1>
    <article className="prose" dangerouslySetInnerHTML={{__html: await pageText("harness", lesson.slug)}}/>
    <h2 className="study-section">관련 AX 수업</h2>
    <nav className="study-list" aria-label="관련 AX 수업">
      {lessons.map((l,j) => l.extra === lesson.slug && <Entry key={l.slug} href={`/ax/${l.slug}/`} title={l.title} label={`AX ${axNumber(j)}`} />)}
      <Entry href="/ax/projects/support/#files" title="반품 문의와 평가 파일 받기" label="실습"/>
    </nav>
    <Sequence prev={i ? to(i-1) : {href: "/tips/harness/", title: "심화 목록"}}
      next={i+1 < advanced.length ? to(i+1) : {href: "/ax/projects/support/", title: "문의 분류 실험"}}/>
  </div>;
}
