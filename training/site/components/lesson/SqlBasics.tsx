// SQL 1강 본문. 상품 여덟 줄이 든 표 하나로 네 문장과 WHERE를 보여 줘요. 원문(README)의 설명은 "더 보기"에 접어 두어요.
import { Check, X } from "lucide-react";
import { Inline } from "./Inline";

const FOUR = [["넣기", "INSERT"], ["골라 보기", "SELECT"], ["고치기", "UPDATE"], ["지우기", "DELETE"]];
const PRODUCTS: [number, string, string, number][] = [
  [1, "무선 이어폰", "audio", 35000], [2, "게이밍 마우스", "input", 28000], [3, "27인치 모니터", "display", 259000], [4, "USB-C 허브", "acc", 19900],
  [5, "노트북 거치대", "acc", 24000], [6, "기계식 키보드", "input", 89000], [7, "블루투스 스피커", "audio", 45000], [8, "웹캠", "display", 52000],
];
const KEYWORD = /\b(SELECT|FROM|WHERE|UPDATE|SET)\b/;

function MiniTable({ k }: { k: number }) {
  return (
    <span className="lb-mini"><svg width="150" height="104" viewBox="0 0 150 104" aria-hidden="true">
      {[0, 1, 2, 3].map((r) => [[10, 30], [46, 56], [108, 32]].map(([x, w], c) => {
        const on = k === 0 ? r === 3 && "in" : k === 1 ? r % 2 === 1 && "on" : k === 2 ? r === 2 && c === 2 && "now" : r === 2 && "out";
        return <rect key={`${r}-${c}`} className={on || undefined} x={x} y={10 + r * 22} width={w} height="16" rx="3" />;
      }))}
      {k === 3 && <path d="M6 62H144" />}
    </svg></span>
  );
}

function Sql({ code, out }: { code: string; out?: string }) {
  return (
    <div className="lb-sql cb">
      <div className="lb-sql-h"><span>SQL</span><button type="button" className="copy copy-tx" title="코드 복사" aria-label="코드 복사"><span className="cp">복사</span><span className="ck">복사했어요</span></button></div>
      <pre><code>{code.split(KEYWORD).map((t, i) => (i % 2 ? <i key={i}>{t}</i> : t))}</code></pre>
      {out && <div className="lb-sql-out"><span>실행 결과</span><samp>{out}</samp></div>}
    </div>
  );
}

function Rows({ hit, label, on, children }: { hit: number[]; label: string; on: "ok" | "no"; children: React.ReactNode }) {
  return (
    <div className="lb-hit" data-on={on}>
      <p>{children}<b>{label}</b><strong>{hit.length}줄</strong></p>
      <div aria-hidden="true">{PRODUCTS.map(([id]) => <i key={id} className={hit.includes(id) ? "on" : undefined} />)}</div>
    </div>
  );
}

export default function SqlBasics() {
  return (
    <>
      <p>표 하나로 네 가지를 해요. 상품 여덟 개가 든 표를 써요.</p>
      <ul className="lb-four" aria-label="표에 줄을 넣고, 골라 보고, 고치고, 지우는 네 문장">
        {FOUR.map(([name, sql], k) => <li key={sql}><MiniTable k={k} /><b>{name}</b><code>{sql}</code></li>)}
      </ul>

      <h2 id="필요한-줄만-고르기">필요한 줄만 고르기</h2>
      <p><Inline>{"`WHERE` 뒤에 조건을 쓰면 맞는 줄만 나와요."}</Inline></p>
      <Sql code={"SELECT name, price FROM product\nWHERE price >= 50000;"} />
      <div className="lb-table">
        <table>
          <caption className="sr-only">product 표. 가격이 50000 이상인 줄에 색이 칠해져 있어요.</caption>
          <thead><tr>{["id", "name", "category", "price"].map((h) => <th key={h} scope="col">{h}</th>)}</tr></thead>
          <tbody>
            {PRODUCTS.map((r) => <tr key={r[0]} className={r[3] >= 50000 ? "on" : undefined}>{r.map((v, i) => <td key={i}>{v}</td>)}</tr>)}
          </tbody>
        </table>
      </div>

      <h2 id="고치기-전에-먼저-보기">고치기 전에 먼저 보기</h2>
      <p><Inline>{"`WHERE`를 빼면 모든 줄이 바뀌어요. 되돌리는 명령도 없어요."}</Inline></p>
      <div className="lb-hits">
        <Rows hit={[4]} label="WHERE id = 4" on="ok"><Check aria-hidden="true" /></Rows>
        <Rows hit={PRODUCTS.map((r) => r[0])} label="WHERE 없이" on="no"><X aria-hidden="true" /></Rows>
      </div>
      <Sql code={"SELECT * FROM product WHERE id = 4;\nUPDATE product SET price = 17900 WHERE id = 4;"} out="UPDATE 1" />
    </>
  );
}
