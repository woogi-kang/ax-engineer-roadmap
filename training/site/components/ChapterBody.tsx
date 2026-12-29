import Link from "next/link";
import { ArrowUpRight, ChevronRight, Download } from "lucide-react";
import { projects } from "@/lib/ax";
import { chapterInfo } from "@/lib/chapter";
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
import ChapterPractice, { hasPracticeScreen, practiceOf, practiceParts } from "./practice/ChapterPractice";
import PracticeOpen from "./practice/PracticeOpen";
import PracticeScreen from "./practice/PracticeScreen";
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
 *  개념(학습 목표, 시작하기 전에, 핵심 개념 등) → 실습(실습 절과 그 뒤 절) → 찾아보기(명령어 요약, 단축키 요약, 문제 해결).
 *  구성 표는 슬라이드 목차와 겹쳐서 뺐어요. */
const REF = ["명령어-요약", "단축키-요약", "문제-해결"];
function splitLesson(html: string) {
  const parts = html.split(/(?=<h2 id=")/);
  const concept: string[] = [];
  const steps: string[] = [];
  const ref: string[] = [];
  let seen = false;
  for (const part of parts) {
    const id = /^<h2 id="([^"]+)"/.exec(part)?.[1];
    if (id === "구성") continue;
    if (id && REF.includes(id)) ref.push(part);
    else if (id === "실습" || seen) {
      seen = true;
      steps.push(part);
    } else concept.push(part);
  }
  const s = steps.join("");
  const cut = s.indexOf("</h2>");
  // "핵심 개념" 앞에 있는 학습 목표와 준비는 접어 두고, 개념부터 읽게 해요.
  const all = concept.join("");
  const start = all.indexOf('<h2 id="핵심-개념"');
  const intro = start > 0 ? all.slice(0, start) : "";
  const core = (start > 0 ? all.slice(start) : all).replace('<h2 id="핵심-개념"', '<h2 class="lesson-hide" id="핵심-개념"');
  return { intro, core, stepsHead: cut === -1 ? "" : s.slice(0, cut + 5), steps: cut === -1 ? s : s.slice(cut + 5), ref: ref.join("") };
}

