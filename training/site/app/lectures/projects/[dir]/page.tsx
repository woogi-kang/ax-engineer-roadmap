import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight, Download, FilePen, Flag, Pencil } from "lucide-react";
import { getProject, load } from "@/lib/content";
import { plainInline } from "@/lib/inline";
import { projectDisplay, projectFiles, projectText, starterDownload, type ProjectFile, type ProjectRun } from "@/lib/project";
import { Crumb, Logo } from "@/components/ui";
import CopyText from "@/components/CopyText";
import ProjectClassPic from "@/components/ProjectClassPic";
import ProjectChecklist from "@/components/ProjectChecklist";
import { OpenStep, StepDone, StepNo } from "@/components/ProjectProgress";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";
import "./project.css";

type Params = { params: Promise<{ dir: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return load().projects.map((p) => ({ dir: p.dir }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const p = getProject((await params).dir);
  return pageMeta({
    path: `/lectures/projects/${p.dir}/`,
    title: `${p.title} · ${p.stageTitle} 미니 프로젝트`,
    description: `${p.stageTitle} 과목을 마친 뒤 혼자 해 보는 복습 프로젝트예요. ${plainInline(p.goal)}.`,
    type: "article",
    section: p.stageTitle,
    keywords: [p.title, `${p.stageTitle} 미니 프로젝트`, `${p.stageTitle} 복습`, "개발 기초 실습 과제", "무료 개발 강의"],
  });
}

function Files({ dir, kind }: { dir: string; kind: "starter" | "solution" }) {
  const files = projectFiles(dir, kind);
  if (!files.length) return null;
  const all = kind === "starter" ? starterDownload(dir) : null;
  return (
    <div className="proj-files">
      {all?.zip && <a className="btn" href={all.href} download={all.name}><Download aria-hidden />한 번에 받기 (zip)</a>}
      {files.map((f) => (
        <a className="btn" key={f} href={`/projects/${encodeURIComponent(dir)}/${kind}/${f}`} download={f.split("/").at(-1)}><Download aria-hidden />{f}</a>
      ))}
    </div>
  );
}

/** 단계 수를 우리말로 읽어요. */
const COUNT = ["", "한", "두", "세", "네", "다섯", "여섯", "일곱", "여덟", "아홉", "열"];
const ROLE_ICON: Record<ProjectFile["role"], typeof Download> = { 받아요: Download, 채워요: FilePen, "고쳐요": FilePen, "새로 써요": Pencil };
/** 화면에서 새로 그린 그림. 없으면 README의 첫 그림을 써요. */
const PICTURES: Record<string, (() => React.ReactNode) | undefined> = { "library-loans": ProjectClassPic };

const Html = ({ html, className = "prose" }: { html: string; className?: string }) => <div className={className} dangerouslySetInnerHTML={{ __html: html }} />;

/** 끝까지 만들면 칠 명령과 나오는 글 */
function Run({ run }: { run: ProjectRun }) {
  const shell = !run.label;
  // 칸을 띄어 맞춘 표는 좁은 화면에서 줄을 바꾸지 않고 옆으로 밀어 봐요
  const table = /\S {2,}\S/.test(run.out);
  return (
    <div className="proj-run">
      <div className="proj-run-h"><span>{run.label ?? "터미널"}</span><CopyText text={run.cmd} className="" /></div>
      <div className={shell ? "proj-run-c is-shell" : "proj-run-c"}>
        {run.cmd.split("\n").map((c) => <pre key={c}>{c}</pre>)}
      </div>
      <div className="proj-run-o">
        <span>{run.outLabel ?? "나오는 글"}</span>
        <pre className={table ? "is-table" : undefined} tabIndex={table ? 0 : undefined}>{run.out}</pre>
      </div>
    </div>
  );
}

export default async function ProjectPage({ params }: Params) {
  const p = getProject((await params).dir);
  const { stages, projects } = load();
  const stage = stages[p.stageNo - 1];
  const t = await projectText(p.dir);
  const total = t.steps.length;
  const show = projectDisplay(p.dir, total);
  const starter = starterDownload(p.dir);
  const Picture = PICTURES[p.dir];
  // 목록 화면과 같은 순서로 앞뒤 프로젝트를 이어요
  const list = [...projects].sort((a, b) => a.stageNo - b.stageNo);
  const at = list.findIndex((x) => x.dir === p.dir);
  const [prev, next] = [list[at - 1], list[at + 1]];
  return (
    <div className="proj">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["개발 기초", "/lectures/"],
            [p.stageTitle, `/lectures/#stage-${p.stageNo}`],
            [p.title, `/lectures/projects/${p.dir}/`],
          ]),
          learningResourceJsonLd({
            name: `${p.stageTitle} 미니 프로젝트 · ${p.title}`,
            description: plainInline(p.goal),
            path: `/lectures/projects/${p.dir}/`,
            educationalLevel: p.level,
            teaches: plainInline(p.goal),
            isPartOfName: `개발 기초 · ${p.stageTitle}`,
            isPartOfPath: "/lectures/",
            keywords: [p.stageTitle, "미니 프로젝트", p.title],
          }),
        ]}
      />
      <OpenStep />
      <Crumb items={[["개발 기초", "/lectures/"], ["미니 프로젝트", "/lectures/projects/"]]} />
      <div className="proj-grid">
        <header className="proj-head">
          <Logo k={p.dir === "offline-inbox" ? "ollama" : stage.logo} size={52} />
          <div>
            <h1>{p.title}</h1>
            <p className="lede">{show.lede}</p>
          </div>
        </header>

        <aside className="proj-card" aria-label="시작 파일과 정보">
          {starter && <a className="btn pri" href={starter.href} download={starter.name}>시작 파일 받기</a>}
          <dl>
            <div><dt>난이도</dt><dd className="lv" data-lv={p.level}>{p.level}</dd></div>
            <div><dt>예상 시간</dt><dd>{p.hours}시간</dd></div>
            <div><dt>복습</dt><dd><Link href={`/lectures/#stage-${p.stageNo}`}>{stage.short} {p.range}</Link></dd></div>
          </dl>
          <ul>
            {show.files.map((f) => {
              const Icon = ROLE_ICON[f.role];
              return <li key={f.name}><Icon aria-hidden="true" /><code>{f.name}</code><span>{f.role}</span></li>;
            })}
          </ul>
          {show.more && <a className="proj-all" href="#outputs">만드는 파일 모두 보기</a>}
        </aside>

        <div className="proj-main">
          {Picture ? <Picture /> : t.hero && <Html className="proj-pic" html={t.hero.html} />}
          {show.run && <Run run={show.run} />}

          <section id="steps">
            <h2>{COUNT[total]} 단계로 만들어요</h2>
            <p>회색 글처럼 나오면 그 단계는 끝났어요.</p>
            <ol className="proj-steps">
              {t.steps.map((s, i) => (
                <li key={i}>
                  <details id={`step-${i + 1}`}>
                    <summary>
                      <StepNo dir={p.dir} n={i + 1} total={total} />
                      <div>
                        <h3>{s.title}</h3>
                        <span className="out">{show.steps[i]}</span>
                      </div>
                      <ChevronRight aria-hidden="true" />
                    </summary>
                    <div className="proj-step-b">
                      {i === 0 && (
                        <section id="prep">
                          <Html html={t.lede} />
                          <h4>준비</h4>
                          <Html html={t.prep} />
                          <Files dir={p.dir} kind="starter" />
                        </section>
                      )}
                      {s.goal && <><h4>목표</h4><p className="prose" dangerouslySetInnerHTML={{ __html: s.goal }} /></>}
                      {s.intro && <Html html={s.intro} />}
                      {s.todo && <><h4>할 일</h4><Html html={s.todo} /></>}
                      {s.must && <><h4>꼭 지킬 것</h4><Html html={s.must} /></>}
                      {s.figs.map((f, j) => <Html key={j} className="proj-figs" html={f} />)}
                      {s.hint && <Html className="prose proj-hint" html={s.hint} />}
                      {s.done && <><h4>완료 기준</h4><Html html={s.done} /></>}
                      <StepDone dir={p.dir} n={i + 1} total={total} />
                      {s.review && <div className="proj-again"><span>다시 볼 강의</span><Html html={s.review} /></div>}
                    </div>
                  </details>
                </li>
              ))}
              <li>
                <details id="finish">
                  <summary>
                    <span className="proj-n"><Flag aria-hidden="true" /></span>
                    <div>
                      <h3>마무리</h3>
                      <span>완성 모습, 체크리스트, 예시 답안</span>
                    </div>
                    <ChevronRight aria-hidden="true" />
                  </summary>
                  <div className="proj-step-b">
                    <section id="done">
                      <h4>완성하면</h4>
                      {t.doneIntro && <Html html={t.doneIntro} />}
                      {Picture && t.hero && <Html className="proj-figs" html={t.hero.html} />}
                      {t.expect && <><h5>기대 결과</h5><Html html={t.expect} /></>}
                      {t.outputs && <div id="outputs"><h5>결과물</h5><Html html={t.outputs} /></div>}
                    </section>
                    <section id="check">
                      <h4>마무리 체크리스트</h4>
                      <ProjectChecklist dir={p.dir} items={t.checklist} />
                    </section>
                    <section id="more">
                      <h4>더 해 보기</h4>
                      <Html html={t.more} />
                    </section>
                    <section id="answer">
                      <h4>예시 답안</h4>
                      <details className="proj-answer">
                        <summary>예시 답안 열기<span>다 해 본 뒤에 열어 보세요</span></summary>
                        <Html html={t.answer} />
                        <Files dir={p.dir} kind="solution" />
                      </details>
                    </section>
                    <section id="review">
                      <h4>복습하는 강의</h4>
                      <ul className="proj-review">
                        {p.reviewed.map((c) => (
                          <li key={c.dir}><Link href={`/chapters/${c.dir}/`}><span className="n">{c.seq}</span>{c.title}</Link></li>
                        ))}
                      </ul>
                      {p.next && <p className="proj-again"><span>다음 과목</span><Link href={`/chapters/${p.next.dir}/`}>{p.next.label} · {p.next.title}</Link></p>}
                    </section>
                  </div>
                </details>
              </li>
            </ol>
          </section>

          <nav className="pn" aria-label="이전, 다음 미니 프로젝트">
            {prev ? <Link href={`/lectures/projects/${prev.dir}/`}><span><small>이전</small><b>{prev.title}</b></span></Link> : <span />}
            {next && <Link className="r" href={`/lectures/projects/${next.dir}/`}><span><small>다음</small><b>{next.title}</b></span></Link>}
          </nav>
        </div>
      </div>
    </div>
  );
}
