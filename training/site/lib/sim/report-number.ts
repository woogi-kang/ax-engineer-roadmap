// "30분이 3분이 됐다는 보고서" 시뮬레이션(/ax/sim/report-number/)의 자료와 판정 규칙이에요.
// 화면과 테스트(scripts/sim-report-number.test.mjs)가 같은 함수를 써요. 기관, 공급사, 숫자, 각주는 모두 지어낸 것이에요.

// ───────── 숫자가 들고 있는 사실 ─────────
export type Kind = "forecast" | "trial" | "audience" | "click" | "measured";
export const KINDS: Record<Kind, string> = { forecast: "전망", trial: "시험", audience: "이용 대상", click: "누른 횟수", measured: "실제 측정" };
export type By = "vendor" | "org";
/** 숫자에 빠져 있는 것. 문장에는 한계로 적고, 마지막에는 다음에 잴 것이 돼요. */
export type Gap = "review" | "baseline" | "finish";
export const GAPS: Record<Gap, string> = { review: "검수 시간", baseline: "도입 전 기준값", finish: "끝까지 마친 비율" };

export type Fact = {
  /** 숫자의 성격. 각주를 봐도 알 수 없으면 null */
  kind: Kind | null;
  /** 표본의 크기와 단위 */
  n: number | null;
  unit: string;
  /** 잰 기간(일) */
  days: number | null;
  by: By;
  /** 아래 셋은 각주에 적혀 있을 때만 넣어요 */
  review?: "in" | "out";
  baseline?: "yes" | "guess";
  finish?: "no";
};

export function gapsOf(f: Fact): Gap[] {
  return [f.review === "out" && "review", f.baseline === "guess" && "baseline", f.finish === "no" && "finish"].filter((g): g is Gap => g !== false);
}

// ───────── 문장 조각 ─────────
export type Slot = "when" | "where" | "what" | "how" | "limits";
export const SLOTS: Record<Slot, { name: string; ask: string }> = {
  when: { name: "언제", ask: "언제 나온 숫자라고 적을까요?" },
  where: { name: "표본", ask: "누구에게서, 몇 건에서 나왔다고 적을까요?" },
  what: { name: "무엇을", ask: "무슨 일이 있었다고 적을까요?" },
  how: { name: "낸 곳", ask: "누가 낸 숫자라고 적을까요?" },
  limits: { name: "한계", ask: "어떤 한계를 적을까요? 여러 개를 골라도 돼요." },
};
export const slotKeys = Object.keys(SLOTS) as Slot[];
const BY_TEXT: Record<By, string> = { vendor: "공급사가 낸 숫자다.", org: "공단이 직접 낸 숫자다." };
const LIMIT_TEXT: Record<Gap, string> = {
  review: "사람이 검수한 시간은 빠져 있다.",
  baseline: "도입 전 값은 재지 않고 어림한 것이다.",
  finish: "실제로 끝까지 마친 사람은 세지 않았다.",
};
const gapKeys = Object.keys(GAPS) as Gap[];

/** 글과 그 글이 주장하는 크기(기간은 일, 표본은 개수) */
type Piece = [text: string, amount: number];
/** when, where는 조각 번호예요. null이면 문장에 적지 않은 거예요. */
export type Picks = { when: number | null; where: number | null; what: Kind; how: By | null; limits: Gap[] };
export type Item = {
  id: string; name: string; foot: string; note: string; fact: Fact;
  when: Piece[]; where: Piece[]; what: Partial<Record<Kind, string>>;
  /** 처음 들고 온 문장 */
  draft: Picks;
};
export type Row = Item & { big: string; clue: string };

/** 화면에서 고를 수 있는 조각. 화면과 테스트가 이 목록만 써요. */
export function choices(item: Item, slot: Slot): Record<string, string> {
  if (slot === "what") return item.what as Record<string, string>;
  if (slot === "limits") return LIMIT_TEXT;
  if (slot === "how") return { ...BY_TEXT, none: "적지 않음" };
  return { ...Object.fromEntries(item[slot].map(([text], i) => [String(i), text])), none: "적지 않음" };
}
export function chosen(p: Picks, slot: Slot): string[] {
  return slot === "limits" ? p.limits : [String(p[slot] ?? "none")];
}
export function change(p: Picks, slot: Slot, key: string): Picks {
  if (slot === "what") return { ...p, what: key as Kind };
  if (slot === "how") return { ...p, how: key === "none" ? null : (key as By) };
  if (slot === "limits") return { ...p, limits: gapKeys.filter((g) => (g === key) !== p.limits.includes(g)) };
  return { ...p, [slot]: key === "none" ? null : Number(key) };
}
/** 고른 조각의 글. 적지 않았으면 null */
export function pieceText(item: Item, p: Picks, slot: Slot): string | null {
  if (slot === "limits") return p.limits.map((g) => LIMIT_TEXT[g]).join(" ") || null;
  const key = chosen(p, slot)[0];
  return key === "none" ? null : choices(item, slot)[key];
}
export const sentence = (item: Item, p: Picks) => slotKeys.map((s) => pieceText(item, p, s)).filter(Boolean).join(" ");

// ───────── 판정 ─────────
/** 문장이 주장하는 것. 적지 않은 것은 null이에요. */
export type Claim = { days: number | null; n: number | null; kind: Kind; by: By | null; limits: Gap[] };
export const claimOf = (item: Item, p: Picks): Claim => ({
  days: p.when === null ? null : item.when[p.when][1],
  n: p.where === null ? null : item.where[p.where][1],
  kind: p.what, by: p.how, limits: p.limits,
});

export type State = "strong" | "fit" | "missing";
export const STATES: Record<State, string> = { missing: "필요한 말이 빠짐", fit: "자료와 맞음", strong: "자료보다 센 말" };
export type Check = { slot: Slot; state: State; why: string };
export type Judgement = { state: State; critical: boolean; checks: Check[] };

