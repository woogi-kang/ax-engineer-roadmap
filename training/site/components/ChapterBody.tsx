import Link from "next/link";
import { ArrowUpRight, ChevronRight, Download } from "lucide-react";
import { projects } from "@/lib/ax";
import { casesFor } from "@/lib/cases";
import { chapterInfo } from "@/lib/chapter";
import { plainInline } from "@/lib/inline";
import { deckUrl, pdfUrl, slidesOf, type ChapterRef } from "@/lib/content";
import { rehypeLesson } from "@/lib/lesson";
import { lessonFiles, rehypeSlideLinks, renderReadme, zipName } from "@/lib/markdown";
import { chapterTopics } from "@/lib/links";
import { topicBySlug } from "@/lib/roadmap";
import type { LogoKey } from "@/lib/logos";
import { STAGE_IC } from "@/lib/site";
import { Ic, Logo } from "./ui";
import ChapterExperiment, { hasExperiment } from "./ChapterExperiment";
import ChapterTabs, { type ChapterTab } from "./ChapterTabs";
import DeckLayout from "./DeckLayout";
import LessonTools from "./LessonTools";
import ChapterPractice, { hasPracticeScreen, practiceParts } from "./practice/ChapterPractice";
import PracticeOpen from "./practice/PracticeOpen";
import PracticeScreen from "./practice/PracticeScreen";
import ChapterQuiz, { firstQuestion } from "./quiz/ChapterQuiz";
import { Inline } from "./lesson/Inline";
import InlineQuiz from "./lesson/InlineQuiz";
import { SHOWS } from "./lesson/shows";
import "./lesson.css";
import "./chapter-reading.css";
import "./lesson/lesson-body.css";

