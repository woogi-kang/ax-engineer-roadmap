import type { Metadata } from "next";
import Link from "next/link";
import { Download } from "lucide-react";
import { getProject, load } from "@/lib/content";
import { plainInline, renderInline } from "@/lib/inline";
import { projectFiles, projectText, starterDownload } from "@/lib/project";
import { More, PageHead, SecHead } from "@/components/ui";
import TechnologyMark from "@/components/TechnologyMark";
import ProjectChecklist from "@/components/ProjectChecklist";
import ProjectProgress, { StepDone } from "@/components/ProjectProgress";
import JsonLd from "@/components/JsonLd";
import { breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";
import "../projects.css";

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

export default async function ProjectPage({ params }: Params) {
  const p = getProject((await params).dir);
  const { stages } = load();
  const stage = stages[p.stageNo - 1];
  const t = await projectText(p.dir);
  const starter = starterDownload(p.dir);
  const total = t.steps.length;
  const railItems = [
    { id: "done", label: "완성하면" },
    { id: "prep", label: "준비" },
    ...t.steps.map((s, i) => ({ id: `step-${i + 1}`, label: `${i + 1}. ${s.title}`, step: i + 1 })),
    { id: "check", label: "마무리 체크리스트" },
    { id: "answer", label: "예시 답안" },
  ];
  return (
    <div className="proj proj-page">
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
      <div className={t.hero ? "proj-hero has-fig" : "proj-hero"}>
        <PageHead
          crumb={[["개발 기초", "/lectures/"], [p.stageTitle, `/lectures/#stage-${p.stageNo}`], ["미니 프로젝트", "/lectures/projects/"]]}
          icon={<TechnologyMark tools={[stage.logo]} />}
          title={p.title}
          lede={<span dangerouslySetInnerHTML={{ __html: t.lede.replace(/^<p>|<\/p>\s*$/g, "") }} />}
          acts={
            <>
              {starter && <a className="btn pri" href={starter.href} download={starter.name}><Download aria-hidden />시작 파일 받기</a>}
              <a className="btn" href="#step-1">1단계부터 하기</a>
            </>
          }
        />
        <p className="proj-meta">{p.level} · {p.stageTitle} {p.range} 복습 · {total}단계 · 약 {p.hours}시간</p>
        {t.hero && <div className="proj-hero-fig" dangerouslySetInnerHTML={{ __html: t.hero.html }} />}
      </div>

      <div className="proj-body">
        <div className="proj-main">
          <section className="sec" id="done">
            <SecHead title="완성하면" />
            {t.doneIntro && <div className="prose proj-intro" dangerouslySetInnerHTML={{ __html: t.doneIntro }} />}
            {t.expect && (
              <More label="기대 결과 숫자 미리 보기">
                <div className="prose" dangerouslySetInnerHTML={{ __html: t.expect }} />
              </More>
            )}
            {t.outputs && (
              <More label="만들 파일 목록">
                <div className="prose" dangerouslySetInnerHTML={{ __html: t.outputs }} />
              </More>
            )}
            {!t.doneIntro && !t.expect && !t.outputs && <div className="prose" dangerouslySetInnerHTML={{ __html: t.done }} />}
          </section>

          <section className="sec" id="prep">
            <SecHead title="준비" />
            <div className="prose" dangerouslySetInnerHTML={{ __html: t.prep }} />
            <Files dir={p.dir} kind="starter" />
          </section>

          <section className="sec" id="steps">
            <SecHead title="단계" />
            <ol className="proj-steps">
              {t.steps.map((s, i) => (
                <li key={i} id={`step-${i + 1}`} className={s.figs.length ? "has-fig" : undefined}>
                  <div className="step-h">
                    <span className="n">{i + 1}</span>
                    <div>
                      <h3>{s.title}</h3>
                      {s.goal && <p dangerouslySetInnerHTML={{ __html: s.goal }} />}
                    </div>
                  </div>
                  <div className="step-b">
                    <div className="step-l">
                      {s.intro && <div className="prose" dangerouslySetInnerHTML={{ __html: s.intro }} />}
                      {s.todo && <div className="step-blk"><span className="lab">할 일</span><div className="prose" dangerouslySetInnerHTML={{ __html: s.todo }} /></div>}
                      {s.must && <div className="step-blk must"><span className="lab">꼭 지킬 것</span><div className="prose" dangerouslySetInnerHTML={{ __html: s.must }} /></div>}
                      {s.hint && <div className="prose step-hint" dangerouslySetInnerHTML={{ __html: s.hint }} />}
                    </div>
                    <div className="step-r">
                      {s.figs.map((f, j) => <div key={j} dangerouslySetInnerHTML={{ __html: f }} />)}
                      {s.done && (
                        <div className="step-blk ok">
                          <span className="lab">완료 기준</span>
                          <div className="prose" dangerouslySetInnerHTML={{ __html: s.done }} />
                          <StepDone dir={p.dir} n={i + 1} total={total} />
                        </div>
                      )}
                    </div>
                  </div>
                  {s.review && <div className="step-f"><span>다시 볼 강의</span><div className="prose" dangerouslySetInnerHTML={{ __html: s.review }} /></div>}
                </li>
              ))}
            </ol>
          </section>

          <section className="sec" id="check">
            <SecHead title="마무리 체크리스트" />
            <ProjectChecklist dir={p.dir} items={t.checklist} />
          </section>

          <section className="sec" id="more">
            <SecHead title="더 해 보기" />
            <div className="prose" dangerouslySetInnerHTML={{ __html: t.more }} />
          </section>

          <section className="sec" id="answer">
            <SecHead title="예시 답안" />
            <details className="proj-answer">
              <summary>예시 답안 열기<span>다 해 본 뒤에 열어 보세요</span></summary>
              <div className="prose" dangerouslySetInnerHTML={{ __html: t.answer }} />
              <Files dir={p.dir} kind="solution" />
            </details>
          </section>

          <section className="sec" id="review">
            <SecHead title="복습하는 강의" />
            <ul className="proj-review">
              {p.reviewed.map((c) => (
                <li key={c.dir}><Link href={`/chapters/${c.dir}/`}><span className="n">{c.seq}</span>{c.title}</Link></li>
              ))}
            </ul>
          </section>
        </div>
        <ProjectProgress dir={p.dir} items={railItems} total={total} />
      </div>

      <nav className="pn chapter-pager" aria-label="이전, 다음">
        <Link href={`/chapters/${p.prev.dir}/`}>
          <span><small>이전 강의</small><b>{p.prev.label} · {p.prev.title}</b></span>
        </Link>
        {p.next ? (
          <Link className="r" href={`/chapters/${p.next.dir}/`}>
            <span><small>다음 과목</small><b>{p.next.label} · {p.next.title}</b></span>
          </Link>
        ) : (
          <Link className="r" href="/lectures/projects/">
            <span><small>다음</small><b>미니 프로젝트 목록</b></span>
          </Link>
        )}
      </nav>
    </div>
  );
}