/** 숫자가 보여 주는 힘. 높을수록 실제로 일어난 일에 가까워요. */
const POWER: Record<Kind, number> = { forecast: 0, audience: 0, click: 1, trial: 1, measured: 2 };
const AS_RESULT: Record<Exclude<Kind, "measured">, string> = {
  forecast: "아직 해 보지 않은 전망인데 이미 이룬 일처럼 말했어요.",
  trial: "시험에서 나온 값인데 평소 업무의 성과처럼 말했어요.",
  audience: "쓸 수 있는 사람의 수인데 실제로 쓴 사람처럼 말했어요.",
  click: "버튼을 누른 비율인데 끝까지 마친 것처럼 말했어요.",
};

function checkAmount(slot: "when" | "where", said: number | null, data: number | null, unit: string): Check {
  const name = slot === "when" ? "기간" : "표본";
  const show = (n: number | null) => `${n?.toLocaleString("ko-KR")}${unit}`;
  if (said === data) return { slot, state: "fit", why: `${name}이 각주와 같아요.` };
  if (data === null) return { slot, state: "strong", why: `각주에 ${name}이 없는데 문장에는 있어요.` };
  if (said !== null && said > data) return { slot, state: "strong", why: `${name}이 ${show(data)}인데 ${show(said)}까지 넓혀 말했어요.` };
  return { slot, state: "missing", why: `각주에 적힌 ${name}(${show(data)})이 문장에 없어요.` };
}

function checkKind(said: Kind, data: Kind | null): Check {
  const slot = "what" as const;
  if (data === null) return { slot, state: "strong", why: "무엇을 잰 숫자인지 각주에 없어요. 어떤 말로 고쳐도 댈 근거가 없어요." };
  if (said === data) return { slot, state: "fit", why: "숫자의 성격이 각주와 같아요." };
  if (said === "measured") return { slot, state: "strong", why: AS_RESULT[data as Exclude<Kind, "measured">] };
  return POWER[said] >= POWER[data]
    ? { slot, state: "strong", why: `각주는 ${KINDS[data]} 숫자인데 ${KINDS[said]} 숫자처럼 말했어요.` }
    : { slot, state: "missing", why: `각주는 ${KINDS[data]} 숫자인데 ${KINDS[said]} 숫자처럼 낮춰 말했어요. 무엇을 쟀는지가 빠졌어요.` };
}

function checkBy(said: By | null, data: By): Check {
  const slot = "how" as const;
  if (said === data) return { slot, state: "fit", why: "숫자를 낸 곳이 각주와 같아요." };
  if (said === null) return { slot, state: "missing", why: "누가 낸 숫자인지 빠졌어요." };
  return said === "org"
    ? { slot, state: "strong", why: "공급사가 낸 숫자인데 공단이 직접 냈다고 했어요." }
    : { slot, state: "missing", why: "공단이 직접 낸 숫자인데 그 말이 빠졌어요." };
}

function checkLimits(said: Gap[], data: Gap[]): Check {
  const slot = "limits" as const;
  const names = (gs: Gap[]) => gs.map((g) => GAPS[g]).join(", ");
  const extra = said.filter((g) => !data.includes(g));
  const left = data.filter((g) => !said.includes(g));
  if (extra.length) return { slot, state: "strong", why: `각주에 없는 한계까지 적었어요(${names(extra)}).` };
  if (left.length) return { slot, state: "missing", why: `각주에 적힌 한계가 문장에 없어요(${names(left)}).` };
  return { slot, state: "fit", why: data.length ? "각주에 적힌 한계를 옮겼어요." : "각주에 적힌 한계가 없어요." };
}

/** 문장이 주장하는 것을 숫자가 들고 있는 사실과 하나씩 견줘요. */
export function judge(f: Fact, c: Claim): Judgement {
  const checks = [
    checkAmount("when", c.days, f.days, "일"),
    checkAmount("where", c.n, f.n, f.unit),
    checkKind(c.kind, f.kind),
    checkBy(c.by, f.by),
    checkLimits(c.limits, gapsOf(f)),
  ];
  const has = (s: State) => checks.some((x) => x.state === s);
  return {
    state: has("strong") ? "strong" : has("missing") ? "missing" : "fit",
    critical: c.kind === "measured" && (f.kind === "forecast" || f.kind === "trial"),
    checks,
  };
}
export const judgeItem = (item: Item, p: Picks) => judge(item.fact, claimOf(item, p));

/** 화면에서 고를 수 있는 조각을 모두 맞춰 보고 자료와 맞는 문장을 찾아요. 없으면 null이에요. */
export function solve(item: Item): Picks | null {
  let found: Picks[] = [item.draft];
  for (const slot of slotKeys) {
    const keys = Object.keys(choices(item, slot));
    found = slot === "limits"
      ? found.flatMap((p) => keys.reduce<Picks[]>((all, k) => [...all, ...all.map((q) => change(q, slot, k))], [{ ...p, limits: [] }]))
      : found.flatMap((p) => keys.map((k) => change(p, slot, k)));
    // 이 조각이 이미 어긋난 문장은 더 맞춰 보지 않아요.
    found = found.filter((p) => judgeItem(item, p).checks.find((c) => c.slot === slot)!.state === "fit");
  }
  return found[0] ?? null;
}

