// 표 장면의 오른쪽 그림이에요. 지금 표(들)와, 조회했다면 그 결과 표를 그려요.
// 앞 화면에 없던 행만 칠하고, 사라진 행 수를 적어요. 값은 scripts/check-try.mjs가 PGlite(SQL)나 pandas로 실제와 맞춰 봐요.

export type Cell = string | number | null;
export type Tbl = { cols: string[]; rows: Cell[][] };

const key = (r: Cell[]) => JSON.stringify(r.map((c) => (c === null ? null : String(c))));

function Grid({ name, now, prev, empty }: { name: string; now: Tbl; prev?: Tbl; empty: string }) {
  const before = new Set((prev?.rows ?? []).map(key));
  const after = new Set(now.rows.map(key));
  const gone = prev ? prev.rows.filter((r) => !after.has(key(r))).length : 0;
  return (
    <div className="tb-one">
      <p className="tb-name">
        <code>{name}</code>
        <small>{now.rows.length}행</small>
        {gone > 0 && <small className="tb-gone">{gone}행 바뀌거나 사라짐</small>}
      </p>
      <div className="tb-scroll">
        <table className="tt-vars tb-grid">
          <thead>
            <tr>{now.cols.map((c, i) => <th scope="col" key={i}>{c}</th>)}</tr>
          </thead>
          <tbody>
            {now.rows.map((r, i) => {
              const fresh = !!prev && !before.has(key(r));
              return (
                <tr key={i} className={fresh ? "chg" : ""}>
                  {r.map((c, j) => (
                    <td key={j}>{c === null ? <span className="tb-null">{empty}</span> : String(c)}</td>
                  ))}
                </tr>
              );
            })}
            {now.rows.length === 0 && (
              <tr><td colSpan={now.cols.length} className="tb-null">행이 없어요</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default function TableView({
  tables,
  prev,
  result,
  prevResult,
  lang,
}: {
  tables: Record<string, Tbl>;
  prev?: Record<string, Tbl>;
  result?: Tbl;
  prevResult?: Tbl;
  lang: "sql" | "python";
}) {
  const empty = lang === "sql" ? "NULL" : "NaN";
  return (
    <figure className="tt-pic tb-pic" aria-label="표 그림">
      <figcaption>{lang === "sql" ? "테이블" : "데이터프레임"}</figcaption>
      {Object.entries(tables).map(([name, t]) => (
        <Grid key={name} name={name} now={t} prev={prev?.[name]} empty={empty} />
      ))}
      {result && (
        <div className="tb-result">
          <Grid name="결과" now={result} prev={prevResult} empty={empty} />
        </div>
      )}
    </figure>
  );
}
