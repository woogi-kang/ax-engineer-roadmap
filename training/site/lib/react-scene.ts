// React 장면의 형식과 글 채우기예요. 화면(components/experiments)과 검사(scripts/check-try.mjs), 기록(scripts/react-tape.mjs)이 같이 써요.
// 장면 파일에는 코드, 바꿔 볼 조건, 단계 설명, 질문만 적어요. 화면에 보이는 값은 전부 실제 React를 돌려 기록한 것이에요
// (content/experiments/recorded/<폴더>.json, `node scripts/record-react.mjs <폴더>`로 만들어요).

/** 조건마다 글이 다르면 { by: "조건 id", "고른 값 id": "글" }로 적어요. {qty}처럼 적으면 그 단계에 기록된 값이 들어가요. */
export type SceneText = string | ({ by: string } & Record<string, string>);
/** click은 버튼 글자, in은 그 카드에 보이는 글자예요. 입력창이 둘 이상이면 type의 in에 placeholder를 적어요. wait는 시계를 보낼 밀리초예요. */
export type Action = { click: string; in?: string } | { type: string; in?: string } | { wait: number };
export type Knob = { id: string; label: string; options: { id: string; label: string; code?: string }[] };
export type ReactPanel = "screen" | "vars" | "queue" | "comps";
export type ReactStep = {
  /** 이 조건에서만 나오는 단계예요. { "조건 id": "고른 값 id" } */
  only?: Record<string, string>;
  /** 이 단계에서 하는 조작. 없으면 앞 조작이 이어지는 중이에요. */
  do?: SceneActions;
  /** 어느 순간인지: 줄 번호(그 줄을 실행한 직후), "event"(누른 직후), "commit"(화면을 고친 직후, effect 전), "end"(다 끝난 뒤) */
  at: number | "event" | "commit" | "end";
  /** 강조할 줄. 없으면 at의 줄 번호를 써요. 조건마다 다르면 { by: "조건 id", "고른 값 id": 줄 번호 }로 적어요. */
  line?: number | ({ by: string } & Record<string, number | string>);
  label: SceneText;
  note: SceneText;
};
export type SceneActions = Action[] | ({ by: string } & Record<string, Action[] | string>);
/** 정답을 기록과 맞춰 볼 자리. 하나 이상 적고, 적은 것이 모두 맞아야 해요. */
export type ReactExpect = {
  /** 화면에 있는 글자 줄, 탭 제목, 이 단계에 찍힌 Console 줄. 정답만 그 안에 들어 있고 다른 보기는 없어야 해요. */
  screen?: string;
  title?: string;
  log?: string;
  /** 보기마다 "이 보기가 맞다면 이렇게 보여요"를 적어요. 정답에 적은 것만 기록과 같아야 해요. 적을 수 없는 보기는 null로 둬요. */
  rows?: Record<string, string[] | null>;
  /** 이 단계에서 불린 함수. "MenuCard 모카"처럼 name을 붙여요. */
  calls?: Record<string, string[] | null>;
};
type Ask = { ask: string; options: string[]; answer: string; why: string; expect: ReactExpect };
/** after는 이 조건에서만 묻는 단계가 다를 때 적어요. */
export type ReactCase = Ask & { set: Record<string, string>; after?: number; again?: Ask };
export type ReactData = {
  scene: "react";
  slide: number;
  /** 장면이 여럿일 때 고르는 단추에 쓰는 이름 */
  name?: string;
  title: string;
  why: string;
  intro: string;
  file: string;
  /** 화면에 보이는 코드이자 실제로 실행하는 코드. %조건id%는 고른 값의 code로 바뀌어요. */
  code: string[];
  /** 화면에는 안 보이는 준비 코드(메뉴 데이터 같은 것) */
  setup?: string[];
  /** 처음 그릴 컴포넌트 */
  mount: string;
  /** 가짜 서버의 답. 주소마다 { json, status, wait, fail }을 적어요. */
  fetch?: Record<string, { json?: unknown; status?: number; wait?: number; fail?: boolean }>;
  /** localStorage에 미리 들어 있는 값 */
  storage?: Record<string, string>;
  /** "지금 함수 안의 값"에 보일 이름. 모두 한 함수 안에 있고, 그 컴포넌트가 화면에 하나여야 해요. */
  read?: string[];
  view: ReactPanel[];
  /** 장면과 내 화면이 다르게 보일 수 있는 까닭(StrictMode 같은 것) */
  foot?: string;
  knobs: Knob[];
  steps: ReactStep[];
  predict: { after: number };
  /** "한 번 더"에서 답을 고르면 붙는 마지막 단계. 질문은 조건마다 cases[].again에 적어요. */
  again?: ReactStep;
  cases: ReactCase[];
};