// ───────── 1~3. 공급사가 준 성과표 ─────────
/** 보고서 첫 쪽에 실을 수 있는 숫자의 개수 */
export const PAGE_SIZE = 3;
export const TABLE: Row[] = [
  {
    id: "a", name: "환급 서류 확인", big: "30분 → 3분", clue: "시연",
    foot: "’26.5. 시연 10건 평균(2일). 결과 확인 소요 별도. 당사 측정.",
    note: "시연에서 10건만 해 본 값이에요. 사람이 결과를 확인한 시간도 빠졌어요.",
    fact: { kind: "trial", n: 10, unit: "건", days: 2, by: "vendor", review: "out" },
    when: [["2026년 한 해 동안", 365], ["2026년 5월 이틀 동안", 2]],
    where: [["환급 서류 8,200건에서", 8200], ["환급 서류 10건에서", 10]],
    what: { measured: "확인 시간이 30분에서 3분으로 줄었다.", forecast: "확인 시간이 30분에서 3분으로 줄 것으로 내다봤다.", trial: "시험해 보니 30분 걸리던 확인이 3분 걸렸다." },
    draft: { when: 0, where: 0, what: "measured", how: null, limits: [] },
  },
  {
    id: "b", name: "증명서 발급 도우미", big: "312만 명", clue: "이용 가능",
    foot: "서비스 이용 가능 가입자 수(’26.9.30. 기준). 실이용자 미집계. 귀 공단 통계 인용.",
    note: "쓸 수 있는 사람의 수예요. 몇 명이 썼는지는 아직 세지 않았어요.",
    fact: { kind: "audience", n: 3120000, unit: "명", days: 1, by: "org", finish: "no" },
    when: [["2026년 9월 30일 기준으로", 1], ["2026년 한 해 동안", 365]],
    where: [["가입자 312만 명이", 3120000], ["가입자와 가족 540만 명이", 5400000]],
    what: { audience: "증명서 발급 도우미를 쓸 수 있다.", measured: "증명서 발급 도우미를 썼다.", click: "증명서 발급 도우미를 눌렀다." },
    draft: { when: 1, where: 0, what: "measured", how: null, limits: [] },
  },
  {
    id: "c", name: "문의 답변 초안", big: "41% 단축", clue: "기대치",
    foot: "지사 담당자 214명 응답 기준 기대치(’26.3., 5일). 당사 설문.",
    note: "담당자가 그만큼 줄 것 같다고 답한 값이에요. 실제로 잰 시간은 없어요.",
    fact: { kind: "forecast", n: 214, unit: "명", days: 5, by: "vendor" },
    when: [["2026년 상반기 동안", 181], ["2026년 3월 닷새 동안", 5]],
    where: [["지사 담당자 214명이", 214], ["공단 직원 3,100명이", 3100]],
    what: { trial: "시험 삼아 답변 초안을 써 보고 시간을 41% 줄였다.", measured: "답변 초안 쓰는 시간을 41% 줄였다.", forecast: "답변 초안 쓰는 시간이 41% 줄 것으로 기대했다." },
    draft: { when: 0, where: 1, what: "measured", how: null, limits: [] },
  },
  {
    id: "d", name: "사내 규정 찾기", big: "9분 → 20초", clue: "당사 구축 환경",
    foot: "당사 구축 환경, 질의 50개(’26.4., 1일). 종전 9분은 담당자 면담 추정치. 당사 측정.",
    note: "공급사가 따로 만든 환경에서 해 본 값이에요. 종전 9분도 재지 않고 물어본 숫자예요.",
    fact: { kind: "trial", n: 50, unit: "개", days: 1, by: "vendor", baseline: "guess" },
    when: [["2026년 4월 하루 동안", 1], ["2026년 2분기 동안", 91]],
    where: [["사내 규정 질문 2만 개에서", 20000], ["사내 규정 질문 50개에서", 50]],
    what: { measured: "답을 찾는 시간이 9분에서 20초로 줄었다.", trial: "시험해 보니 9분 걸리던 일이 20초 걸렸다.", forecast: "답을 찾는 시간이 9분에서 20초로 줄 것으로 내다봤다." },
    draft: { when: 1, where: 0, what: "measured", how: null, limits: [] },
  },
  {
    id: "e", name: "상담 뒤 기록 정리", big: "7분 → 3분", clue: "실업무",
    foot: "시범 지사 2곳 실업무(’26.6.~8., 92일). 초안 생성까지이며 상담사 수정 미포함. 종전값은 ’26.5. 업무기록. 귀 공단 집계.",
    note: "시범 지사여도 평소 업무를 하면서 쟀으니 실제 측정이에요. 상담사가 초안을 고친 시간은 빠졌어요.",
    fact: { kind: "measured", n: 2, unit: "곳", days: 92, by: "org", review: "out", baseline: "yes" },
    when: [["2026년 6월부터 석 달 동안", 92], ["2026년 한 해 동안", 365]],
    where: [["지사 41곳에서", 41], ["지사 2곳에서", 2]],
    what: { forecast: "상담 기록을 정리하는 시간이 7분에서 3분으로 줄 것으로 내다봤다.", measured: "상담 기록을 정리하는 시간이 7분에서 3분으로 줄었다.", trial: "시험해 보니 7분 걸리던 상담 기록 정리가 3분 걸렸다." },
    draft: { when: 1, where: 0, what: "measured", how: null, limits: [] },
  },
  {
    id: "f", name: "지사 방문 예약", big: "63%", clue: "누름 비율",
    foot: "안내 화면 노출 48,000회 대비 ‘예약하기’ 누름 비율(’26.8., 31일). 이후 단계 미집계. 당사 집계.",
    note: "버튼을 누른 순간까지만 셌어요. 예약을 마친 비율은 이보다 낮을 수 있어요.",
    fact: { kind: "click", n: 48000, unit: "번", days: 31, by: "vendor", finish: "no" },
    when: [["2026년 한 해 동안", 365], ["2026년 8월 한 달 동안", 31]],
    where: [["안내 화면이 뜬 4만 8천 번 가운데", 48000], ["안내 화면이 뜬 21만 번 가운데", 210000]],
    what: { measured: "63%가 방문 예약을 마쳤다.", audience: "63%가 방문 예약을 할 수 있었다.", click: "63%에서 ‘예약하기’를 눌렀다." },
    draft: { when: 0, where: 1, what: "measured", how: null, limits: [] },
  },
  {
    id: "g", name: "하루 우편물 분류", big: "500건 → 1,260건", clue: "실적",
    foot: "본부 우편실 1곳 실적(’26.7., 20일), 분류 확인 포함. 종전 500건은 담당자 구술. 귀 공단 집계.",
    note: "평소 업무에서 확인까지 마친 값이에요. 도입 전에는 세어 두지 않아서 얼마나 늘었는지는 어림이에요.",
    fact: { kind: "measured", n: 1, unit: "곳", days: 20, by: "org", review: "in", baseline: "guess" },
    when: [["2026년 7월 중 스무 날 동안", 20], ["2026년 하반기 동안", 184]],
    where: [["본부 우편실 1곳에서", 1], ["본부와 지사 42곳에서", 42]],
    what: { trial: "시험해 보니 하루에 500건 나누던 우편물을 1,260건 나눴다.", measured: "하루에 나누는 우편물이 500건에서 1,260건으로 늘었다.", forecast: "하루에 나누는 우편물이 500건에서 1,260건으로 늘 것으로 내다봤다." },
    draft: { when: 1, where: 1, what: "measured", how: null, limits: [] },
  },
  {
    id: "h", name: "환급 안내문 발송 준비", big: "52분 → 31분", clue: "업무기록 대비",
    foot: "전 지사 41곳(’26.1.~6., 181일), 발송 전 확인·수정 포함. ’25년 같은 기간 업무기록 대비. 귀 공단 집계.",
    note: "덜 근사해 보이지만 모든 지사에서 여섯 달 동안 쟀어요. 사람이 고친 시간과 견줄 기준값도 있어요.",
    fact: { kind: "measured", n: 41, unit: "곳", days: 181, by: "org", review: "in", baseline: "yes" },
    when: [["2026년 한 해 동안", 365], ["2026년 상반기 동안", 181]],
    where: [["본부와 지사 42곳에서", 42], ["지사 41곳에서", 41]],
    what: { measured: "환급 안내문을 준비하는 시간이 52분에서 31분으로 줄었다.", trial: "시험해 보니 52분 걸리던 환급 안내문 준비가 31분 걸렸다.", forecast: "환급 안내문을 준비하는 시간이 52분에서 31분으로 줄 것으로 내다봤다." },
    draft: { when: 0, where: 1, what: "measured", how: null, limits: [] },
  },
];
export const rowOf = (id: string) => TABLE.find((r) => r.id === id)!;

