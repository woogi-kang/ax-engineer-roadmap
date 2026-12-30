import type { Metadata } from "next";
import Link from "next/link";
import { roadmap, ghBlob } from "@/lib/roadmap";
import { renderRoadmapMd } from "@/lib/markdown";
import { library, regionKo, IND_KO } from "@/lib/library";
import { PUBLISHER, PUBS, PUB_ORDER, STAGE_SHOW, VERIFY_SHOW, caseShow } from "@/lib/library-show";
import { Checks, Facts, Flow, Fold, IconRows, LibHead, LibRead, OrgTile, PrevNext, Sec, SideLinks, Sources, orgShort } from "@/components/LibShow";
import JsonLd from "@/components/JsonLd";
import { articleJsonLd, breadcrumbJsonLd, pageMeta } from "@/lib/seo";
import { fitTitle } from "@/lib/seo-text";
import "../../library.css";

type Params = { params: Promise<{ id: string }> };
export const dynamicParams = false;
export function generateStaticParams() {
  return library().pub.map((p) => ({ id: p.id }));
}
export async function generateMetadata({ params }: Params): Promise<Metadata> {
  const { id } = await params;
  const lib = library();
  const p = lib.pub.find((x) => x.id === id);
  const ind = p ? IND_KO[p.ind] ?? p.ind : "";
  const desc = p
    ? `${p.org}의 '${p.w}' 공개 AX 사례 분석이에요. ${regionKo(p.region)} ${ind} 분야, 도입 단계(${lib.stageKo(p.stage)})와 근거·한계를 원문 출처와 함께 정리했어요.`
    : undefined;
  return pageMeta({
    path: `/library/public/${id}/`,
    title: p && fitTitle([`${p.org} AI 도입 사례: ${p.w}`, `${p.org}: ${p.w}`]),
    description: desc,
    type: "article",
    modifiedTime: p?.checked,
    section: "공개 AX 사례",
    keywords: p ? [p.org, p.w, ind, "공개 AX 사례", "기업 AI 도입 사례"] : undefined,
  });
}

const RESULT = ["공개 결과", "이후 확인된 변화"];
const LEARN = ["로드맵에서 배울 점", "실습에서 물을 점"];
const EVID = ["근거와 한계", "주장 기록"];
const host = (u: string) => {
  try {
    return new URL(u).hostname.replace(/^www\./, "");
  } catch {
    return u;
  }
};

