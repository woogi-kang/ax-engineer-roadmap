// Git 장면의 오른쪽 그림이에요. 세 칸(작업 폴더, 대기실, 마지막 커밋), 커밋 줄과 이름표, PR 표를 그려요.
// 앞 화면과 비교해 바뀐 칸, 새 커밋, 옮겨 간 이름표만 칠해요.
import { labels, reachable, topo, type Files, type GitState } from "@/lib/git-sim";

export type GitPanel = "areas" | "graph" | "prs";

const AREAS: { key: "work" | "index" | "head"; name: string }[] = [
  { key: "work", name: "작업 폴더" },
  { key: "index", name: "대기실" },
  { key: "head", name: "마지막 커밋" },
];

function areaFiles(s: GitState, key: "work" | "index" | "head"): Files {
  if (key === "work") return s.work;
  if (key === "index") return s.index;
  const tip = s.branches[s.head];
  return tip ? s.commits[tip].files : {};
}

function Areas({ now, prev }: { now: GitState; prev?: GitState }) {
  const names = [...new Set(AREAS.flatMap((a) => [...Object.keys(areaFiles(now, a.key)), ...(prev ? Object.keys(areaFiles(prev, a.key)) : [])]))].sort();
  const conflict = new Set(now.merging?.files ?? []);
  return (
    <table className="tt-vars gt-areas">
      <caption className="sr-only">파일이 세 자리에 어떤 내용으로 있는지</caption>
      <thead>
        <tr>
          <th scope="col">파일</th>
          {AREAS.map((a) => <th scope="col" key={a.key}>{a.name}</th>)}
        </tr>
      </thead>
      <tbody>
        {names.map((f) => (
          <tr key={f}>
            <th scope="row"><code>{f}</code></th>
            {AREAS.map((a) => {
              const v = areaFiles(now, a.key)[f];
              const was = prev ? areaFiles(prev, a.key)[f] : v;
              const chg = v !== was;
              return (
                <td key={a.key} className={chg ? "chg" : ""}>
                  {v === undefined ? <span className="gt-none">없음</span> : <span className="gt-text">{v}</span>}
                  {a.key === "work" && conflict.has(f) && <small className="gt-bad"> 충돌 표시</small>}
                  {chg && <small className="sr-only"> (바뀜)</small>}
                </td>
              );
            })}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

const KIND = { local: "", tracking: "gt-track", remote: "gt-remote" } as const;

function Graph({ now, prev }: { now: GitState; prev?: GitState }) {
  const all = [...reachable(now)];
  const order = topo(now, all);
  const old = prev ? reachable(prev) : new Set(all);
  const placed = (s: GitState | undefined, h: string) => (s ? labels(s, h).map((l) => l.kind + l.name + (l.head ? "*" : "")) : []);
  return (
    <ol className="gt-graph" aria-label="커밋 기록, 새것부터">
      {order.map((h) => {
        const c = now.commits[h];
        const tags = labels(now, h);
        const before = new Set(placed(prev, h));
        const fresh = !old.has(h);
        return (
          <li key={h} className={fresh ? "new" : ""}>
            <span className="gt-dot" aria-hidden="true" />
            <code className="gt-hash">{h}</code>
            <span className="gt-msg">{c.msg}</span>
            {c.parents.length > 1 && <small className="gt-sub">부모 {c.parents.length}개</small>}
            {fresh && <small className="gt-new">새 커밋</small>}
            {tags.length > 0 && (
              <span className="gt-tags">
                {tags.map((t) => {
                  const moved = !!prev && !before.has(t.kind + t.name + (t.head ? "*" : ""));
                  return (
                    <span key={t.kind + t.name} className={["gt-tag", KIND[t.kind], t.head ? "gt-head" : "", moved ? "chg" : ""].join(" ").trim()}>
                      {t.kind === "remote" ? "GitHub " + t.name : t.head ? "HEAD → " + t.name : t.name}
                    </span>
                  );
                })}
              </span>
            )}
          </li>
        );
      })}
      {now.stash.length > 0 && (
        <li className="gt-stash">
          <span className="gt-dot" aria-hidden="true" />
          <span className="gt-msg">stash에 {now.stash.length}개 보관 중</span>
        </li>
      )}
    </ol>
  );
}

const PR_STATE = { OPEN: "열림", MERGED: "합쳐짐", CLOSED: "닫힘" } as const;

function Prs({ now, prev }: { now: GitState; prev?: GitState }) {
  return (
    <table className="tt-vars gt-prs">
      <caption className="sr-only">GitHub의 PR</caption>
      <thead>
        <tr><th scope="col">PR</th><th scope="col">보내는 쪽 → 받는 쪽</th><th scope="col">상태</th></tr>
      </thead>
      <tbody>
        {now.prs.map((p) => {
          const was = prev?.prs.find((x) => x.n === p.n);
          return (
            <tr key={p.n} className={was && was.state !== p.state ? "chg" : ""}>
              <th scope="row">#{p.n} {p.title}</th>
              <td><code>{p.head}</code> → <code>{p.base}</code></td>
              <td>{PR_STATE[p.state ?? "OPEN"]}</td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}

export default function GitView({ now, prev, panels }: { now: GitState; prev?: GitState; panels: GitPanel[] }) {
  return (
    <figure className="tt-pic gt-pic" aria-label="Git 그림">
      {panels.includes("areas") && (
        <>
          <figcaption>파일이 있는 세 자리</figcaption>
          <Areas now={now} prev={prev} />
        </>
      )}
      {panels.includes("graph") && (
        <>
          <p className="gt-cap">커밋과 이름표{now.remote ? " (GitHub 것도 함께)" : ""}</p>
          <Graph now={now} prev={prev} />
        </>
      )}
      {panels.includes("prs") && now.prs.length > 0 && (
        <>
          <p className="gt-cap">GitHub의 PR</p>
          <Prs now={now} prev={prev} />
        </>
      )}
    </figure>
  );
}