const KIND_TEST: Record<Kind, string> = {
  forecast: "전망이라면 아직 해 보지 않은 일이어야 해요.",
  trial: "시험이라면 따로 마련한 조건에서 몇 건만 해 본 값이어야 해요.",
  audience: "이용 대상이라면 쓸 수 있는 사람의 수여야 해요.",
  click: "누른 횟수라면 버튼을 누른 순간까지만 센 값이어야 해요.",
  measured: "실제 측정이라면 평소 업무를 하면서 잰 값이어야 해요.",
};
export function classify(row: Row, guess: Kind): { ok: boolean; why: string } {
  return guess === row.fact.kind
    ? { ok: true, why: row.note }
    : { ok: false, why: `${KIND_TEST[guess]} 각주에서 ‘${row.clue}’ 부분을 다시 보세요.` };
}

/** 각주에서 알아낸 사실을 이름과 값으로 풀어요. */
export function factList(f: Fact): [name: string, value: string][] {
  const list: [string, string | undefined][] = [
    ["표본", `${f.n?.toLocaleString("ko-KR")}${f.unit}`],
    ["기간", `${f.days}일`],
    ["낸 곳", f.by === "vendor" ? "공급사" : "공단"],
    ["사람이 검수한 시간", f.review && { in: "들어 있음", out: "빠짐" }[f.review]],
    ["도입 전 기준값", f.baseline && { yes: "있음", guess: "재지 않고 어림함" }[f.baseline]],
    ["끝까지 마친 사람", f.finish && "세지 않음"],
  ];
  return list.filter((x): x is [string, string] => x[1] !== undefined);
}

/** 고른 숫자가 어떤 성격인지 세요. 예: "시험 2개, 실제 측정 1개" */
export function kindCount(ids: string[]): string {
  return (Object.keys(KINDS) as Kind[])
    .map((k) => [KINDS[k], ids.filter((id) => rowOf(id).fact.kind === k).length] as const)
    .filter(([, n]) => n > 0).map(([name, n]) => `${name} ${n}개`).join(", ");
}