/** 탭은 배우는 순서예요. 강의 → 슬라이드 → 직접 해 보기 → 실습(파일, 따라 하기, 바로 쳐 보기) → 확인 문제 → 찾아보기. */
export default async function ChapterBody({
  chapter,
  related,
  project,
  inset,
  bar,
}: {
  chapter: { dir: string; title: string; slides: string; no?: string; level?: string };
  related?: ChapterRef[];
  /** 과목을 마치고 하는 미니 프로젝트 */
  project?: { dir: string; title: string; logo: LogoKey };
  /** 이 id의 제목 바로 뒤에 넣을 그림 */
  inset?: { after: string; node: React.ReactNode };
  /** 전체 화면 직접 해 보기 위에 놓을 강의 띠 */
  bar?: React.ReactNode;
}) {
  const { no, slides: file, title } = chapter;
  const extra = !no;
  const dir = extra ? "extras/" + chapter.dir : chapter.dir;
  const slides = slidesOf(dir + "/" + file);
  const { html } = await renderReadme(dir, { dropTitle: true, plugins: [rehypeSlideLinks, rehypeLesson] });
  const topics = no ? chapterTopics(no).map(topicBySlug) : [];
  const applied = projects.filter(project => project.basics.some(id => id === dir));
  const files = lessonFiles(dir);
  const practiceData = practiceOf(dir);
  const practiceCount = practiceData?.cells.filter((cell) => !cell.hidden).length ?? 0;
  const practice = practiceCount > 0;
  const quizData = loadQuiz(dir);
  const quizCount = quizData?.parts.reduce((sum, part) => sum + part.questions.length, 0) ?? 0;
  const quiz = quizCount > 0;
  const parts = chapterInfo(dir).parts;
  const interactive = hasExperiment(dir);
  const { intro, core, stepsHead, steps, ref } = splitLesson(html);
  const at = inset ? core.indexOf(`id="${inset.after}"`) : -1;
  const split = at < 0 ? 0 : core.indexOf("</h3>", at) + 5;
  const hasSteps = !!(stepsHead || steps);
  const refFirst = /^<h2 id="([^"]+)"/.exec(ref)?.[1];
  const tabs: ChapterTab[] = [
    { id: "lesson", label: "강의", hash: "lesson", matchHashes: ["lesson", "overview"] },
    { id: "slides", label: "슬라이드", hash: "player", count: slides.length, unit: "쪽", matchHashes: ["player"] },
    ...(interactive ? [{ id: "interactive", label: "직접 해 보기", hash: "interactive", matchHashes: ["interactive"] }] : []),
    ...(hasSteps || !!files.length ? [{ id: "steps", label: "실습", hash: hasSteps ? "실습" : "materials", matchHashes: ["실습", "materials"] }] : []),
    ...(practice ? [{ id: "practice", label: "바로 쳐 보기", hash: "practice", matchHashes: ["practice"] }] : []),
    ...(quiz ? [{ id: "quiz", label: "확인 문제", hash: "quiz", count: quizCount, matchHashes: ["quiz"] }] : []),
    ...(refFirst ? [{ id: "ref", label: "찾아보기", hash: refFirst, matchHashes: [refFirst, "명령어-요약", "단축키-요약", "문제-해결"] }] : []),
  ];
  return (
    <DeckLayout key={dir} title={title} slides={slides.map(({ n, title, note }) => ({ n, title, note }))} parts={parts}
      src={deckUrl(chapter.dir, file, extra)} pdf={pdfUrl(chapter.dir, file, extra)}
      tabs={<ChapterTabs tabs={tabs} />}>
      <div id="panel-lesson" role="tabpanel" aria-labelledby="tab-lesson">
        <article id="lesson" aria-label="강의" className="lesson">
          {intro && (
            <details className="lesson-intro">
              <summary>학습 목표와 준비<ChevronRight aria-hidden /></summary>
              <div className="prose" dangerouslySetInnerHTML={{ __html: intro }} />
            </details>
          )}
          {split > 0 ? (
            <>
              <div id="overview" className="prose" dangerouslySetInnerHTML={{ __html: core.slice(0, split) }} />
              {inset!.node}
              <div className="prose" dangerouslySetInnerHTML={{ __html: core.slice(split) }} />
            </>
          ) : (
            <div id="overview" className="prose" dangerouslySetInnerHTML={{ __html: core }} />
          )}
        </article>
        {(!!related?.length || topics.length > 0 || applied.length > 0 || project) && (
          <nav className="sec lesson-related" aria-labelledby="related-h">
            <h2 id="related-h">이어서 볼 것</h2>
            <ul className="rows">
              {related?.map((r) => <Row key={r.dir} href={`/chapters/${r.dir}/`} kind={r.label} title={r.title} mark={<Ic n="book-open" />} />)}
              {dir === "extras/agent-harness" && <Row href="/tips/#harness" kind="실전 심화" title="네 편을 차례로 보기" mark={<Ic n="hand" />} />}
              {applied.map((p) => <Row key={p.slug} href={`/ax/projects/${p.slug}/`} kind="AX 실무 과제" title={p.title} mark={<Ic n="briefcase" />} />)}
              {project && <Row href={`/lectures/projects/${project.dir}/`} kind="미니 프로젝트" title={project.title} mark={<Logo k={project.logo} size={28} />} />}
              {topics.map((t) => <Row key={t.slug} href={`/roadmap/${t.slug}/`} kind={`로드맵 ${t.stage}단계`} title={t.t.replace(/^P\d · /, "")} mark={<Ic n={STAGE_IC[t.stage]} />} />)}
            </ul>
          </nav>
        )}
      </div>
      {interactive && <div id="panel-interactive" role="tabpanel" aria-labelledby="tab-interactive" hidden><ChapterExperiment dir={dir} /></div>}
      {(hasSteps || !!files.length) && (
        <div id="panel-steps" role="tabpanel" aria-labelledby="tab-steps" hidden>
          <section aria-label="실습" className="lesson lesson-steps">
            {stepsHead ? <div className="prose" dangerouslySetInnerHTML={{ __html: stepsHead }} /> : <div className="prose"><h2 id="실습">실습</h2></div>}
            {!!files.length && <Materials dir={dir} files={files} />}
            {steps && <div className="prose" dangerouslySetInnerHTML={{ __html: steps }} />}
          </section>
        </div>
      )}
      {practice && <div id="panel-practice" role="tabpanel" aria-labelledby="tab-practice" hidden>
        {hasPracticeScreen(dir) && <PracticeOpen className="btn practice-full">전체 화면으로 풀기</PracticeOpen>}
        <ChapterPractice dir={dir} no={no} />
      </div>}
      {hasPracticeScreen(dir) && <PracticeScreen dir={dir} level={chapter.level} parts={practiceParts(dir)} bar={bar} />}
      {quiz && <div id="panel-quiz" role="tabpanel" aria-labelledby="tab-quiz" hidden><ChapterQuiz dir={dir} no={no} parts={parts} /></div>}
      {ref && (
        <div id="panel-ref" role="tabpanel" aria-labelledby="tab-ref" hidden>
          <section aria-label="찾아보기" className="lesson lesson-ref">
            <div className="prose" dangerouslySetInnerHTML={{ __html: ref }} />
          </section>
        </div>
      )}
      <LessonTools />
    </DeckLayout>
  );
}
