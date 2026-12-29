import type { Metadata } from "next";
import Link from "next/link";
import { ChevronDown, ChevronLeft, ChevronRight } from "lucide-react";
import { roadmap, ghBlob, readRmJson, ROADMAP_URL } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { autonomyLevels, autonomyRange, caseDetail, library, projectStages } from "@/lib/library";
import { Diff, More, PageHead, SecHead } from "@/components/ui";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "../../library.css";

import plain from "@/content/case-plain.json";

type Params = { params: Promise<{ id: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return roadmap().cases.map((c) => ({ id: c.id }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { id } = await params;
  const c = roadmap().cases.find((x) => x.id === id);
  const meta = c ? readRmJson<{ verified_at?: string; systems?: string[] }>(`case-studies/${c.id}/case.json`) : null;
  const desc = c
    ? `${c.area}(${c.industry}) 분야의 '${c.t}' AX 업무 설계 사례예요. 난이도 ${c.diff}/5, 위험 ${c.risk} 기준으로 자율성 범위, 시스템 구성, 점검 항목을 정리했어요.`
    : undefined;
  return pageMeta({
    path: `/library/cases/${id}/`,
    title: `${c?.t ?? ""} · AX 업무 설계 사례`,
    description: desc,
    type: "article",
    modifiedTime: meta?.verified_at,
    section: "AX 업무 사례",
    keywords: c ? [c.t, c.area, c.industry, "AX 업무 사례", ...(meta?.systems?.slice(0, 4) ?? [])] : undefined,
  });
}

function Cmd({ code }: { code: string }) {
  return (
    <div className="lb-cmd">
      <pre>
        <code>{code}</code>
      </pre>
      <CopyText text={code} className="lb-cp" label="복사" done="복사했어요" />
    </div>
  );
}

/** 사례 문서의 목표 흐름 코드 칸에서 단계를 뽑아요. 현재와 목표가 같이 있으면 목표만 써요. */
function flowOf(rest: { title: string; body: string }[]) {
  const body = rest.find((s) => /목표 흐름|설계한 전체 흐름/.test(s.title))?.body ?? "";
  const last = [...body.matchAll(/```text\n([\s\S]*?)```/g)].map((m) => m[1]).filter((t) => t.includes("→")).at(-1) ?? "";
  return (last.split(/^목표\s*$/m).at(-1) ?? "").split(/\n\s*→|\n/).map((x) => x.replace(/^→\s*/, "").trim()).filter(Boolean);
}

const STATUS: Record<string, string> = { ready: "바로 처리", review_required: "사람 확인 필요", invalid: "입력 오류", duplicate: "중복", spam: "스팸" };
const riskTone = (r: string) => (r === "높음" ? "err" : r === "보통" ? "warn" : "ok");

/** workflow-proposals.json의 주제 이름 */
const TOPIC: Record<string, string> = { irritation: "피부 자극", packaging: "포장", scent: "향", delivery: "배송" };

export default async function CasePage({ params }: Params) {
  const c = caseDetail((await params).id);
  const r = roadmap();
  const lib = library();
  const md = (s: string) => renderRoadmapMd(c.path, s);
  const A = autonomyLevels();
  const P = projectStages();
  const cur = c.boundary[0];
  const goal = c.boundary[1];
  const aNow = autonomyRange(c.json.current_autonomy);
  const aGoal = autonomyRange(c.json.designed_autonomy);
  // 추천 학습 순서(case.json learning_order)로 이전, 다음
  const ordered = r.cases.map((x) => ({ x, n: readRmJson<{ learning_order: number }>(`case-studies/${x.id}/case.json`).learning_order })).sort((a, b) => a.n - b.n);
  const k = ordered.findIndex((o) => o.x.id === c.id);
  const prev = ordered[k - 1]?.x;
  const next = ordered[k + 1]?.x;
  const before = c.json.recommended_after.map((id) => r.cases.find((x) => x.id === id)).filter((x) => !!x);
  const pubs = c.publicIds.map((id) => lib.pub.find((p) => p.id === id)!);
  const fails = c.failureIds.map((id) => lib.fails.find((f) => f.id === id)!);
  const [introHtml, failHtml, limitsHtml] = await Promise.all([md(c.intro), md(c.failureNote.replace(/^> ?/gm, "")), c.limits ? md(c.limits.body) : ""]);
  // 대시보드 캡처는 지금 실행 결과와 숫자가 달라서 빼고, 위에서 원본 데이터로 만든 표를 보여 줘요.
  const restHtml = (await Promise.all(c.rest.map((s) => md(s.body)))).map((h) => h.replace(/<p><img[^>]*-dashboard\.png[^>]*><\/p>/g, ""));
  const rbHtml = c.runbook ? await Promise.all(c.runbook.rest.map((s) => renderRoadmapMd(c.runbook!.path, s.body))) : [];

  const flow = flowOf(c.rest);

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["업무 사례", "/library/"],
            [c.t, `/library/cases/${c.id}/`],
          ]),
          articleJsonLd({
            type: "TechArticle",
            headline: c.t,
            description: `${c.area}(${c.industry}) 분야의 '${c.t}' AX 업무 설계 사례예요. 난이도 ${c.diff}/5, 위험 ${c.risk} 기준으로 자율성 범위와 점검 항목을 정리했어요.`,
            path: `/library/cases/${c.id}/`,
            dateModified: c.json.verified_at,
            section: `업무 사례 · ${c.area}`,
            keywords: [c.t, c.area, c.industry, ...c.json.systems],
          }),
        ]}
      />
      <PageHead
        crumb={[["사례·자료", "/cases/"], ["업무 사례", "/library/"], [c.t]]}
        title={c.t}
        lede={`${plain[c.id as keyof typeof plain]}. ${c.runnable ? "내 컴퓨터에서 그대로 돌려 볼 수 있어요." : "가상의 자료로 연습하는 설계 사례예요."}`}
      />

      <dl className="lb-sum">
        <div>
          <dt>분야</dt>
          <dd>
            {c.area} · {c.industry} · 추천 학습 순서 {c.json.learning_order}
          </dd>
        </div>
        <div>
          <dt>난이도와 위험</dt>
          <dd>
            <Diff v={c.diff} /> {c.diff} / 5 <span className={`badge ${riskTone(c.risk)}`}>위험 {c.risk}</span>
          </dd>
        </div>
        <div>
          <dt>공개한 근거</dt>
          <dd>
            {c.runnable && <span className="badge ok">실행 예제</span>} {c.ev} <span className="muted lb-num">· 확인 {c.json.verified_at}</span>
          </dd>
        </div>
      </dl>

      {flow.length > 1 && (
        <section className="sec">
          <SecHead title="업무 흐름" />
          <ol className="line lb-steps-line">
            {flow.map((x) => (
              <li key={x} className={/사람|담당자|승인|책임자|전문가|검토자|정비자|심사자|매니저/.test(x) ? "is-human" : undefined}>{x}</li>
            ))}
          </ol>
          <p className="lb-note">마름모는 사람이 확인하거나 승인하는 단계예요. 설계 목표라서 아직 만들지 않은 단계도 있어요.</p>
        </section>
      )}

      {c.runbook && (
        <section className="sec">
          <SecHead title="따라 해 보기" right={<a href={ghBlob(c.runbook.path)}>실행 안내 원문</a>} />
          <p className="lb-note lb-lead">외부 API나 계정 없이 파이썬만으로 돌아가요. 명령은 레포 맨 위 폴더에서 쳐요.</p>
          <ol className="lb-steps">
            <li>
              <b>로드맵 레포 받기</b>
              <Cmd code={`git clone ${ROADMAP_URL}.git\ncd ax-engineer-roadmap`} />
            </li>
            {c.runbook.run[0] && (
              <li>
                <b>실행하기</b>
                <small>성공하면 artifacts/ 폴더에 분류 결과, 검토 큐, 업무 제안, 평가 결과, 대시보드가 생겨요. 기대 결과와 하나라도 다르면 종료 코드 1로 끝나요.</small>
                <Cmd code={c.runbook.run[0]} />
              </li>
            )}
            {c.runbook.run[1] && (
              <li>
                <b>올라간 결과와 같은지 확인하기</b>
                <small>깨끗한 임시 폴더에서 다시 만든 결과가 레포에 올라간 결과와 같은지 봐요.</small>
                <Cmd code={c.runbook.run[1]} />
              </li>
            )}
            {c.runbook.test[0] && (
              <li>
                <b>테스트하기</b>
                <Cmd code={c.runbook.test[0]} />
              </li>
            )}
          </ol>
          {c.summary && (
            <div className="lb-res">
              <SecHead title="레포에 올라간 실행 결과" as="h3" right={<span className="cnt lb-num">{c.summary.asOf}</span>} />
              <p className="lb-p">
                합성 입력 {c.summary.input}건을 넣어 업무 제안 {c.summary.proposals}건을 만들었고,{" "}
                {c.summary.passed ? <b className="lb-ok">평가를 통과했어요.</b> : <b className="lb-err">평가를 통과하지 못했어요.</b>}
              </p>
              <div className="lb-bars" role="img" aria-label={`처리 상태: ${Object.entries(c.summary.status).map(([s, n]) => `${STATUS[s] ?? s} ${n}건`).join(", ")}`}>
                {Object.entries(c.summary.status)
                  .sort((a, b) => b[1] - a[1])
                  .map(([s, n]) => (
                    <div key={s} className="lb-bar">
                      <span>{STATUS[s] ?? s}</span>
                      <span className="lb-track">
                        <i style={{ width: `${(n / c.summary!.input) * 100}%` }} />
                      </span>
                      <b>{n}</b>
                    </div>
                  ))}
              </div>
              <p className="lb-note">레포의 artifacts/run-summary.json 값이에요. 합성 입력이라 실제 업무 데이터의 분포를 뜻하지 않아요.</p>
              {c.proposals && (
                <div className="tw lb-prop">
                  <h3>사람이 검토할 업무 제안 {c.proposals.length}건</h3>
                  <table>
                    <thead><tr><th>주제</th><th>근거 문의</th><th>시장</th></tr></thead>
                    <tbody>
                      {c.proposals.map((p) => (
                        <tr key={p.topic}><th scope="row">{TOPIC[p.topic] ?? p.topic}</th><td>{p.evidence_refs.join(", ")}</td><td>{p.markets.join(", ")}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
          {c.runbook.rest.length > 0 && (
            <div className="doc">
              {c.runbook.rest.map((s, n) => (
                <details key={s.title}>
                  <summary>
                    {s.title}
                    <ChevronDown aria-hidden="true" />
                  </summary>
                  <div className="in prose" dangerouslySetInnerHTML={{ __html: rbHtml[n] }} />
                </details>
              ))}
            </div>
          )}
        </section>
      )}

      {c.runbook && <p className="lb-end">실습은 여기까지예요. 아래는 이 설계의 범위와 비슷한 기록이에요.</p>}

      <section className="sec">
        <SecHead title="AI가 어디까지 하나요" />
        {cur && goal && (
          <dl className="lb-sum">
            <div>
              <dt>{cur.label}</dt>
              <dd>{cur.write}</dd>
            </div>
            <div>
              <dt>{goal.label}</dt>
              <dd>{goal.write}</dd>
            </div>
          </dl>
        )}
        <More label="자율성 수준과 프로젝트 단계 자세히 보기">
          <div className="lb-levels">
        <ol className="lb-track5" aria-label="자율성 수준">
          {A.map((a) => {
            const n = +a.lv.slice(1);
            const now = aNow.includes(n);
            const g = !now && aGoal.includes(n);
            return (
              <li key={a.lv} className={now ? "now" : g ? "goal" : ""}>
                <span className="lb-lv">
                  <b className="mono">{a.lv}</b>
                  {now && <span className="badge ac">지금</span>}
                  {g && <span className="badge">목표</span>}
                </span>
                <span>{a.ai}</span>
                <small>{a.run}</small>
              </li>
            );
          })}
        </ol>
        <SecHead title="프로젝트 단계" as="h3" />
        <ol className="lb-track5" aria-label="프로젝트 단계">
          {P.map((p) => {
            const done = c.json.implemented_project_stages.includes(p.no);
            const goalP = c.json.designed_project_stages.includes(p.no);
            return (
              <li key={p.no} className={done ? "now" : goalP ? "goal" : "off"}>
                <span className="lb-lv">
                  <b className="mono">P{p.no}</b>
                  {done && <span className="badge ac">일부 구현</span>}
                  {!done && goalP && <span className="badge">설계</span>}
                </span>
                <span>{p.t}</span>
                {!done && !goalP && <small>다루지 않음</small>}
              </li>
            );
          })}
        </ol>
        <p className="lb-note">
          <Link className="lk" href="/roadmap/05-execution-contracts/">
            자율성 수준 뜻
          </Link>{" "}
          ·{" "}
          <Link className="lk" href="/roadmap/#stage-4">
            P1~P5 실습 프로젝트
          </Link>
        </p>
        <SecHead title="쓰는 시스템" as="h3" />
        <div className="chips lb-sys">
          {c.json.systems.map((s) => (
            <span key={s} className="chip">
              {s}
            </span>
          ))}
        </div>
          </div>
        </More>
        {before.length > 0 && (
          <>
            <SecHead title="먼저 볼 사례" as="h3" />
            <ul className="rows">
              {before.map((b) => (
                <li key={b!.id}>
                  <Link className="row" href={`/library/cases/${b!.id}/`}>
                    <span className="tx">
                      <b>{b!.t}</b>
                      <span>
                        {b!.area} · {b!.industry}
                      </span>
                    </span>
                    <ChevronRight className="go" aria-hidden="true" />
                  </Link>
                </li>
              ))}
            </ul>
          </>
        )}
      </section>

      {c.limits && (
        <section className="sec">
          <SecHead title={c.limits.title.replace(/^\d+\.\s*/, "")} />
          <div className="prose lb-body" dangerouslySetInnerHTML={{ __html: limitsHtml }} />
        </section>
      )}

      <section className="sec">
        <SecHead title="비슷한 업무의 공개 기록" />
        {fails.length === 0 && pubs.length === 0 && (
          <p className="lb-note lb-lead">
            연결한 기록이 없어요.{" "}
            <Link className="lk" href="/library/failures/#캡스톤-설계에-쓰는-점검표">
              캡스톤 설계 점검표
            </Link>
            의 여덟 질문으로 점검해요.
          </p>
        )}
        {fails.length > 0 && (
          <>
            <h3 className="lb-h3">멈추거나 되돌린 기록</h3>
            <ul className="rows">
              {fails.map((f) => (
                <li key={f.id}>
                  <Link className="row" href={`/library/failures/${f.id}/`}>
                    <span className="tx">
                      <b>{f.org}</b>
                      <span>{f.domain}</span>
                    </span>
                    <span className="meta">
                      {f.outcome.map((o) => (
                        <span key={o} className="badge err">
                          {lib.outShort(o)}
                        </span>
                      ))}
                    </span>
                    <ChevronRight className="go" aria-hidden="true" />
                  </Link>
                </li>
              ))}
            </ul>
          </>
        )}
        {pubs.length > 0 && (
          <>
            <h3 className="lb-h3">운영하고 있다고 공개한 기록</h3>
            <ul className="rows">
              {pubs.map((p) => (
                <li key={p.id}>
                  <Link className="row" href={`/library/public/${p.id}/`}>
                    <span className="tx">
                      <b>{p.org}</b>
                      <span>{p.w}</span>
                    </span>
                    <ChevronRight className="go" aria-hidden="true" />
                  </Link>
                </li>
              ))}
            </ul>
          </>
        )}
        {c.failureNote && (
          <More label="실패 사례 점검 원문">
            <div className="prose" dangerouslySetInnerHTML={{ __html: failHtml }} />
          </More>
        )}
      </section>

      <section className="sec">
        <SecHead title="사례 문서" right={<a href={ghBlob(c.path)}>원문</a>} />
        <More label={`설계 문서 ${c.rest.length + (c.intro ? 1 : 0)}개 항목 보기`}>
        {c.intro && (
          <div className="doc">
            <details>
              <summary>
                사례 소개
                <ChevronDown aria-hidden="true" />
              </summary>
              <div className="in prose" dangerouslySetInnerHTML={{ __html: introHtml }} />
            </details>
          </div>
        )}
        <div className="doc">
          {c.rest.map((s, n) => (
            <details key={s.title}>
              <summary>
                {s.title}
                <ChevronDown aria-hidden="true" />
              </summary>
              <div className="in prose" dangerouslySetInnerHTML={{ __html: restHtml[n] }} />
            </details>
          ))}
        </div>
        </More>
        <p className="lb-note">
          로드맵 레포 문서를 그대로 옮겼어요. 고칠 곳은 <a className="lk" href={`${ROADMAP_URL}/issues`}>로드맵 레포 이슈</a>로 알려 주세요.
        </p>
      </section>

      <nav className="pn" aria-label="추천 학습 순서로 이전, 다음 사례">
        {prev ? (
          <Link href={`/library/cases/${prev.id}/`}>
            <ChevronLeft className="i" aria-hidden="true" />
            <span>
              <small>이전 사례</small>
              <b>{prev.t}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
        {next ? (
          <Link className="r" href={`/library/cases/${next.id}/`}>
            <ChevronRight className="i" aria-hidden="true" />
            <span>
              <small>다음 사례</small>
              <b>{next.t}</b>
            </span>
          </Link>
        ) : (
          <span className="empty" />
        )}
      </nav>
    </>
  );
}