export type Request = { code: string; value?: string; from?: string; to?: string };
export type Comp = { id: number; name: string; depth: number; times: number; state: [string, string][] };
/** hint는 빈 입력창에 보이는 placeholder예요. */
export type ScreenItem = { id: number; kind: "text" | "input" | "button"; text: string; hint?: string };
export type ReactFrame = { vars: [string, string][]; queue: Request[]; comps: Comp[]; screen: ScreenItem[]; title: string; log: string[] };
/** 조건 키 → 단계별 기록. 0번은 처음 그린 화면이에요. */
export type Recorded = Record<string, ReactFrame[]>;

export const caseKey = (data: ReactData, set: Record<string, string>) => data.knobs.map((k) => set[k.id]).join("|");

/** 고른 조건을 넣은 코드 줄 */
export function codeOf(data: ReactData, set: Record<string, string>): string[] {
  return data.code.map((l) =>
    l.replace(/%(\w+)%/g, (all, id) => {
      const o = data.knobs.find((k) => k.id === id)?.options.find((x) => x.id === set[id]);
      return o ? (o.code ?? o.label) : all;
    }),
  );
}

/** 고른 조건에서 나오는 단계. again은 따로예요. */
export const stepsOf = (data: ReactData, set: Record<string, string>): ReactStep[] =>
  data.steps.filter((s) => Object.entries(s.only ?? {}).every(([k, v]) => set[k] === v));

export function actionsOf(step: ReactStep, set: Record<string, string>): Action[] {
  if (!step.do) return [];
  return Array.isArray(step.do) ? step.do : ((step.do[set[step.do.by]] as Action[] | undefined) ?? []);
}

/** 강조할 줄 번호. 없으면 0이에요. */
export function lineOf(step: ReactStep, set: Record<string, string>): number {
  if (typeof step.line === "number") return step.line;
  if (step.line) return Number(step.line[set[step.line.by]]);
  return typeof step.at === "number" ? step.at : 0;
}

/** {qty}는 지금 함수 안의 값, {앞.qty}는 앞 단계의 값, {로그}는 이 단계에 찍힌 마지막 Console 줄이에요. */
export function fill(text: SceneText, set: Record<string, string>, now: ReactFrame, prev?: ReactFrame): string {
  const raw = typeof text === "string" ? text : (text[set[text.by]] ?? "");
  const pick = (f: ReactFrame | undefined, name: string) => f?.vars.find(([n]) => n === name)?.[1];
  return raw.replace(/\{([^{}]+)\}/g, (all, key: string) => {
    if (key === "로그") return newLogs(now, prev).at(-1) ?? all;
    return (key.startsWith("앞.") ? pick(prev, key.slice(2)) : pick(now, key)) ?? all;
  });
}

const newLogs = (now: ReactFrame, prev?: ReactFrame) => now.log.slice(prev?.log.length ?? 0);

