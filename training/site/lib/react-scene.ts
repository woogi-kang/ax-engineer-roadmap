// React 장면의 형식과 글 채우기예요. 화면(components/experiments)과 검사(scripts/check-try.mjs), 기록(scripts/react-tape.mjs)이 같이 써요.
// 장면 파일에는 코드, 바꿔 볼 조건, 단계 설명, 질문만 적어요. 화면에 보이는 값은 전부 실제 React를 돌려 기록한 것이에요
// (content/experiments/recorded/<폴더>.json, `node scripts/record-react.mjs <폴더>`로 만들어요).

/** 조건마다 글이 다르면 { by: "조건 id", "고른 값 id": "글" }로 적어요. {qty}처럼 적으면 그 단계에 기록된 값이 들어가요. */
export type SceneText = string | ({ by: string } & Record<string, string>);
export type Action = { click: string; in?: string } | { type: string };
export type Knob = { id: string; label: string; options: { id: string; label: string; code?: string }[] };
export type ReactPanel = "screen" | "vars" | "queue" | "comps";
export type ReactStep = {
  /** 이 단계에서 하는 조작. 없으면 앞 조작이 이어지는 중이에요. */
  do?: SceneActions;
  /** 어느 순간인지: 줄 번호(그 줄을 실행한 직후), "event"(누른 직후), "commit"(화면을 고친 직후, effect 전), "end"(다 끝난 뒤) */
  at: number | "event" | "commit" | "end";
  /** 강조할 줄. 없으면 at의 줄 번호를 써요. */
  line?: number;
  label: SceneText;
  note: SceneText;
};
export type SceneActions = Action[] | ({ by: string } & Record<string, Action[] | string>);
/** 정답을 기록과 맞춰 볼 자리. 적은 것이 모두 맞아야 해요. */
export type ReactExpect = {
  /** 화면에 이 글자 줄이 있어요. 정답이 그 안에 들어 있어야 해요. */
  screen?: string;
  /** 화면의 글자 줄이 위에서부터 꼭 이래요. */
  rows?: string[];
  title?: string;
  /** 이 단계에서 불린 함수. "MenuCard 모카"처럼 name을 붙여요. */
  calls?: string[];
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
  /** "지금 함수 안의 값"에 보일 이름 */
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
export type ScreenItem = { id: number; kind: "text" | "input" | "button"; text: string };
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

export function actionsOf(step: ReactStep, set: Record<string, string>): Action[] {
  if (!step.do) return [];
  return Array.isArray(step.do) ? step.do : ((step.do[set[step.do.by]] as Action[] | undefined) ?? []);
}

/** {qty}는 지금 함수 안의 값, {앞.qty}는 앞 단계의 값, {로그}는 마지막 Console 줄이에요. */
export function fill(text: SceneText, set: Record<string, string>, now: ReactFrame, prev?: ReactFrame): string {
  const raw = typeof text === "string" ? text : (text[set[text.by]] ?? "");
  const pick = (f: ReactFrame | undefined, name: string) => f?.vars.find(([n]) => n === name)?.[1];
  return raw.replace(/\{([^{}]+)\}/g, (all, key: string) => {
    if (key === "로그") return now.log.at(-1) ?? all;
    return (key.startsWith("앞.") ? pick(prev, key.slice(2)) : pick(now, key)) ?? all;
  });
}

/** 기록이 정답을 뒷받침하면 빈 글자, 아니면 까닭을 돌려줘요. */
export function mismatch(q: Pick<ReactCase, "options" | "answer" | "expect">, f: ReactFrame): string {
  const e = q.expect;
  if (!Object.keys(e).length) return "expect가 비었어요";
  const rows = f.screen.filter((x) => x.kind === "text").map((x) => x.text);
  const said = (got: string) => (got.includes(q.answer) ? "" : `정답 ${q.answer}이 ${got}에 없어요`);
  if (e.calls) {
    const got = f.comps.filter((x) => x.times > 0).map((x) => x.name);
    if (JSON.stringify([...got].sort()) !== JSON.stringify([...e.calls].sort())) return `불린 함수는 ${got.join(", ") || "없어요"}`;
  }
  if (e.rows && JSON.stringify(rows) !== JSON.stringify(e.rows)) return `화면 글자는 ${rows.join(" / ")}`;
  if (e.screen !== undefined) {
    if (!rows.includes(e.screen)) return `화면에 ${e.screen}이 없어요(${rows.join(" / ")})`;
    if (said(e.screen)) return said(e.screen);
  }
  if (e.title !== undefined) {
    if (f.title !== e.title) return `탭 제목은 ${f.title}`;
    if (said(e.title)) return said(e.title);
  }
  return "";
}

/** 낱말 끝소리에 맞춰 조사를 골라요. 숫자는 읽는 소리로 봐요(3으로, 4로). 따옴표 같은 기호는 건너뛰어요. */
export function josa(word: string, withEnd: string, without: string): string {
  const last = word.replace(/[^가-힣0-9A-Za-z]+$/u, "").at(-1) ?? "";
  const ro = without === "로";
  if (/[가-힣]/.test(last)) {
    const end = (last.charCodeAt(0) - 0xac00) % 28;
    return end === 0 || (ro && end === 8) ? without : withEnd;
  }
  return (ro ? "036" : "013678").includes(last) && last ? withEnd : without;
}
