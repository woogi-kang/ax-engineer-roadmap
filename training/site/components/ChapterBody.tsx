import Link from "next/link";
import { ArrowUpRight, ChevronRight, Download } from "lucide-react";
import { projects } from "@/lib/ax";
import { chapterInfo } from "@/lib/chapter";
import { deckUrl, pdfUrl, slidesOf, type ChapterRef } from "@/lib/content";
import { rehypeLesson } from "@/lib/lesson";
import { lessonFiles, rehypeSlideLinks, renderReadme } from "@/lib/markdown";
import { chapterTopics } from "@/lib/links";
import { topicBySlug } from "@/lib/roadmap";
import ChapterExperiment, { hasExperiment } from "./ChapterExperiment";
import DeckLayout from "./DeckLayout";
import LessonTools from "./LessonTools";
import ChapterPractice, { practiceOf } from "./practice/ChapterPractice";
import ChapterQuiz from "./quiz/ChapterQuiz";
import { loadQuiz } from "./quiz/data";
import "./lesson.css";
import "./chapter-reading.css";

/** 미리 볼 수 있는 HTML은 열고, 실습에 사용할 원본 파일은 내려받아요. */
function Materials({ dir, files }: { dir: string; files: string[] }) {
  const list = <ul>
    {files.map((file) => {
      const page = file.endsWith(".html");
      const name = file.replace(/^(examples?|datasets|tools)\//, "").replace(/^(samples|stages)\//, "");
      const loop = dir === "68-js-loops" && ["infinite.js", "e-wrong.js"].includes(name);
      return <li key={file}>
        <a href={`/decks/${dir}/${encodeURI(file)}`} {...(page ? { target: "_blank", rel: "noopener" } : { download: true })}>
          {page ? <ArrowUpRight aria-hidden size={16} /> : <Download aria-hidden size={15} />}
          <span className="sr-only">{page ? "예제 열기 " : "파일 받기 "}</span>
          {name}{loop && " (무한 반복 예제)"}
        </a>
      </li>;
    })}
  </ul>;
  return (
    <section id="materials" aria-labelledby="materials-heading" className="lesson-files">
      <h2 id="materials-heading">실습 파일</h2>
      {files.length > 8 ? <details><summary>파일 {files.length}개 보기</summary>{list}</details> : list}
    </section>
  );
}

function Row({ href, kind, title }: { href: string; kind: string; title: string }) {
  return (
    <li>
      <Link className="row" href={href}>
        <span className="tx"><b>{title}</b><span>{kind}</span></span>
        <ChevronRight className="go" aria-hidden />
      </Link>
    </li>
  );
}

/** 슬라이드 아래에서 교안과 실습을 끊김 없이 읽고, 필요한 곳으로 바로 갈 수도 있어요. */
export default async function ChapterBody({
  chapter,
  related,
}: {
  chapter: { dir: string; title: string; slides: string; no?: string };
  related?: ChapterRef[];
}) {
  const { no, slides: file, title } = chapter;
  const extra = !no;
  const dir = extra ? "extras/" + chapter.dir : chapter.dir;
  const slides = slidesOf(dir + "/" + file);
  const { html } = await renderReadme(dir, { dropTitle: true, plugins: [rehypeSlideLinks, rehypeLesson] });
  const topics = no ? chapterTopics(no).map(topicBySlug) : [];
  const applied = projects.filter(project => project.basics.some(id => id === dir));
  const withNotes = slides.filter((s) => s.note);
  const files = lessonFiles(dir);
  const practice = no && practiceOf(dir)?.cells.some(cell => !cell.hidden);
  const quiz = no && loadQuiz(dir)?.parts.some(part => part.questions.length);
  const interactive = hasExperiment(dir);
  // 단계별 예측을 개념 설명 다음, 따라 하는 실습 바로 앞에 둬요.
  const at = html.indexOf('<h2 id="실습">');
  const before = at === -1 ? html : html.slice(0, at);
  const after = at === -1 ? "" : html.slice(at);
  return (
    <DeckLayout key={dir} title={title} slides={slides.map(({n, title}) => ({n, title}))}
      src={deckUrl(chapter.dir, file, extra)} pdf={pdfUrl(chapter.dir, file, extra)}>
      <nav id="study" className="tabs lesson-links" aria-label="수업 바로가기">
        <a href="#lesson">교안</a>
        {interactive && <a href="#interactive">직접 해 보기</a>}
        {!!files.length && <a href="#materials">실습 파일</a>}
        {practice && <a href="#practice">코드 실습</a>}
        {quiz && <a href="#quiz">확인 문제</a>}
        {html.includes('id="명령어-요약"') && <a href="#명령어-요약">명령어 요약</a>}
        {html.includes('id="문제-해결"') && <a href="#문제-해결">문제 해결</a>}
      </nav>
      <div id="panel-lesson">
        <article id="lesson" aria-label="교안" className="lesson">
          <div id="panel-overview">
            <div id="overview" className="prose" dangerouslySetInnerHTML={{ __html: before }} />
          </div>
          {interactive && <ChapterExperiment dir={dir} />}
          {!!files.length && <Materials dir={dir} files={files} />}
          {after && <div className="prose" dangerouslySetInnerHTML={{ __html: after }} />}
          <LessonTools />
        </article>
      </div>
      {no && practice && <div id="panel-practice"><ChapterPractice dir={dir} no={no} /></div>}
      {no && quiz && <div id="panel-quiz"><ChapterQuiz dir={dir} no={no} parts={chapterInfo(dir).parts} /></div>}
      {withNotes.length > 0 && (
        <details className="sec notes">
          <summary>
            발표자 노트<small>{withNotes.length}장</small>
          </summary>
          <ol>
            {withNotes.map((s) => (
              <li key={s.n}>
                <a className="s" aria-label={`슬라이드 ${s.n}쪽 보기`} href={`#slide-${s.n}`}>{s.n}</a>
                <div>
                  <b>{s.title}</b>
                  <p>{s.note}</p>
                </div>
              </li>
            ))}
          </ol>
        </details>
      )}
      {(!!related?.length || topics.length > 0 || applied.length > 0) && (
        <nav className="sec lesson-related" aria-labelledby="related-h">
          <h2 id="related-h">이어서 볼 것</h2>
          <ul className="rows">
            {related?.map(r => <Row key={r.dir} href={`/chapters/${r.dir}/`} kind="관련 강의" title={`${r.no} · ${r.title}`} />)}
            {dir === "extras/agent-harness" && <Row href="/tips/#harness" kind="실전 심화" title="에이전트 심화" />}
            {topics.map(t => <Row key={t.slug} href={`/roadmap/${t.slug}/`} kind={`로드맵 ${t.stage}단계`} title={t.t} />)}
            {applied.map(p => <Row key={p.slug} href={`/ax/projects/${p.slug}/`} kind="AX 실습" title={p.title} />)}
          </ul>
        </nav>
      )}
    </DeckLayout>
  );
}