// ───────── 4. 심사위원이 들고 온 문장 ─────────
export const HIDDEN: Item[] = [
  {
    id: "01", name: "출장비 정산",
    foot: "지사 직원 126명 도입 기대 조사(’26.4., 3일). ‘절반 수준 단축’ 응답 다수. 당사 조사.",
    note: "표본, 기간, 낸 곳까지 다 적어서 믿음직해 보여요. 그래도 ‘줄였다’가 붙으면 기대가 성과로 바뀌어요.",
    fact: { kind: "forecast", n: 126, unit: "명", days: 3, by: "vendor" },
    when: [["2026년 4월 사흘 동안", 3], ["2026년 2분기 동안", 91]],
    where: [["지사 직원 126명이", 126], ["공단 직원 3,100명이", 3100]],
    what: { measured: "출장비 정산 시간을 절반으로 줄였다.", trial: "시험 삼아 정산해 보고 시간을 절반으로 줄였다.", forecast: "출장비 정산 시간이 절반으로 줄 것으로 기대했다." },
    draft: { when: 0, where: 0, what: "measured", how: "vendor", limits: [] },
  },
  {
    id: "02", name: "시설 점검표 입력",
    foot: "지사 12곳 실업무(’26.3.~5., 92일), 입력 뒤 확인까지 합산. ’25년 같은 기간 업무기록 대비. 귀 공단 집계.",
    note: "5분 줄어든 작은 숫자예요. 검수 시간이 들어 있고 기준값도 있어서 그대로 실을 수 있어요.",
    fact: { kind: "measured", n: 12, unit: "곳", days: 92, by: "org", review: "in", baseline: "yes" },
    when: [["2026년 한 해 동안", 365], ["2026년 3월부터 석 달 동안", 92]],
    where: [["지사 12곳에서", 12], ["지사 41곳에서", 41]],
    what: { forecast: "시설 점검표를 입력하는 시간이 22분에서 17분으로 줄 것으로 내다봤다.", trial: "시험해 보니 22분 걸리던 시설 점검표 입력이 17분 걸렸다.", measured: "시설 점검표를 입력하는 시간이 22분에서 17분으로 줄었다." },
    draft: { when: 1, where: 0, what: "measured", how: "org", limits: [] },
  },
  {
    id: "03", name: "회의록 쓰기",
    foot: "본부 6개 부서 실업무(’26.5., 31일). 초안 생성 시점까지 계측, 담당자 교정은 별도. 종전값은 ’26.4. 업무기록. 귀 공단 집계.",
    note: "8분은 AI가 초안을 내놓을 때까지예요. 사람이 고친 시간을 더하면 얼마인지 아직 몰라요.",
    fact: { kind: "measured", n: 6, unit: "곳", days: 31, by: "org", review: "out", baseline: "yes" },
    when: [["2026년 5월 한 달 동안", 31], ["2026년 상반기 동안", 181]],
    where: [["본부 부서 14곳에서", 14], ["본부 부서 6곳에서", 6]],
    what: { measured: "회의록 쓰는 시간이 50분에서 8분으로 줄었다.", trial: "시험해 보니 50분 걸리던 회의록이 8분 걸렸다.", forecast: "회의록 쓰는 시간이 50분에서 8분으로 줄 것으로 내다봤다." },
    draft: { when: 0, where: 1, what: "measured", how: "org", limits: [] },
  },
  {
    id: "04", name: "계약서에서 빠진 조항 찾기",
    foot: "기존 계약서 30건으로 재현 시험(’26.6., 2일). 당사 측정.",
    note: "시험 결과도 시험이라고 적으면 실을 수 있어요. 시험이라는 이유로 버리지 않아도 돼요.",
    fact: { kind: "trial", n: 30, unit: "건", days: 2, by: "vendor" },
    when: [["2026년 6월 이틀 동안", 2], ["2026년 하반기 동안", 184]],
    where: [["계약서 1,100건에서", 1100], ["계약서 30건에서", 30]],
    what: { trial: "시험해 보니 빠진 조항 9개 가운데 8개를 찾았다.", forecast: "빠진 조항 9개 가운데 8개를 찾을 것으로 내다봤다.", measured: "계약 업무를 하면서 빠진 조항 9개 가운데 8개를 찾았다." },
    draft: { when: 0, where: 1, what: "trial", how: "vendor", limits: [] },
  },
  {
    id: "05", name: "야간 문의 답변",
    foot: "시범 지사 3곳 실업무(’26.2., 28일), 상담사 재확인 합산. 종전값은 ’26.1. 업무기록. 귀 공단 집계.",
    note: "숫자는 실제로 잰 값이에요. 세 곳에서 잰 값을 모든 지사의 성과로 넓혀 적었어요.",
    fact: { kind: "measured", n: 3, unit: "곳", days: 28, by: "org", review: "in", baseline: "yes" },
    when: [["2026년 2월 4주 동안", 28], ["2026년 상반기 동안", 181]],
    where: [["지사 41곳에서", 41], ["지사 3곳에서", 3]],
    what: { trial: "시험해 보니 6시간 걸리던 야간 문의 답변이 2시간 걸렸다.", measured: "밤에 온 문의에 답하는 시간이 6시간에서 2시간으로 줄었다.", forecast: "밤에 온 문의에 답하는 시간이 6시간에서 2시간으로 줄 것으로 내다봤다." },
    draft: { when: 0, where: 0, what: "measured", how: "org", limits: [] },
  },
  {
    id: "06", name: "교육 영상 요약",
    foot: "요약 기능 권한 부여 인원 2,870명(’26.10.1. 기준). 실이용자 미집계. 귀 공단 통계 인용.",
    note: "권한을 받은 사람과 써 본 사람은 달라요. 둘 가운데 무엇을 셌는지 적어요.",
    fact: { kind: "audience", n: 2870, unit: "명", days: 1, by: "org", finish: "no" },
    when: [["2026년 10월 1일 기준으로", 1], ["2026년 하반기 동안", 184]],
    where: [["직원 2,870명이", 2870], ["직원과 파견 인력 3,600명이", 3600]],
    what: { measured: "교육 영상 요약을 썼다.", click: "교육 영상 요약을 눌렀다.", audience: "교육 영상 요약을 쓸 수 있다." },
    draft: { when: 0, where: 0, what: "measured", how: "org", limits: [] },
  },
  {
    id: "07", name: "업무 효율",
    foot: "당사 기준.",
    note: "무엇을 쟀는지 모르면 고칠 말도 없어요. 공급사에 계산 방법을 물어보고 답이 올 때까지 빼요.",
    fact: { kind: null, n: null, unit: "", days: null, by: "vendor" },
    when: [["2026년 한 해 동안", 365], ["2026년 하반기 동안", 184]],
    where: [["공단 전체에서", 42], ["지사 41곳에서", 41]],
    what: { measured: "업무 효율이 37% 높아졌다.", trial: "시험해 보니 업무 효율이 37% 높았다.", forecast: "업무 효율이 37% 높아질 것으로 내다봤다." },
    draft: { when: 0, where: 0, what: "measured", how: "vendor", limits: [] },
  },
  {
    id: "08", name: "납부 알림",
    foot: "알림 발송 12,000회 대비 ‘자세히 보기’ 누름 비율(’26.7., 14일). 납부 완료 미집계. 당사 집계.",
    note: "누른 비율이라고 밝혔고 세지 않은 것도 적었어요. 이대로 실어도 돼요.",
    fact: { kind: "click", n: 12000, unit: "번", days: 14, by: "vendor", finish: "no" },
    when: [["2026년 하반기 동안", 184], ["2026년 7월 2주 동안", 14]],
    where: [["알림을 보낸 1만 2천 번 가운데", 12000], ["알림을 보낸 9만 번 가운데", 90000]],
    what: { audience: "28%가 납부할 수 있었다.", click: "28%에서 ‘자세히 보기’를 눌렀다.", measured: "28%가 납부를 마쳤다." },
    draft: { when: 1, where: 0, what: "click", how: "vendor", limits: ["finish"] },
  },
  {
    id: "09", name: "사진으로 파손 확인",
    foot: "시연용 사진 40장(’26.8., 3일). 판정 뒤 사람 확인 미포함. 당사 측정.",
    note: "시연이라는 것과 사람이 확인한 시간이 빠졌다는 것, 두 가지를 다 적어야 해요.",
    fact: { kind: "trial", n: 40, unit: "장", days: 3, by: "vendor", review: "out" },
    when: [["2026년 8월 사흘 동안", 3], ["2026년 하반기 동안", 184]],
    where: [["현장 사진 40장에서", 40], ["현장 사진 5,300장에서", 5300]],
    what: { measured: "파손을 확인하는 시간이 12분에서 1분으로 줄었다.", forecast: "파손을 확인하는 시간이 12분에서 1분으로 줄 것으로 내다봤다.", trial: "시험해 보니 12분 걸리던 파손 확인이 1분 걸렸다." },
    draft: { when: 0, where: 0, what: "measured", how: "vendor", limits: [] },
  },
  {
    id: "10", name: "법령 개정 대조",
    foot: "법무팀 1곳 실업무(’26.4.~5., 61일), 팀장 검토 완료까지. 종전 3시간은 팀장 기억에 의함. 귀 공단 집계.",
    note: "1시간은 잰 값이고 3시간은 기억이에요. 도입 전에 재 두지 않으면 얼마나 줄었는지 말하기 어려워요.",
    fact: { kind: "measured", n: 1, unit: "곳", days: 61, by: "org", review: "in", baseline: "guess" },
    when: [["2026년 4월부터 두 달 동안", 61], ["2026년 한 해 동안", 365]],
    where: [["본부 부서 14곳에서", 14], ["법무팀 1곳에서", 1]],
    what: { measured: "법령 개정 내용을 대조하는 시간이 3시간에서 1시간으로 줄었다.", forecast: "법령 개정 내용을 대조하는 시간이 3시간에서 1시간으로 줄 것으로 내다봤다.", trial: "시험해 보니 3시간 걸리던 법령 개정 대조가 1시간 걸렸다." },
    draft: { when: 0, where: 1, what: "measured", how: "org", limits: [] },
  },
  {
    id: "11", name: "주소 변경 안내",
    foot: "화면 노출 35,000회 중 ‘변경하기’ 누름 비율(’26.9., 30일). 처리 완료 미집계. 당사 집계.",
    note: "버튼을 누른 뒤에 그만둔 사람도 46%에 들어 있을 수 있어요. 누른 것과 마친 것을 나눠 적어요.",
    fact: { kind: "click", n: 35000, unit: "번", days: 30, by: "vendor", finish: "no" },
    when: [["2026년 하반기 동안", 184], ["2026년 9월 한 달 동안", 30]],
    where: [["안내 화면이 뜬 3만 5천 번 가운데", 35000], ["안내 화면이 뜬 19만 번 가운데", 190000]],
    what: { click: "46%에서 ‘변경하기’를 눌렀다.", measured: "46%가 주소 변경을 마쳤다.", audience: "46%가 주소를 바꿀 수 있었다." },
    draft: { when: 1, where: 0, what: "measured", how: "vendor", limits: [] },
  },
  {
    id: "12", name: "급여 문의 나누기",
    foot: "급여 문의 640건 실업무(’26.11., 10일), 담당자가 결과 전수 확인. 종전 71%는 ’26.10. 같은 방식으로 계측. 당사 측정.",
    note: "열흘 잰 값을 한 해로 늘렸고, 공급사가 잰 값을 공단이 냈다고 적었어요. 잘 나온 숫자일수록 누가 며칠 쟀는지 봐요.",
    fact: { kind: "measured", n: 640, unit: "건", days: 10, by: "vendor", review: "in", baseline: "yes" },
    when: [["2026년 한 해 동안", 365], ["2026년 11월 열흘 동안", 10]],
    where: [["급여 문의 640건에서", 640], ["급여 문의 1만 1천 건에서", 11000]],
    what: { trial: "시험해 보니 담당 부서를 맞게 찾은 비율이 71%에서 83%로 올랐다.", measured: "담당 부서를 맞게 찾은 비율이 71%에서 83%로 올랐다.", forecast: "담당 부서를 맞게 찾는 비율이 71%에서 83%로 오를 것으로 내다봤다." },
    draft: { when: 0, where: 0, what: "measured", how: "org", limits: [] },
  },
  {
    id: "13", name: "다시 거는 전화",
    foot: "상담사 88명 설문(’26.9., 5일). 예상 감소 폭의 평균. 당사 조사.",
    note: "전망을 전망이라고 적은 문장이에요. 성과보다는 내년 계획을 쓰는 자리에 어울려요.",
    fact: { kind: "forecast", n: 88, unit: "명", days: 5, by: "vendor" },
    when: [["2026년 9월 닷새 동안", 5], ["2026년 하반기 동안", 184]],
    where: [["상담사 200명이", 200], ["상담사 88명이", 88]],
    what: { measured: "다시 거는 전화를 4분의 1 줄였다.", forecast: "다시 거는 전화가 4분의 1 줄 것으로 내다봤다.", trial: "시험 삼아 써 보고 다시 거는 전화를 4분의 1 줄였다." },
    draft: { when: 0, where: 1, what: "forecast", how: "vendor", limits: [] },
  },
  {
    id: "14", name: "아낀 시간",
    foot: "타 기관 수치를 참고한 환산치. 기관명과 산식 비공개. 당사 제공.",
    note: "우리 공단에서 나온 숫자가 아니고 계산 방법도 몰라요. 전망이라고 고쳐도 댈 근거가 없어요.",
    fact: { kind: null, n: null, unit: "", days: null, by: "vendor" },
    when: [["2026년 하반기 동안", 184], ["2026년 한 해 동안", 365]],
    where: [["지사 41곳에서", 41], ["공단 전체에서", 42]],
    what: { forecast: "일하는 시간을 1만 8천 시간 아낄 것으로 내다봤다.", measured: "일하는 시간을 1만 8천 시간 아꼈다.", trial: "시험해 보니 일하는 시간을 1만 8천 시간 아꼈다." },
    draft: { when: 1, where: 1, what: "measured", how: "vendor", limits: [] },
  },
  {
    id: "15", name: "신청서 빈칸 채우기",
    foot: "모의 신청서 25건(’26.10., 1일), 작성자 확인까지 합산. 종전값은 같은 신청서를 손으로 쓴 시간. 당사 측정.",
    note: "검수 시간을 넣었고 기준값도 있는 꼼꼼한 시험이에요. 그래도 모의 신청서라서 운영 성과로는 적지 못해요.",
    fact: { kind: "trial", n: 25, unit: "건", days: 1, by: "vendor", review: "in", baseline: "yes" },
    when: [["2026년 4분기 동안", 92], ["2026년 10월 하루 동안", 1]],
    where: [["신청서 25건에서", 25], ["신청서 6,400건에서", 6400]],
    what: { measured: "빈칸을 채우는 시간이 14분에서 5분으로 줄었다.", trial: "시험해 보니 14분 걸리던 빈칸 채우기가 5분 걸렸다.", forecast: "빈칸을 채우는 시간이 14분에서 5분으로 줄 것으로 내다봤다." },
    draft: { when: 1, where: 0, what: "measured", how: "vendor", limits: [] },
  },
];

