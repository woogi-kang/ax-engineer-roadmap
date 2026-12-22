// React 장면의 오른쪽 그림이에요. 화면, 지금 함수 안의 값, 쌓인 요청, 불린 함수 네 칸 중 장면이 고른 것만 그려요.
// 값은 모두 실제 React를 돌려 기록한 것(content/experiments/recorded)이고, 앞 단계와 달라진 칸만 칠해요.
import { josa, type Comp, type ReactFrame, type ReactPanel, type ScreenItem } from "@/lib/react-scene";

type Row = { id: number; kind: "text" | "input" | "button"; text: string; buttons: string[] };

/** 글자 옆에 붙은 버튼은 한 줄로 모아요. */
function rowsOf(items: ScreenItem[]): Row[] {
  const rows: Row[] = [];
  for (const it of items) {
    if (it.kind === "button" && rows.at(-1)?.kind === "text") rows.at(-1)!.buttons.push(it.text);
    else rows.push({ ...it, buttons: [] });
  }
  return rows;
}

/** 앞 단계에 있다가 사라진 것을 원래 자리에 끼워요. */
function withGone<T extends { id: number }>(now: T[], before: T[]): { item: T; gone: boolean }[] {
  const stay = new Set(now.map((x) => x.id));
  const out: { item: T; gone: boolean }[] = [];
  let k = 0;
  const flush = (until: number) => {
    for (; k < until; k++) if (!stay.has(before[k].id)) out.push({ item: before[k], gone: true });
  };
  for (const item of now) {
    const at = before.findIndex((x) => x.id === item.id);
    if (at >= 0) { flush(at); k = Math.max(k, at + 1); }
    out.push({ item, gone: false });
  }
  flush(before.length);
  return out;
}

function Screen({ now, prev }: { now: ReactFrame; prev?: ReactFrame }) {
  const old = prev ? rowsOf(prev.screen) : [];
  const rows = withGone(rowsOf(now.screen), old);
  const titled = prev !== undefined && prev.title !== now.title;
  return (
    <div className="rx-browser">
      <p className={"rx-tab" + (titled ? " chg" : "")}><span className="sr-only">탭 제목 </span>{now.title}{titled && <small className="sr-only"> (바뀜)</small>}</p>
      <ul className="rx-page">
        {rows.map(({ item, gone }) => {
          const was = old.find((x) => x.id === item.id);
          const cls = gone ? "gone" : prev && !was ? "new" : was && was.text !== item.text ? "chg" : "";
          return (
            <li key={item.id} className={cls}>
              {item.kind === "input" ? (
                <span className="rx-input"><span className="sr-only">검색창 </span>{item.text || <i>빈칸</i>}</span>
              ) : item.kind === "button" ? (
                <span className="rx-btn">{item.text}</span>
              ) : (
                <>
                  <span className="rx-text">{item.text}</span>
                  {!gone && item.buttons.map((b) => <span className="rx-btn" key={b}>{b}</span>)}
                </>
              )}
              {cls === "new" && <em>새로 생김</em>}
              {gone && <em>사라짐</em>}
              {cls === "chg" && <small className="sr-only"> (바뀜)</small>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function Vars({ now, prev }: { now: ReactFrame; prev?: ReactFrame }) {
  const before = new Map(prev?.vars ?? []);
  return (
    <table className="tt-vars">
      <thead className="sr-only"><tr><th scope="col">이름</th><th scope="col">값</th></tr></thead>
      <tbody>
        {now.vars.map(([name, value]) => {
          const changed = prev !== undefined && before.get(name) !== value;
          return (
            <tr key={name} className={changed ? "chg" : ""}>
              <th scope="row"><code>{name}</code></th>
              <td>
                <code>{value}</code>
                {changed && before.has(name) && <small> 이전 <del>{before.get(name)}</del></small>}
              </td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

function Queue({ now, prev }: { now: ReactFrame; prev?: ReactFrame }) {
  if (!now.queue.length) return <p className="tt-empty">아직 없어요.</p>;
  return (
    <ol className="rx-queue">
      {now.queue.map((q, i) => {
        const was = prev?.queue[i];
        const changed = !was || was.to !== q.to;
        return (
          <li key={i} className={changed ? "chg" : ""}>
            <code>{q.code}</code>
            <span className="rx-ask">
              {q.to !== undefined ? <><b>{q.from}</b> → <b>{q.to}</b></> : q.value !== undefined ? <><b>{q.value}</b>{josa(q.value, "으로", "로")} 바꿔 주세요</> : <>앞 값을 받아 계산해 주세요</>}
            </span>
          </li>
        );
      })}
    </ol>
  );
}

function Comps({ now, prev }: { now: ReactFrame; prev?: ReactFrame }) {
  const old = prev?.comps ?? [];
  const known = new Set(old.map((c) => c.id));
  const state = (c: Comp) => c.state.map(([n, v]) => `${n} ${v}`).join(", ");
  return (
    <ul className="rx-comps">
      {withGone(now.comps, old).map(({ item: c, gone }) => {
        const fresh = prev !== undefined && !gone && !known.has(c.id);
        const called = prev !== undefined && !gone && !fresh && c.times > 0;
        return (
          <li key={c.id} className={gone ? "gone" : fresh ? "new" : called ? "chg" : ""} data-depth={Math.min(c.depth, 2)}>
            <code className="rx-name">{c.name}</code>
            <code className="rx-state">{state(c)}</code>
            {called && <em>다시 불림 {c.times}번</em>}
            {fresh && <em>새로 생김</em>}
            {gone && <em>사라짐</em>}
          </li>
        );
      })}
    </ul>
  );
}

const CAPTION: Record<ReactPanel, string> = { screen: "화면", vars: "지금 함수 안의 값", queue: "React에 쌓인 요청", comps: "불린 함수와 React가 기억한 값" };
const VIEW = { screen: Screen, vars: Vars, queue: Queue, comps: Comps };

export default function ReactView({ now, prev, panels }: { now: ReactFrame; prev?: ReactFrame; panels: ReactPanel[] }) {
  return (
    <div className="tt-pic rx-pic">
      {panels.map((p) => {
        const View = VIEW[p];
        return (
          <figure key={p}>
            <figcaption>{CAPTION[p]}</figcaption>
            <View now={now} prev={prev} />
          </figure>
        );
      })}
    </div>
  );
}