/** 미리 볼 수 있는 HTML은 열고, 실습에 사용할 원본 파일은 내려받아요. */
function Materials({ dir, files }: { dir: string; files: string[] }) {
  const list = <ul>
    {files.map((file) => {
      const page = file.endsWith(".html");
      const name = file.replace(/^(examples?|datasets|tools)\//, "").replace(/^(samples|stages)\//, "");
      const loop = dir === "68-js-loops" && ["infinite.js", "e-wrong.js"].includes(name);
      return <li key={file}>
        <a href={`/decks/${dir}/${encodeURI(file)}`} {...(page ? { target: "_blank", rel: "noopener" } : { download: file.endsWith(".zip") ? zipName(`/decks/${dir}/${file}`) : true })}>
          {page ? <ArrowUpRight aria-hidden size={16} /> : <Download aria-hidden size={15} />}
          <span className="sr-only">{page ? "예제 열기 " : "파일 받기 "}</span>
          {name}{loop && " (무한 반복 예제)"}
        </a>
      </li>;
    })}
  </ul>;
  return (
    <section id="materials" aria-labelledby="materials-heading" className="lesson-files">
      <h3 id="materials-heading">실습 파일</h3>
      {files.length > 8 ? <details><summary>파일 {files.length}개 보기</summary>{list}</details> : list}
    </section>
  );
}

function Row({ href, kind, title, mark }: { href: string; kind: string; title: string; mark: React.ReactNode }) {
  return (
    <li>
      <Link className="row" href={href}>
        <span className="ib">{mark}</span>
        <span className="tx"><b>{title}</b><span>{kind}</span></span>
        <ChevronRight className="go" aria-hidden />
      </Link>
    </li>
  );
}

/** 교안 HTML을 h2 절로 나눠 배우는 순서대로 다시 묶어요.
 *  학습 목표와 준비 → 핵심 개념 → 실습(실습 절과 그 뒤 절) → 명령어 요약, 단축키 요약 → 문제 해결.
 *  구성 표는 슬라이드 목차와 겹쳐서 뺐어요. */
function splitLesson(html: string) {
  const concept: string[] = [];
  const steps: string[] = [];
  const cheat: string[] = [];
  let stuck = "";
  let seen = false;
  for (const part of html.split(/(?=<h2 id=")/)) {
    const id = /^<h2 id="([^"]+)"/.exec(part)?.[1];
    if (id === "구성") continue;
    if (id === "문제-해결") stuck = part;
    else if (id === "명령어-요약" || id === "단축키-요약") cheat.push(part);
    else if (id === "실습" || seen) {
      seen = true;
      steps.push(part);
    } else concept.push(part);
  }
  // "핵심 개념" 앞에 있는 학습 목표와 준비는 접어 두고, 개념부터 읽게 해요.
  const all = concept.join("");
  const start = all.indexOf('<h2 id="핵심-개념"');
  const intro = start > 0 ? all.slice(0, start) : "";
  const core = (start > 0 ? all.slice(start) : all).replace('<h2 id="핵심-개념"', '<h2 class="lesson-hide" id="핵심-개념"');
  return { intro, core, steps: steps.join(""), cheat, stuck: stuck.replace(/^(<h2 id="[^"]+">).*?<\/h2>/s, "$1막힐 때</h2>") };
}

const Prose = ({ html, id }: { html: string; id?: string }) => <div id={id} className="prose" dangerouslySetInnerHTML={{ __html: html }} />;

/** 접어 둔 읽을거리 하나 */
function Fold({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <details className="lesson-intro">
      <summary>{title}<ChevronRight aria-hidden /></summary>
      <div className="lesson-intro-b">{children}</div>
    </details>
  );
}

type Props = {
  chapter: { dir: string; title: string; slides: string; no?: string; level?: string; stageNo?: number };
  related?: ChapterRef[];
  /** 과목을 마치고 하는 미니 프로젝트 */
  project?: { dir: string; title: string; logo: LogoKey };
  /** 이 id의 제목 바로 뒤에 넣을 그림 */
  inset?: { after: string; node: React.ReactNode };
  /** 전체 화면 직접 해 보기 위에 놓을 강의 띠 */
  bar?: React.ReactNode;
  /** 글 끝의 이전 강의, 다음 강의 */
  pager?: React.ReactNode;
};

/** 과목 전체를 브라우저에서 바로 돌려 볼 수 있는 과목(파이썬). 실습 탭 대신 전체 화면 "직접 해 보기"를 열어요. */
const FULL_PRACTICE_STAGE = 2;

/** 탭은 네 개예요. 강의 → 슬라이드 → 직접 해 보기(파이썬) 또는 실습(파일, 따라 하기, 바로 쳐 보기) → 확인 문제.
 *  한 줄씩 해 보기, 막힐 때, 명령어 요약은 강의 글 안에 있어요. */
export default async function ChapterBody({ chapter, related, project, inset, bar, pager }: Props) {
  const { no, slides: file, title } = chapter;
  const extra = !no;
  const dir = extra ? "extras/" + chapter.dir : chapter.dir;
  const slides = slidesOf(dir + "/" + file);
  const { html } = await renderReadme(dir, { dropTitle: true, plugins: [rehypeSlideLinks, rehypeLesson] });
  const topics = no ? chapterTopics(no).map(topicBySlug) : [];
  const applied = projects.filter(project => project.basics.some(id => id === dir));
  const files = lessonFiles(dir);
  const practice = practiceParts(dir).length > 0;
  const screen = hasPracticeScreen(dir);
  const full = screen && chapter.stageNo === FULL_PRACTICE_STAGE;
  const show = SHOWS[dir];
  const question = await firstQuestion(dir, no, show?.quiz);
  const quiz = question !== null;
  const parts = chapterInfo(dir).parts;
  const { intro, core, steps, cheat, stuck } = splitLesson(html);
  const at = inset ? core.indexOf(`id="${inset.after}"`) : -1;
  const split = at < 0 ? 0 : core.indexOf("</h3>", at) + 5;
  const hands = !!steps || !!files.length || practice;
  const tabs: ChapterTab[] = [
    { id: "lesson", label: "강의", hash: "lesson", matchHashes: ["lesson", "overview"] },
    { id: "slides", label: "슬라이드", hash: "player", count: slides.length, unit: "쪽", matchHashes: ["player"] },
    ...(full ? [{ id: "practice", label: "직접 해 보기", hash: "practice", practice: true, matchHashes: [] }]
      : hands ? [{ id: "steps", label: "실습", hash: "실습", matchHashes: ["실습", "materials", ...(screen ? [] : ["practice"])] }] : []),
    ...(quiz ? [{ id: "quiz", label: "확인 문제", hash: "quiz", matchHashes: ["quiz"] }] : []),
  ];
  const stepsBody = (
    <>
      {steps ? <Prose html={steps.slice(0, steps.indexOf("</h2>") + 5)} /> : <div className="prose"><h2 id="실습">실습</h2></div>}
      {!!files.length && <Materials dir={dir} files={files} />}
      {steps && <Prose html={steps.slice(steps.indexOf("</h2>") + 5)} />}
    </>
  );
  const rows = [
    ...(related ?? []).map((r) => <Row key={r.dir} href={`/chapters/${r.dir}/`} kind={r.label} title={r.title} mark={<Ic n="book-open" />} />),
    ...(dir === "extras/agent-harness" ? [<Row key="harness" href="/tips/#harness" kind="실전 심화" title="네 편을 차례로 보기" mark={<Ic n="hand" />} />] : []),
    ...applied.map((p) => <Row key={p.slug} href={`/ax/projects/${p.slug}/`} kind="AX 실무 과제" title={p.title} mark={<Ic n="briefcase" />} />),
    ...(project ? [<Row key={project.dir} href={`/lectures/projects/${project.dir}/`} kind="미니 프로젝트" title={project.title} mark={<Logo k={project.logo} size={28} />} />] : []),
    ...casesFor(dir).map((c) => <Row key={c.dir} href={`/lectures/cases/${c.dir}/`} kind="문제 해결 사례" title={c.title} mark={<Ic n="search" />} />),
    ...topics.map((t) => <Row key={t.slug} href={`/roadmap/${t.slug}/`} kind={`로드맵 ${t.stage}단계`} title={t.t.replace(/^P\d · /, "")} mark={<Ic n={STAGE_IC[t.stage]} />} />),
  ];
  const next = rows.length > 0 && (
    <nav className={show?.relatedInMore ? "lesson-related in-more" : "sec lesson-related"} aria-labelledby="related-h">
      <h2 id="related-h" data-toc={show?.relatedInMore ? "off" : undefined}>이어서 볼 것</h2>
      <ul className="rows">{rows}</ul>
    </nav>
  );
  // 시안에 없는 것과 자주 안 보는 것은 접어 둬요. 그림으로 다시 그린 강의는 글 끝에, 나머지는 막힐 때 다음에 와요.
  const cheats = cheat.map((part) => {
    const [, id, name] = /^<h2 id="([^"]+)">(.*?)<\/h2>/s.exec(part) ?? [];
    return <Fold key={id} title={plainInline(name)}><Prose html={part.replace("<h2 ", '<h2 class="lesson-hide" ')} /></Fold>;
  });
  const follow = full && hands && <Fold title="내 컴퓨터에서 따라 하기"><div className="lesson-steps">{stepsBody}</div></Fold>;
  return (
    <DeckLayout key={dir} title={title} slides={slides.map(({ n, title, note }) => ({ n, title, note }))} parts={parts}
      src={deckUrl(chapter.dir, file, extra)} pdf={pdfUrl(chapter.dir, file, extra)}
      tabs={<ChapterTabs tabs={tabs} />}>
      <div id="panel-lesson" role="tabpanel" aria-labelledby="tab-lesson">
        <article id="lesson" aria-label="강의" className={show ? "lesson lesson-body lesson-show" : "lesson lesson-body"}>
          {show ? show.body : (
            <>
              {intro && <Fold title="학습 목표와 준비"><Prose html={intro} /></Fold>}
              {split > 0 ? (
                <>
                  <Prose id="overview" html={core.slice(0, split)} />
                  {inset!.node}
                  <Prose html={core.slice(split)} />
                </>
              ) : <Prose id="overview" html={core} />}
              {hasExperiment(dir) && <ChapterExperiment dir={dir} />}
            </>
          )}
          {question && (
            <section aria-labelledby="ask-h">
              <h2 id="ask-h">확인 문제</h2>
              <InlineQuiz q={question} />
            </section>
          )}
          {show?.stuck ? (
            <section className="lb-stuck" aria-labelledby="stuck-h">
              <h2 id="stuck-h">막힐 때</h2>
              <div className="folds">
                {show.stuck.map((f, i) => (
                  <details key={f.title} className="fold" open={i === 0}>
                    <summary><span><Inline>{f.title}</Inline></span><ChevronRight className="go" aria-hidden /></summary>
                    <div className="fold-b"><Inline>{f.text}</Inline></div>
                  </details>
                ))}
              </div>
            </section>
          ) : !show && stuck && <section className="lb-stuck" dangerouslySetInnerHTML={{ __html: stuck }} />}
          {!show && (cheats.length > 0 || follow) && <div className="lesson-folds">{follow}{cheats}</div>}
        </article>
        {!show?.relatedInMore && next}
        {pager}
        {show && (
          <section className="lesson lesson-more" aria-labelledby="more-h">
            <h2 id="more-h" data-toc="off">더 보기</h2>
            {intro && <Fold title="학습 목표와 준비"><Prose html={intro} /></Fold>}
            <Fold title="설명 전체 읽기"><Prose id="overview" html={core} /></Fold>
            {hasExperiment(dir) && <Fold title="한 줄씩 예상하며 실행해 보기"><ChapterExperiment dir={dir} /></Fold>}
            {follow}
            {cheats}
            {stuck && <Fold title="오류 메시지로 찾기"><Prose html={stuck.replace("<h2 ", '<h2 class="lesson-hide" ')} /></Fold>}
            {show.relatedInMore && next}
          </section>
        )}
      </div>
      {!full && hands && (
        <div id="panel-steps" role="tabpanel" aria-labelledby="tab-steps" hidden>
          <section aria-label="실습" className="lesson lesson-steps">{stepsBody}</section>
          {practice && (
            <>
              {screen && <PracticeOpen className="btn practice-full">전체 화면으로 풀기</PracticeOpen>}
              <ChapterPractice dir={dir} no={no} />
            </>
          )}
        </div>
      )}
      {screen && <PracticeScreen dir={dir} level={chapter.level} parts={practiceParts(dir)} bar={bar} />}
      {quiz && <div id="panel-quiz" role="tabpanel" aria-labelledby="tab-quiz" hidden><ChapterQuiz dir={dir} no={no} parts={parts} /></div>}
      <LessonTools />
    </DeckLayout>
  );
}
