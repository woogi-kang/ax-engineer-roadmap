import type { Metadata } from "next";
import Link from "next/link";
import { roadmap, ghBlob, readRmJson, ROADMAP_URL } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { autonomyLevels, autonomyRange, caseDetail, library, projectStages } from "@/lib/library";
import { CASES, FAILS, PUBS, caseShow } from "@/lib/library-show";
import { Checks, Facts, Flow, Fold, Level, LibHead, LibRead, PrevNext, Sec, SideLinks, orgShort } from "@/components/LibShow";
import CopyText from "@/components/CopyText";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import "../../library.css";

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

/** 터미널 칸 */
function Cmd({ code }: { code: string }) {
  return (
    <div className="lb-cmd">
      <div>
        <span>터미널</span>
        <CopyText text={code} className="lb-cp" label="복사" done="복사했어요" />
      </div>
      <pre>
        {code.split("\n").map((x, k) => (
          <code key={k}>{x}</code>
        ))}
      </pre>
    </div>
  );
}

const STATUS: Record<string, string> = { ready: "바로 정리", review_required: "사람이 검토", invalid: "쓸 수 없음", duplicate: "중복", spam: "스팸" };
const TONE: Record<string, string> = { ready: "u1", review_required: "u2", invalid: "u3" };

/** workflow-proposals.json의 주제 이름 */
const TOPIC: Record<string, string> = { irritation: "피부 자극", packaging: "포장", scent: "향", delivery: "배송" };

/** 레포의 현재 상태와 설계 목표를 짧게 */
const NOW = (runnable: boolean) => (runnable ? "읽고 제안까지" : "설계 문서까지");
const GOAL = (write: string) => (/제한된 범위/.test(write) ? "승인 뒤 제한 실행" : /샌드박스/.test(write) ? "승인 뒤 시험 실행" : "초안 만들기까지");

