import Link from "next/link";
import { ArrowUpRight, ChevronRight } from "lucide-react";
import type { FindingBar, hiringInsights, Posting } from "@/lib/hiring-insights";
import styles from "./findings.module.css";

function Bars({ caption, bars }: { caption: string; bars: FindingBar[] }) {
  const max = Math.max(1, ...bars.map((b) => b.of ?? b.n));
  return (
    <figure className={styles.bars}>
      <figcaption>{caption}</figcaption>
      <ul>
        {bars.map((b) => (
          <li key={b.label} data-on={b.on ? "" : undefined}>
            <span>{b.label}</span>
            <i aria-hidden="true">
              <i style={{ width: `${((b.n / max) * 100).toFixed(1)}%` }} />
            </i>
            <b>{b.of ? `${b.of}건 중 ${b.n}건` : `${b.n}건`}</b>
          </li>
        ))}
      </ul>
    </figure>
  );
}

function Postings({ items }: { items: Posting[] }) {
  return (
    <ul className={styles.posts}>
      {items.map((p) => {
        const body = (
          <>
            <span>
              <b>{p.title}</b>
              <small>
                {p.company}
                {p.closed && " · 읽을 때 마감"}
                {!p.url && " · 원문 주소 모름"}
              </small>
              {p.why && <small>{p.why}</small>}
            </span>
            {p.url && <ArrowUpRight aria-hidden="true" />}
          </>
        );
        return (
          <li key={p.id}>
            {p.url ? (
              <a href={p.url} target="_blank" rel="noopener noreferrer">
                {body}
              </a>
            ) : (
              <div>{body}</div>
            )}
          </li>
        );
      })}
    </ul>
  );
}

/** 채용 현황 맨 위. 공고를 읽고 찾은 것을 한 줄씩 보여 주고, 누르면 막대와 근거 공고, 준비할 강의가 나와요. */
export default function Findings({ data, source }: { data: ReturnType<typeof hiringInsights>; source: string }) {
  return (
    <section className={styles.wrap} aria-labelledby="findings-heading">
      <h2 id="findings-heading">공고에서 찾은 다섯 가지</h2>
      <p className={styles.basis}>
        국내 공고 {data.total}건을 읽고 셌어요. 이 가운데 {data.readLast}건은 {data.readOn}에, 나머지는 {data.earlier[0].replace(/ \d+일$/, "")}에 읽었어요.
      </p>
      <ul className="rows">
        {data.findings.map((f) => (
          <li key={f.key}>
            <details className={styles.item} id={`finding-${f.key}`}>
              <summary>
                <span className={styles.value}>
                  <span aria-hidden="true">
                    {f.value[0]}
                    <b>{f.value[1]}</b>
                    {f.value[2]}
                  </span>
                  <span className="sr-only">{f.spoken}</span>
                </span>
                <span className={styles.text}>
                  <b>{f.title}</b>
                  <span>{f.sub}</span>
                </span>
                <ChevronRight aria-hidden="true" />
              </summary>
              <div className={styles.body}>
                <div>
                  <Bars caption={f.caption} bars={f.bars} />
                  <p className={styles.note}>{f.note}</p>
                </div>
                <div>
                  <h3>준비할 것</h3>
                  <p>{f.prep}</p>
                  <ul className={styles.links}>
                    {f.links.map(([t, h]) => (
                      <li key={h}>
                        <Link href={h}>
                          {t}
                          <ChevronRight aria-hidden="true" />
                        </Link>
                      </li>
                    ))}
                  </ul>
                </div>
                {f.examples.length > 0 && (
                  <div className={styles.wide}>
                    <h3>공고 예시</h3>
                    <Postings items={f.examples} />
                  </div>
                )}
                {f.all && (
                  <details className={`${styles.all} ${styles.wide}`}>
                    <summary>
                      {f.all.label} 모두 보기
                      <ChevronRight aria-hidden="true" />
                    </summary>
                    <Postings items={f.all.postings} />
                  </details>
                )}
              </div>
            </details>
          </li>
        ))}
      </ul>
      <details className={styles.all}>
        <summary>
          어떻게 셌나요
          <ChevronRight aria-hidden="true" />
        </summary>
        <div className={styles.method}>
          <p>
            원티드, 사람인, 리멤버 같은 채용 사이트와 회사 채용 페이지에서 모은 공고예요. 같은 채용이 여러 곳에 올라왔으면 한 번만 셌어요. 표본이라서 채용 시장 전체의 비율이나 증감은 알 수 없어요.
          </p>
          <p>
            {data.earlier[0]}부터 {data.earlier[1].replace(/^.*월 /, "")}까지 읽은 공고 {data.total - data.readLast}건도 들어 있어요. {data.total}건 가운데 {data.closed}건은 읽을 때 이미 마감됐어요. 지금도 뽑는지는 원문에서 확인해요.
          </p>
          <p>
            아래 월별 목록에 있는 잡코리아 공고는 본문이 대부분 그림이라 읽지 못했어요. 그래서 {data.total}건에는 거의 넣지 않았어요.
          </p>
          <p>
            하는 일과 필요한 역량은 AI가 공고를 읽고 {data.classifiedOn}에 분류했어요. 담당 업무를 읽지 못한 {data.unread}건은 하는 일을 분류하지 않았어요. 나머지 {data.agreement.of}건은 하는 일을 따로 두 번 분류했고, {data.agreement.same}건에서 같은 결과가 나왔어요. 사람이 모두 확인한 결과가 아니라서 틀린 분류가 있을 수 있어요.
          </p>
          <p>
            <a className="lk" href={source}>공고마다 붙인 분류 보기</a>
          </p>
        </div>
      </details>
    </section>
  );
}