export default async function PublicCasePage({ params }: Params) {
  const { id } = await params;
  const lib = library();
  const r = roadmap();
  const order = PUB_ORDER.map((x) => lib.pub.find((p) => p.id === x)!);
  const k = PUB_ORDER.indexOf(id);
  const p = order[k];
  const show = PUBS[id];
  const org = orgShort(p.org);
  // 같은 회사의 사례가 둘 이상이면 제목만 보고 가릴 수 있게 업무 이름을 함께 적어요
  const name = order.filter((x) => orgShort(x.org) === org).length > 1 ? `${org}, ${show.w}` : org;
  const src = "research/public-ax-cases.md";
  const md = (s: string) => renderRoadmapMd(src, s);
  const steps = p.parts.filter((x) => ![...RESULT, ...LEARN, ...EVID].includes(x.label));
  const results = p.parts.filter((x) => RESULT.includes(x.label));
  const learns = p.parts.filter((x) => LEARN.includes(x.label));
  // 근거 코드 문장은 옆 칸의 도입 단계와 성과가 같은 뜻을 한국어로 보여 줘서 빼요
  const evid = p.parts.filter((x) => EVID.includes(x.label)).map((x) => ({ ...x, md: x.md.replace(/\s*근거 코드는 `[^`]+`(이?다)\./, "") }));
  const record = [...steps, ...results, ...learns, ...evid];
  const [recordH, notesH] = await Promise.all([record, p.notes].map((xs) => Promise.all(xs.map((x) => md(x.md)))));
  const related = p.related.map((cid) => r.cases.find((x) => x.id === cid)).filter((x) => !!x);
  const same = order.filter((x) => x.ind === p.ind && x.id !== p.id).slice(0, 4);
  const link = (x?: (typeof order)[number]) => x && { t: orgShort(x.org), h: `/library/public/${x.id}/` };

  return (
    <>
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["사례·자료", "/cases/"],
            ["공개 AX 사례", "/library/public/"],
            [p.org, `/library/public/${p.id}/`],
          ]),
          articleJsonLd({
            type: "Article",
            headline: `${p.org}: ${p.w}`,
            description: `${p.org}의 '${p.w}' 공개 AX 사례예요. ${regionKo(p.region)} ${IND_KO[p.ind] ?? p.ind} 분야, ${lib.stageKo(p.stage)} 단계의 업무 흐름과 근거·한계를 정리했어요.`,
            path: `/library/public/${p.id}/`,
            dateModified: p.checked,
            section: "공개 AX 사례",
            keywords: [p.org, p.w, IND_KO[p.ind] ?? p.ind, "AX 사례"],
          }),
        ]}
      />
      <LibRead
        crumb={[["사례·자료", "/cases/"], ["공개 사례", "/library/public/"]]}
        head={<LibHead title={name} lede={show.lede} icon={<OrgTile id={p.id} org={p.org} size="lg" />} />}
        aside={
          <div className="lb-card">
            <Facts
              items={[
                ["도입 단계", STAGE_SHOW[p.stage]],
                ["성과", VERIFY_SHOW[p.verify]],
                ["확인한 날", p.checked.replaceAll("-", ".")],
              ]}
            />
            <SideLinks title="비슷한 업무 사례" items={related.map((c) => ({ t: caseShow(c.id).t, h: `/library/cases/${c.id}/` }))} />
          </div>
        }
      >
        <Sec title="일이 흘러가는 순서" className="lb-first">
          <Flow steps={show.flow} />
        </Sec>
        {show.used && (
          <Sec title="먼저 쓴 곳" sub={show.used.sub}>
            <IconRows items={show.used.rows} />
          </Sec>
        )}
        {show.res && (
          <Sec title="회사가 밝힌 것" sub={p.verify === "cross-checked" ? "처음 값은 회사가 발표했고, 뒤에 바뀐 점은 언론 보도로 확인했어요." : "회사가 발표한 값이에요. 따로 검증한 결과가 아니에요."}>
            <IconRows items={show.res} />
          </Sec>
        )}
        <Sec title="배울 점">
          <Checks items={show.learn} />
        </Sec>
        <Sec title="공개되지 않은 것">
          <Checks items={show.hidden} no />
        </Sec>
        <Sources
          items={p.sources.map((s) => ({
            t: PUBLISHER[host(s.url)] ?? host(s.url),
            s: [s.published && `${s.published} 발행`, s.checked && `${s.checked} 확인`].filter(Boolean).join(", "),
            h: s.url,
          }))}
        />
        <div className="lb-folds sec">
          <Fold title="확인한 내용 모두 보기">
            <dl className="lb-sum">
              <div>
                <dt>분류</dt>
                <dd>
                  {regionKo(p.region)} · {IND_KO[p.ind] ?? p.ind} · {lib.sourceKo(p.source)}
                </dd>
              </div>
              {record.map((s, n) => (
                <div key={s.label + n}>
                  <dt>{s.label}</dt>
                  <dd className="prose" dangerouslySetInnerHTML={{ __html: recordH[n] }} />
                </div>
              ))}
            </dl>
          </Fold>
          {p.notes.length > 0 && (
            <Fold title="추가로 확인하고 고친 기록">
              <ul className="lb-notes">
                {p.notes.map((x, n) => (
                  <li key={n}>
                    {x.kind && <b>{x.kind}</b>}
                    <div className="prose" dangerouslySetInnerHTML={{ __html: notesH[n] }} />
                  </li>
                ))}
              </ul>
            </Fold>
          )}
          {same.length > 0 && (
            <Fold title={`같은 산업의 공개 사례: ${IND_KO[p.ind] ?? p.ind}`}>
              <ul className="lb-links">
                {same.map((x) => (
                  <li key={x.id}>
                    <Link className="lk" href={`/library/public/${x.id}/`}>
                      {orgShort(x.org)}
                    </Link>{" "}
                    {PUBS[x.id].w}
                  </li>
                ))}
              </ul>
            </Fold>
          )}
        </div>
        <p className="lb-note">
          원문은 <a className="lk" href={ghBlob(src)}>공개 사례 문서</a>에, 날짜와 표본은 <a className="lk" href={ghBlob("research/public-ax-cases.json")}>자료 파일</a>에 있어요. 상표는 각 회사의 것이에요(<Link className="lk" href="/legal/">이용 안내</Link>).
        </p>
        <PrevNext label="이전, 다음 공개 사례" prev={link(order[k - 1])} next={link(order[k + 1])} />
      </LibRead>
    </>
  );
}