export default async function CasePage({ params }: Params) {
  const c = caseDetail((await params).id);
  const show = caseShow(c.id);
  const r = roadmap();
  const lib = library();
  const md = (s: string) => renderRoadmapMd(c.path, s);
  const A = autonomyLevels();
  const P = projectStages();
  const [cur, goal] = c.boundary;
  const aNow = autonomyRange(c.json.current_autonomy);
  const aGoal = autonomyRange(c.json.designed_autonomy);
  const k = CASES.indexOf(show);
  const link = (x?: (typeof CASES)[number]) => x && { t: x.t, h: `/library/cases/${x.id}/` };
  const before = c.json.recommended_after.map((id) => caseShow(id)).filter(Boolean);
  const pubs = c.publicIds.map((id) => lib.pub.find((p) => p.id === id)!);
  const fails = c.failureIds.filter((id) => FAILS[id]);
  // 함께 볼 것: 설계 목표에서 가장 먼저 만드는 로드맵 프로젝트와 채울 템플릿
  const stage = [...c.json.designed_project_stages].sort((a, b) => a - b)[0];
  const project = r.topics.find((t) => t.kind === "project" && t.n === stage);
  const tpl = r.templates.find((t) => t.slug === show.tpl);
  const [introHtml, failHtml, limitsHtml] = await Promise.all([md(c.intro), md(c.failureNote.replace(/^> ?/gm, "")), c.limits ? md(c.limits.body) : ""]);
  // 대시보드 캡처는 지금 실행 결과와 숫자가 달라서 빼고, 위에서 원본 데이터로 만든 그림을 보여 줘요.
  const restHtml = (await Promise.all(c.rest.map((s) => md(s.body)))).map((h) => h.replace(/<p><img[^>]*-dashboard\.png[^>]*><\/p>/g, ""));
  const rbHtml = c.runbook ? await Promise.all(c.runbook.rest.map((s) => renderRoadmapMd(c.runbook!.path, s.body))) : [];
  const units = c.summary ? Object.keys(STATUS).flatMap((x) => (c.summary!.status[x] ? [[x, c.summary!.status[x]] as const] : [])) : [];
  const other = units.filter(([x]) => !TONE[x]);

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
      <LibRead
        crumb={[["사례·자료", "/cases/"], ["업무 사례", "/library/"]]}
        head={<LibHead title={show.t} lede={show.lede} />}
        aside={
          <div className="lb-card">
            <Facts
              items={[
                ["지금", NOW(c.runnable)],
                ["목표", GOAL(goal?.write ?? "")],
                ["위험", c.risk],
                ["난이도", <Level key="d" v={c.diff} />],
              ]}
            />
            <SideLinks
              title="함께 볼 것"
              items={[
                ...(project ? [{ t: project.t.replace(/^P\d · /, ""), s: `로드맵 P${stage}`, h: `/roadmap/${project.slug}/` }] : []),
                ...(tpl ? [{ t: tpl.t, s: "템플릿", h: `/library/templates/${tpl.slug}/` }] : []),
              ]}
            />
          </div>
        }
      >
        <Sec title="일이 흘러가는 순서" className="lb-first">
          <Flow steps={show.flow} />
        </Sec>

        {c.summary && (
          <Sec title={`가상 의견 ${c.summary.input}건을 넣으면`} sub={`할 일 제안 ${c.summary.proposals}건이 나와요.`}>
            <figure className="lb-units" aria-label={`${c.summary.input}건 가운데 ${units.map(([x, n]) => `${STATUS[x]} ${n}`).join(", ")}`}>
              <div>{units.flatMap(([x, n]) => Array.from({ length: n }, (_, i) => <i key={x + i} className={TONE[x] ?? "u4"} />))}</div>
              <ul>
                {units
                  .filter(([x]) => TONE[x])
                  .map(([x, n]) => (
                    <li key={x}>
                      <i className={TONE[x]} />
                      {STATUS[x]}
                      <b>{n}건</b>
                    </li>
                  ))}
                {other.length > 0 && (
                  <li>
                    <i className="u4" />
                    {other.map(([x]) => STATUS[x]).join(", ")}
                    <b>{other.reduce((a, [, n]) => a + n, 0)}건</b>
                  </li>
                )}
              </ul>
            </figure>
          </Sec>
        )}

        {c.runbook?.run[0] && (
          <Sec title="따라 해 보기">
            <Cmd code={c.runbook.run[0]} />
            <p className="lb-p">
              외부 연결이나 계정 없이 돌아가요. 결과는 <code>artifacts/</code> 폴더에 생겨요.
            </p>
          </Sec>
        )}

        {show.make && (
          <Sec title="만들어 보는 것">
            <Checks items={show.make} />
          </Sec>
        )}

        <Sec title="아직 안 되는 것">
          <Checks items={show.limits} no />
        </Sec>

        <div className="lb-folds sec">
          {c.runbook && (
            <Fold title="처음부터 따라 하기">
              <p className="lb-p">파이썬만 있으면 돼요. 명령은 레포 맨 위 폴더에서 쳐요.</p>
              <ol className="lb-steps">
                <li>
                  <b>로드맵 레포 받기</b>
                  <Cmd code={`git clone ${ROADMAP_URL}.git\ncd ax-engineer-roadmap`} />
                </li>
                {c.runbook.run[0] && (
                  <li>
                    <b>실행하기</b>
                    <small>분류 결과, 검토할 것, 할 일 제안, 평가 결과, 대시보드가 생겨요. 기대한 결과와 하나라도 다르면 종료 코드 1로 끝나요.</small>
                    <Cmd code={c.runbook.run[0]} />
                  </li>
                )}
                {c.runbook.run[1] && (
                  <li>
                    <b>올라간 결과와 같은지 확인하기</b>
                    <small>빈 임시 폴더에서 다시 만든 결과가 레포에 올라간 결과와 같은지 봐요.</small>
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
              {c.runbook.rest.map((s, n) => (
                <Fold key={s.title} title={s.title}>
                  <div className="prose" dangerouslySetInnerHTML={{ __html: rbHtml[n] }} />
                </Fold>
              ))}
              <p className="lb-p">
                <a className="lk" href={ghBlob(c.runbook.path)}>
                  실행 안내 원문
                </a>
              </p>
            </Fold>
          )}
          {c.proposals && c.summary && (
            <Fold title={`할 일 제안 ${c.proposals.length}건 자세히 보기`}>
              <p className="lb-p">
                {c.summary.asOf}에 돌린 결과예요. {c.summary.passed ? "평가를 통과했어요." : "평가를 통과하지 못했어요."} 가상 의견이라 실제 업무의 비율과는 달라요.
              </p>
              <div className="tw">
                <table>
                  <thead>
                    <tr>
                      <th>주제</th>
                      <th>근거가 된 의견</th>
                      <th>나라</th>
                    </tr>
                  </thead>
                  <tbody>
                    {c.proposals.map((p) => (
                      <tr key={p.topic}>
                        <td>{TOPIC[p.topic] ?? p.topic}</td>
                        <td>{p.evidence_refs.join(", ")}</td>
                        <td>{p.markets.join(", ")}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Fold>
          )}
          <Fold title="AI가 어디까지 하나요">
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
                <div>
                  <dt>쓰는 시스템</dt>
                  <dd>{c.json.systems.join(", ")}</dd>
                </div>
                <div>
                  <dt>공개한 근거</dt>
                  <dd>
                    {c.ev} · {c.json.verified_at} 확인
                  </dd>
                </div>
              </dl>
            )}
            <h3 className="lb-h3">자율성 수준</h3>
            <ol className="lb-lvs">
              {A.map((a) => {
                const n = +a.lv.slice(1);
                const now = aNow.includes(n);
                const g = !now && aGoal.includes(n);
                return (
                  <li key={a.lv} className={now ? "now" : undefined}>
                    <b>{a.lv}</b>
                    <span>
                      {a.ai}
                      <small>{a.run}</small>
                    </span>
                    <em>{now ? "지금" : g ? "목표" : ""}</em>
                  </li>
                );
              })}
            </ol>
            <h3 className="lb-h3">프로젝트 단계</h3>
            <ol className="lb-lvs">
              {P.map((p) => {
                const done = c.json.implemented_project_stages.includes(p.no);
                const g = c.json.designed_project_stages.includes(p.no);
                return (
                  <li key={p.no} className={done ? "now" : undefined}>
                    <b>P{p.no}</b>
                    <span>{p.t}</span>
                    <em>{done ? "일부 구현" : g ? "설계" : ""}</em>
                  </li>
                );
              })}
            </ol>
            <p className="lb-p">
              <Link className="lk" href="/roadmap/05-execution-contracts/">
                자율성 수준의 뜻
              </Link>{" "}
              ·{" "}
              <Link className="lk" href="/roadmap/#stage-4">
                P1~P5 실습 프로젝트
              </Link>
            </p>
          </Fold>
          {before.length > 0 && (
            <Fold title="먼저 보면 좋은 사례">
              <ul className="lb-links">
                {before.map((x) => (
                  <li key={x.id}>
                    <Link className="lk" href={`/library/cases/${x.id}/`}>
                      {x.t}
                    </Link>{" "}
                    {x.lede}
                  </li>
                ))}
              </ul>
            </Fold>
          )}
          <Fold title="비슷한 업무를 한 회사들">
            {pubs.length + fails.length === 0 && (
              <p className="lb-p">
                아직 이어 둔 기록이 없어요.{" "}
                <Link className="lk" href="/library/failures/#캡스톤-설계에-쓰는-점검표">
                  여덟 가지 점검 질문
                </Link>
                으로 살펴봐요.
              </p>
            )}
            {pubs.length > 0 && (
              <>
                <h3 className="lb-h3">쓰고 있다고 밝힌 곳</h3>
                <ul className="lb-links">
                  {pubs.map((p) => (
                    <li key={p.id}>
                      <Link className="lk" href={`/library/public/${p.id}/`}>
                        {orgShort(p.org)}
                      </Link>{" "}
                      {PUBS[p.id].w}
                    </li>
                  ))}
                </ul>
              </>
            )}
            {fails.length > 0 && (
              <>
                <h3 className="lb-h3">멈추거나 되돌린 곳</h3>
                <ul className="lb-links">
                  {fails.map((id) => (
                    <li key={id}>
                      <Link className="lk" href={`/library/failures/${id}/`}>
                        {FAILS[id].org}
                      </Link>{" "}
                      {FAILS[id].w}
                    </li>
                  ))}
                </ul>
              </>
            )}
            {c.failureNote && <div className="prose" dangerouslySetInnerHTML={{ __html: failHtml }} />}
          </Fold>
          <Fold title={`설계 문서 ${c.rest.length + (c.intro ? 1 : 0) + (c.limits ? 1 : 0)}개 항목`}>
            {c.intro && (
              <Fold title="사례 소개">
                <div className="prose" dangerouslySetInnerHTML={{ __html: introHtml }} />
              </Fold>
            )}
            {c.rest.map((s, n) => (
              <Fold key={s.title} title={s.title}>
                <div className="prose" dangerouslySetInnerHTML={{ __html: restHtml[n] }} />
              </Fold>
            ))}
            {c.limits && (
              <Fold title={c.limits.title}>
                <div className="prose" dangerouslySetInnerHTML={{ __html: limitsHtml }} />
              </Fold>
            )}
          </Fold>
        </div>
        <p className="lb-note">
          실제 회사의 성과가 아니라 연습용 설계예요. 원문은 <a className="lk" href={ghBlob(c.path)}>사례 문서</a>에 있고, 고칠 곳은 <a className="lk" href={`${ROADMAP_URL}/issues`}>이슈</a>로 알려 주세요.
        </p>
        <PrevNext label="이전, 다음 업무 사례" prev={link(CASES[k - 1])} next={link(CASES[k + 1])} />
      </LibRead>
    </>
  );
}