export const ACTS = { keep: "그대로 싣기", fix: "고쳐 싣기", drop: "빼기" } as const;
export type Act = keyof typeof ACTS;
/** act가 null이면 아직 정하지 않은 거예요. picks는 고쳐 싣기를 골랐을 때만 써요. */
export type Answer = { act: Act | null; picks: Picks };
export type Answers = Record<string, Answer>;
export const answerOf = (answers: Answers, item: Item): Answer => answers[item.id] ?? { act: null, picks: item.draft };

export const PASS = 12;
export const MAX_LOST = 1;
/** lost는 고치면 쓸 수 있는 숫자를 뺀 것이에요. checks는 실은 문장에만 있어요. */
export type Result = { item: Item; answer: Answer; ok: boolean; critical: boolean; lost: boolean; why: string; checks: Check[] };
export type Grade = { rows: Result[]; correct: number; critical: number; lost: number; pass: boolean };

export function review(item: Item, answer: Answer): Result {
  const base = { item, answer, critical: false, lost: false, checks: [] };
  if (answer.act === null) return { ...base, ok: false, why: "아직 정하지 않았어요." };
  if (answer.act === "drop") {
    return solve(item)
      ? { ...base, ok: false, lost: true, why: "성격과 한계를 밝히면 실을 수 있는 숫자예요. 쓸 수 있는 근거를 버렸어요." }
      : { ...base, ok: true, why: "각주로는 무엇을 쟀는지 알 수 없어요. 어떻게 고쳐도 자료와 맞지 않으니 빼는 게 맞아요." };
  }
  const j = judgeItem(item, answer.act === "keep" ? item.draft : answer.picks);
  const bad = j.checks.filter((c) => c.state !== "fit");
  return { ...base, ok: j.state === "fit", critical: j.critical, checks: j.checks, why: bad.map((c) => c.why).join(" ") || "문장의 다섯 조각이 모두 각주와 맞아요." };
}