/** 11잔 안의 1잔, 초코라떼 안의 라떼처럼 다른 낱말의 일부로 들어 있으면 아니에요. */
function has(text: string, word: string): boolean {
  const kin = [/[0-9.,-]/, /[가-힣]/, /[A-Za-z_]/].find((r) => r.test(word[0]));
  const tail = /[0-9]$/.test(word) ? /[0-9.,]/ : /[A-Za-z_]$/.test(word) ? /[A-Za-z_]/ : null; // 한글 뒤에는 조사가 붙을 수 있어요.
  for (let at = text.indexOf(word); at >= 0; at = text.indexOf(word, at + 1)) {
    const [before, after] = [text[at - 1] ?? "", text[at + word.length] ?? ""];
    if (!(before && kin?.test(before)) && !(after && tail?.test(after))) return true;
  }
  return false;
}

/** 기록이 정답을 뒷받침하면 빈 글자, 아니면 까닭을 돌려줘요. */
export function mismatch(q: Pick<ReactCase, "options" | "answer" | "expect">, f: ReactFrame, prev?: ReactFrame): string {
  const e = q.expect ?? {};
  const names = Object.keys(e);
  const odd = names.filter((k) => !["screen", "title", "log", "rows", "calls"].includes(k));
  if (!names.length) return "expect가 비었어요";
  if (odd.length) return `expect에 모르는 이름이 있어요(${odd.join(", ")})`;
  const rows = f.screen.filter((x) => x.kind === "text").map((x) => x.text);
  const lines = { screen: rows, title: [f.title], log: newLogs(f, prev) };
  for (const key of ["screen", "title", "log"] as const) {
    const want = e[key];
    if (want === undefined) continue;
    if (!lines[key].includes(want)) return `${key}에 "${want}"가 없어요(${lines[key].join(" / ") || "비었어요"})`;
    if (!has(want, q.answer)) return `정답 "${q.answer}"이 ${key} "${want}"에 없어요`;
    const also = q.options.find((o) => o !== q.answer && has(want, o) && !has(q.answer, o));
    if (also) return `${key} "${want}"에는 다른 보기 "${also}"도 들어 있어요`;
  }
  const called = f.comps.filter((x) => x.times > 0).map((x) => x.name).sort();
  for (const [key, got] of [["rows", rows], ["calls", called]] as const) {
    const each = e[key];
    if (!each) continue;
    if (JSON.stringify(Object.keys(each).sort()) !== JSON.stringify([...q.options].sort())) return `${key}에는 보기마다 하나씩 적어야 해요`;
    for (const o of [q.answer, ...q.options.filter((x) => x !== q.answer)]) {
      const want = each[o] && (key === "calls" ? [...each[o]].sort() : each[o]);
      const same = JSON.stringify(want) === JSON.stringify(got);
      if (o === q.answer && !same) return `${key}의 정답은 ${want?.join(" / ")}인데 기록은 ${got.join(" / ") || "비었어요"}`;
      if (o !== q.answer && same) return `다른 보기 "${o}"의 ${key}도 기록과 같아요`;
    }
  }
  return "";
}

/** 낱말 끝소리에 맞춰 조사를 골라요. 숫자는 읽는 소리로 봐요(3으로, 4로, 30%예요). 따옴표 같은 기호는 건너뛰어요. */
export function josa(word: string, withEnd: string, without: string): string {
  const said = word.replaceAll("%", "퍼센트").replace(/[^가-힣0-9A-Za-z]+$/u, "");
  const last = said.at(-1) ?? "";
  const ro = without === "로";
  if (/[가-힣]/.test(last)) {
    const end = (last.charCodeAt(0) - 0xac00) % 28;
    return end === 0 || (ro && end === 8) ? without : withEnd;
  }
  if (/(?:[lmn]|one)$/i.test(said)) return ro && /l$/i.test(said) ? without : withEnd; // 영어는 min, None처럼 받침이 확실한 끝만 봐요
  return (ro ? "036" : "013678").includes(last) && last ? withEnd : without;
}
