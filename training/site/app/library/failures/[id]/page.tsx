import type { Metadata } from "next";
import Link from "next/link";
import { X } from "lucide-react";
import { roadmap, ghBlob } from "@/lib/roadmap";
import { library, regionKo } from "@/lib/library";
import { CAUSE_SHOW, FAILS, FAIL_ORDER, caseShow } from "@/lib/library-show";
import { Checks, Fold, LibHead, LibRead, OrgTile, PrevNext, Sec, SideLinks, Sources } from "@/components/LibShow";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";
import "../../library.css";

type Params = { params: Promise<{ id: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return library().fails.map((f) => ({ id: f.id }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { id } = await params;
  const lib = library();
  const f = lib.fails.find((x) => x.id === id);
  const desc = f
    ? `${f.org}의 AI 실패·중단 공개 기록이에요. ${f.change} ${f.happened}`
    : undefined;
  return pageMeta({
    path: `/library/failures/${id}/`,
    title: f && fitTitle([`${f.org} AI 실패·중단 사례: ${f.domain}`, `${f.org} AI 실패·중단 사례`]),
    description: desc,
    type: "article",
    modifiedTime: lib.failMeta.checked,
    section: "실패·중단 사례",
    keywords: f ? [f.org, f.domain, "AI 실패 사례", "AX 중단 사례", "리스크 점검"] : undefined,
  });
}
/** 이전, 다음은 레포의 사례 번호 순서예요 */
export default async function FailurePage({ params }: Params) {
  const { id } = await params;
  const lib = library();
  const r = roadmap();
  const k = lib.fails.findIndex((x) => x.id === id);
  const f = lib.fails[k];
  const show = FAILS[f.id];
  const link = (x?: { id: string }) => x && { t: FAILS[x.id].pn ?? FAILS[x.id].org, h: `/library/failures/${x.id}/` };
  const causes = f.causes.map((c) => lib.causes.find((x) => x.code === c)!).filter(Boolean);
  // 같은 원인의 사례: 원인이 많이 겹치는 순서로 두 건까지
  const same = FAIL_ORDER.filter((x) => x !== f.id)
    .map((x) => ({ x, both: lib.fails.find((y) => y.id === x)!.causes.filter((c) => f.causes.includes(c)) }))
    .filter((x) => x.both.length)
    .sort((a, b) => b.both.length - a.both.length)
    .slice(0, 2);
  const qs = lib.capstone.map((c, n) => ({ ...c, n: n + 1 })).filter((c) => c.ids.includes(f.id));
  const related = f.related.map((cid) => r.cases.find((x) => x.id === cid)).filter((x) => !!x);

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["실패·중단 사례", "/library/failures/"],
            [f.org, `/library/failures/${f.id}/`],
          ]),
          articleJsonLd({
            type: "Article",
            headline: `${f.org} · ${f.domain} (실패·중단 사례)`,
            description: `${f.change} ${f.happened}`,
            path: `/library/failures/${f.id}/`,
            dateModified: lib.failMeta.checked,
            section: "실패·중단 사례",
            keywords: [f.org, f.domain, "AI 실패 사례", "AX 리스크"],
          }),
        ]}
      />
      <LibRead
        crumb={[["사례·자료", "/cases/"], ["실패 사례", "/library/failures/"]]}
        head={<LibHead title={show.t} lede={show.lede} icon={<OrgTile id={f.id} org={show.org} size="lg" />} />}
        aside={
          <div className="lb-card is-links">
            <SideLinks title="같은 원인의 사례" items={same.map(({ x, both }) => ({ t: FAILS[x].org, s: CAUSE_SHOW[both[0]], h: `/library/failures/${x}/` }))} />
            <SideLinks title="함께 볼 업무 사례" items={related.map((c) => ({ t: caseShow(c.id).t, s: caseShow(c.id).ind, h: `/library/cases/${c.id}/` }))} />
          </div>
        }
      >
        <Sec title="무슨 일이 있었나요" className="lb-first">
          <ol className="lb-time">
            {show.ev.map(([d, t, bad]) => (
              <li key={d + t} className={bad ? "bad" : undefined}>
                <span>{d}</span>
                <b>{t}</b>
              </li>
            ))}
          </ol>
        </Sec>
        <Sec title="왜 멈췄나요">
          <ul className="lb-whys">
            {show.why.map(([t, x]) => (
              <li key={t}>
                <X aria-hidden="true" />
                <b>{t}</b>
                <p>{x}</p>
              </li>
            ))}
          </ul>
        </Sec>
        <Sec title="내 일에 옮기면">
          <Checks items={show.todo} />
        </Sec>
        <Sources items={f.sources.map((s) => ({ t: s.publisher || "원문", s: s.published || `${s.checked} 확인`, h: s.url }))}>
          <p className="lb-aftersrc">{show.note}</p>
        </Sources>
        <div className="lb-folds sec">
          <Fold title="확인한 내용 모두 보기">
            <dl className="lb-sum">
              <div>
                <dt>조직과 업무</dt>
                <dd>
                  {f.org} · {f.domain} · {regionKo(f.region)}
                </dd>
              </div>
              <div>
                <dt>바꾸려 한 것</dt>
                <dd>{f.change}</dd>
              </div>
              <div>
                <dt>있었던 일</dt>
                <dd>{f.happened}</dd>
              </div>
              <div>
                <dt>결과</dt>
                <dd>{f.outcome.map((o) => `${lib.outShort(o)}: ${lib.outMean(o)}`).join(" ")}</dd>
              </div>
              <div>
                <dt>판단 지표</dt>
                <dd>{f.metric}</dd>
              </div>
              <div>
                <dt>점검할 것</dt>
                <dd>{f.check}</dd>
              </div>
              {causes.map((c) => (
                <div key={c.code}>
                  <dt>{CAUSE_SHOW[c.code] ?? c.ko}</dt>
                  <dd>
                    {c.mean}{" "}
                    <Link className="lk" href={`/library/failures/?cause=${c.code}#fail-list`}>
                      같은 원인 {c.n}건
                    </Link>
                  </dd>
                </div>
              ))}
              <div>
                <dt>근거</dt>
                <dd>
                  {lib.evidShort(f.evidence)}. {lib.evidMean(f.evidence)}
                </dd>
              </div>
              {f.sources.map((s, n) => (
                <div key={s.url}>
                  <dt>{s.publisher || `출처 ${n + 1}`}</dt>
                  <dd>
                    {s.supports} ({s.checked} 확인)
                  </dd>
                </div>
              ))}
              {f.limits.map((l) => (
                <div key={l}>
                  <dt>한계</dt>
                  <dd>{l}</dd>
                </div>
              ))}
            </dl>
            {f.id === "FG01" && (
              <figure className="lb-goal">
                <figcaption>주문 정확도</figcaption>
                <div role="img" aria-label="증권사 보고서가 본 정확도는 80% 초반이고 확대 목표는 95% 이상이었어요.">
                  <i style={{ width: "82%" }} />
                  <span className="now" style={{ left: "82%" }}>증권사 보고서 80% 초반</span>
                  <u style={{ left: "95%" }} />
                  <span style={{ left: "100%" }}>확대 목표 95% 이상</span>
                </div>
                <p>보고서는 정확한 값을 밝히지 않아 막대 끝은 어림한 위치예요.</p>
              </figure>
            )}
          </Fold>
          {qs.length > 0 && (
            <Fold title="이 사례에서 나온 점검 질문">
              <Checks items={qs.map((c) => c.q)} />
              <p className="lb-p">
                <Link className="lk" href="/library/failures/#캡스톤-설계에-쓰는-점검표">
                  점검 질문 모두 보기
                </Link>
              </p>
            </Fold>
          )}
        </div>
        <p className="lb-note">
          원인은 읽은 자료가 설명한 만큼만 붙였고, 저희가 따로 조사하지 않았어요. 원문은 <a className="lk" href={ghBlob("research/ax-failure-cases.md")}>실패 사례 문서</a>에 있어요. 상표는 각 회사의 것이에요(<Link className="lk" href="/legal/">이용 안내</Link>).
        </p>
        <PrevNext label="이전, 다음 실패 사례" prev={link(lib.fails[k - 1])} next={link(lib.fails[k + 1])} />
      </LibRead>
    </>
  );
}