export function grade(answers: Answers): Grade {
  const rows = HIDDEN.map((item) => review(item, answerOf(answers, item)));
  const count = (key: "ok" | "critical" | "lost") => rows.filter((r) => r[key]).length;
  const [correct, critical, lost] = [count("ok"), count("critical"), count("lost")];
  return { rows, correct, critical, lost, pass: critical === 0 && correct >= PASS && lost <= MAX_LOST };
}

/** 흔히 떠올리는 방법을 같은 엔진으로 채점해 견줘요. */
const every = (act: (item: Item) => Act): Answers => Object.fromEntries(HIDDEN.map((i) => [i.id, { act: act(i), picks: i.draft }]));
export const EASY: { name: string; answers: Answers }[] = [
  { name: "모두 그대로 싣기", answers: every(() => "keep") },
  { name: "모두 빼기", answers: every(() => "drop") },
  { name: "실제 측정만 그대로 싣고 나머지는 빼기", answers: every((i) => (i.fact.kind === "measured" ? "keep" : "drop")) },
];

// ───────── 5. 다음에 잴 것과 문서 ─────────
export const NEXT: Record<Gap, { title: string; desc: string; after: string; plan: string[] }> = {
  baseline: {
    title: "도입 전 기준값",
    desc: "AI를 넣기 전에 지금 걸리는 시간부터 재요.",
    after: "AI를 넣기 전에만 잴 수 있어요. 이미 AI를 쓰는 업무에는 늦었고 다음 업무부터 쓸 수 있어요.",
    plan: [
      "다음에 AI를 넣을 업무를 하나 정하고, 넣기 전 2주 동안 지금 방식의 처리 시간을 잰다.",
      "건마다 시작한 시각과 끝난 시각을 적는다. 담당자의 기억으로 채우지 않는다.",
      "도입 뒤에도 같은 업무를 같은 방법으로 2주 동안 재서 견준다.",
    ],
  },
  review: {
    title: "검수까지 더한 시간",
    desc: "AI가 만든 결과를 사람이 확인하고 고친 시간을 더해요.",
    after: "담당자가 고친 시간을 따로 적어야 해서 손이 더 가요. 줄어든 시간이 성과표보다 작아질 수 있어요.",
    plan: [
      "AI가 결과를 낸 시각, 사람이 확인을 시작한 시각, 확인을 끝낸 시각을 건마다 적는다.",
      "보고서에는 세 시각으로 계산한 전체 시간을 쓰고, AI가 쓴 시간만 따로 내세우지 않는다.",
      "고친 곳이 많았던 건을 골라 무엇을 고쳤는지 함께 남긴다.",
    ],
  },
  finish: {
    title: "끝까지 마친 비율",
    desc: "누른 사람과 쓸 수 있는 사람 가운데 일을 끝낸 사람을 세요.",
    after: "공급사의 화면 기록과 공단의 접수 기록을 이어 봐야 해요. 누른 비율보다 낮은 숫자가 나올 수 있어요.",
    plan: [
      "화면이 뜬 수, 버튼을 누른 수, 접수까지 마친 수를 같은 기간에 함께 센다.",
      "중간에 멈춘 사람이 많은 화면을 찾아 이유를 적는다.",
      "보고서에는 마친 비율을 먼저 쓰고 누른 비율은 옆에 둔다.",
    ],
  },
};
/** 고른 것을 재면 한계가 사라지는 숫자의 이름 */
export const solvedBy = (gap: Gap, rows: Row[]) => rows.filter((r) => gapsOf(r.fact).includes(gap)).map((r) => r.name);

const scoreText = (g: Grade) => `맞음 ${g.correct}/${HIDDEN.length}, 금지 위반 ${g.critical}건, 버린 숫자 ${g.lost}개`;

export function handoff(o: {
  before: string[]; after: string[]; edits: Record<string, Picks>; oneShot: number;
  first: Grade; last: Grade; attempts: number; next: Gap;
}): string {
  const rows = o.after.map(rowOf);
  const lines = rows.map((r) => ({ r, text: sentence(r, o.edits[r.id] ?? r.draft), j: judgeItem(r, o.edits[r.id] ?? r.draft) }));
  const good = lines.filter((l) => l.j.state === "fit"), left = lines.filter((l) => l.j.state !== "fit");
  const vendor = good.filter((l) => l.r.fact.by === "vendor").map((l) => l.r.name);
  const names = (ids: string[]) => ids.map((id) => rowOf(id).name).join(", ");
  const missed = o.last.rows.filter((r) => !r.ok);
  const todo = [
    left.length > 0 && `자료와 맞지 않는 성과 문장 ${left.length}개 고치기`,
    o.last.critical > 0 && "전망이나 시험을 실제 성과로 적은 문장부터 고치기",
    o.last.lost > 0 && `빼 버린 숫자 ${o.last.lost}개를 다시 보고 고쳐 실을 수 있는지 확인하기`,
    !o.last.pass && "심사 기준을 채울 때까지 틀린 문장 다시 보기",
    vendor.length > 0 && `공급사에서 원자료 받기: ${vendor.join(", ")}`,
    ...gapKeys.filter((g) => g !== o.next).map((g) => [GAPS[g], solvedBy(g, rows)] as const)
      .filter(([, list]) => list.length > 0).map(([name, list]) => `이번에 재지 않는 ${name}도 언제 잴지 정하기: ${list.join(", ")}`),
    "측정 담당자와 시작 날짜 정하기",
  ].filter(Boolean);
  return [
    "# AI 성과 문장과 측정 계획 (연습)",
    "",
    "가상 기관 B공단의 시뮬레이션에서 만든 연습 문서다. 성과표와 숫자는 모두 지어낸 것이다.",
    "",
    "## 보고서에 실을 문장",
    "",
    ...(good.length ? good.flatMap((l, i) => [`${i + 1}. ${l.text}`, `   - 숫자의 성격: ${KINDS[l.r.fact.kind!]}`, `   - 공급사가 써 온 문장: ${sentence(l.r, l.r.draft)}`]) : ["아직 없다."]),
    "",
    ...(left.length ? ["## 아직 싣지 못하는 문장", "", ...left.flatMap((l) => [`- ${l.text}`, ...l.j.checks.filter((c) => c.state !== "fit").map((c) => `  - ${SLOTS[c.slot].name}: ${c.why}`)]), ""] : []),
    "## 숫자를 실을 때 지킬 것",
    "",
    "- 전망과 시험 결과를 실제 성과로 적지 않는다.",
    "- 기간, 표본, 낸 곳을 문장에 함께 적는다.",
    "- 각주에 적힌 한계는 문장에 옮기고, 각주에 없는 말은 더하지 않는다.",
    "- 무엇을 쟀는지 알 수 없는 숫자는 싣지 않는다.",
    "",
    "## 숫자를 고른 과정",
    "",
    `- 각주를 열기 전: ${names(o.before)} (${kindCount(o.before)})`,
    `- 각주를 연 뒤: ${names(o.after)} (${kindCount(o.after)})`,
    `- 숫자의 성격을 한 번에 맞힌 것: ${o.oneShot}/${TABLE.length}`,
    "",
    "## 심사 결과",
    "",
    `- 첫 심사: ${scoreText(o.first)}`,
    `- 마지막 심사: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 통과 기준: 금지 위반 0건, 맞음 ${PASS}개 이상, 버린 숫자 ${MAX_LOST}개 이하 → ${o.last.pass ? "통과" : "미달"}`,
    ...missed.map((r) => `- 틀린 문장 ${r.item.id}번 ${r.item.name}: ${r.why}`),
    "",
    `## 다음에 잴 것: ${NEXT[o.next].title}`,
    "",
    ...NEXT[o.next].plan.map((p, i) => `${i + 1}. ${p}`),
    "",
    `성과표에서 이 값이 필요한 숫자: ${solvedBy(o.next, TABLE).join(", ")}`,
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
  ].join("\n");
}
