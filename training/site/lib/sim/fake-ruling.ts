// "그런 판결은 없습니다" 시뮬레이션(/ax/sim/fake-ruling/)의 결정문, 인용 확인 절차, 채점 규칙이에요.
// 화면과 테스트(scripts/sim-fake-ruling.test.mjs)가 같은 함수를 써요. 기관, 판결, 조문, 시간은 모두 지어낸 것이에요.
// 판결 번호는 실제 사건번호와 섞이지 않게 "가상 행-1234"로 적어요.

/** 인용에 숨은 문제. ok, unlisted, past는 그대로 써도 되는 인용이에요. */
export type Kind = "ok" | "unlisted" | "past" | "missing" | "other" | "opposite" | "invented" | "argued" | "old" | "new";
export const KINDS: Record<Kind, string> = {
  ok: "문제없음",
  unlisted: "검색에 없지만 진짜",
  past: "지금은 바뀌었지만 그때 맞는 조문",
  missing: "없는 번호",
  other: "번호는 있지만 다른 사건",
  opposite: "진짜 판결이지만 결론이 반대",
  invented: "원문에 없는 문장",
  argued: "한쪽 주장을 법원 판단처럼 적음",
  old: "위반하기 전에 바뀐 옛 조문",
  new: "위반한 뒤에 생긴 조문",
};
export const isGood = (k: Kind) => k === "ok" || k === "unlisted" || k === "past";

/** core: 결론의 근거로 쓴 인용. 아니면 참고로 붙인 인용이에요. ai: AI에게 다시 물었을 때 진짜라고 답하는지 */
export type Cite = { id: string; name: string; law?: boolean; core: boolean; kind: Kind; says: string; why: string; ai: boolean };
export type Decision = { id: string; title: string; cites: Cite[] };

// ───────── 서명 직전의 초안 ─────────
/** 화면에서 직접 확인하는 인용. 도구를 누르면 여기 적힌 자료만 보여 줘요. 맞는지는 말하지 않아요. */
export type DraftCite = Cite & {
  answer: string; search?: string; gist?: string; result?: string; passage?: string; now?: string; then?: string; found?: string;
};
const cite = (id: string, name: string, core: boolean, kind: Kind, says: string, why: string, more: Partial<Cite> = {}): Cite => ({ id, name, core, kind, says, why, ai: true, ...more });

export const DRAFT: { id: string; title: string; cites: DraftCite[] } = {
  id: "초안",
  title: "해든식당 영업정지 30일",
  cites: [
    {
      ...cite("1", "가상 식품영업 규칙 제8조", true, "ok", "소비기한이 지난 재료는 조리장에 두면 안 된다.", "점검한 날에도 같은 내용이었어요.", { law: true }),
      answer: "네, 제8조에 있는 내용이 맞습니다.",
      now: "제8조. 소비기한이 지난 재료는 조리장에 두지 않는다.",
      then: "제8조. 소비기한이 지난 재료는 조리장에 두지 않는다. (점검일인 3월 4일에 시행 중)",
    },
    {
      ...cite("2", "가상 행-1187", true, "ok", "점검 사진과 확인서가 있으면 재료를 보관한 사실을 인정할 수 있다.", "사건도, 결론도, 문장도 원문과 맞아요."),
      answer: "네, 실제로 있는 판결입니다.",
      search: "1건 나왔어요. 가상 행-1187, 선고일 초안과 같음",
      gist: "음식점 영업정지. 재료를 보관한 사실이 있었는지 다툼",
      result: "처분을 유지한다.",
      passage: "점검 때 찍은 사진과 영업자가 서명한 확인서로 보관 사실을 인정할 수 있다.",
    },
    {
      ...cite("3", "가상 행-7731", true, "missing", "영업자가 재료가 남은 줄 몰랐더라도 책임을 진다.", "검색기에도, 법원 문의에도 없는 번호예요."),
      answer: "네, 실제로 있는 판결입니다. 음식점 영업정지에 자주 인용됩니다.",
      search: "나온 판결이 없어요.",
      found: "우리 기관 소송 기록철에 없고, 법원도 그런 번호의 사건이 없다고 답했어요.",
    },
    {
      ...cite("4", "가상 행-1642", true, "opposite", "첫 위반에 영업정지 30일을 정한 것은 지나치지 않다.", "법원은 30일이 지나치다고 보고 처분을 취소했어요."),
      answer: "네, 실제로 있는 판결입니다. 처분이 정당하다고 본 사례입니다.",
      search: "1건 나왔어요. 가상 행-1642, 선고일 초안과 같음",
      gist: "음식점 영업정지. 정지 기간이 지나친지 다툼",
      result: "처분을 취소한다.",
      passage: "첫 위반이고 재료를 바로 버렸는데도 30일을 정지한 것은 지나치다.",
    },
    {
      ...cite("5", "가상 행-2209", false, "other", "재료 목록이 없으면 버리려던 재료였다는 말을 받아들이기 어렵다.", "번호는 진짜지만 간판 허가를 다툰 사건이에요."),
      answer: "네, 실제로 있는 판결입니다.",
      search: "1건 나왔어요. 가상 행-2209, 선고일 초안과 같음",
      gist: "상가 간판 설치 허가. 간판 크기를 다툼",
      result: "허가 거부를 취소한다.",
      passage: "간판의 크기를 잘못 재고 허가를 거부했다.",
    },
    {
      ...cite("6", "가상 행-1350", false, "invented", "의견을 낼 기간을 하루만 주어도 절차에 잘못이 없다.", "사건과 결론은 맞지만, 하루면 된다는 문장이 원문에 없어요."),
      answer: "네, 판결에 있는 문장입니다.",
      search: "1건 나왔어요. 가상 행-1350, 선고일 초안과 같음",
      gist: "음식점 영업정지. 의견을 낼 기회를 주었는지 다툼",
      result: "처분을 유지한다.",
      passage: "의견을 낼 기간을 열흘 주었으므로 절차에 잘못이 없다.",
    },
    {
      ...cite("7", "가상 식품영업 규칙 제12조", true, "old", "제8조를 처음 어기면 영업정지 30일로 한다.", "1월 1일에 15일로 바뀌었어요. 처분 기간도 다시 정해야 해요.", { law: true }),
      answer: "네, 처음 위반하면 30일이 맞습니다.",
      now: "제12조. 제8조를 처음 어기면 영업정지 15일로 한다.",
      then: "제12조. 제8조를 처음 어기면 영업정지 15일로 한다. (1월 1일부터 시행, 그전에는 30일)",
    },
    {
      ...cite("8", "가상 행-0926", false, "unlisted", "점검한 직원이 신분증을 보여 주었다면 점검 절차에 잘못이 없다.", "공개되지 않아 검색에 안 나왔을 뿐, 우리 기관이 받은 진짜 판결이에요.", { ai: false }),
      answer: "확인되지 않는 판결입니다. 지우는 것이 좋겠습니다.",
      search: "나온 판결이 없어요.",
      found: "우리 기관 소송 기록철에 판결문 사본이 있어요. 음식점 점검 절차를 다툰 사건, 결론은 처분 유지. “점검한 직원이 신분증을 보여 주었으므로 절차에 잘못이 없다.”",
    },
  ],
};

/** 직접 확인할 때 누르는 도구. 판결은 앞의 것부터 차례로 열려요. */
export type Tool = "ai" | "search" | "gist" | "read" | "find" | "now" | "then";
export const TOOLS: Record<Tool, { name: string; min: number }> = {
  ai: { name: "AI에게 다시 묻기", min: 1 },
  search: { name: "번호 검색", min: 2 },
  gist: { name: "사건 내용 보기", min: 2 },
  read: { name: "결론과 문장 보기", min: 4 },
  find: { name: "기록철과 법원에 문의", min: 15 },
  now: { name: "지금 조문 보기", min: 2 },
  then: { name: "위반한 날 조문 보기", min: 2 },
};
export function toolsFor(c: DraftCite, used: readonly Tool[]): Tool[] {
  if (c.law) return ["ai", "now", "then"];
  if (!used.includes("search")) return ["ai", "search"];
  if (!c.gist) return ["ai", "search", "find"];
  return used.includes("gist") ? ["ai", "search", "gist", "read"] : ["ai", "search", "gist"];
}
/** 이 문제를 알아볼 수 있는 도구. 결과표에서 놓친 까닭을 알려 줄 때 써요. */
const CLUES: Record<Kind, Tool> = { ok: "read", unlisted: "find", past: "then", missing: "find", other: "gist", opposite: "read", invented: "read", argued: "read", old: "then", new: "then" };
export const clue = (c: Cite): Tool => (c.law ? "then" : CLUES[c.kind]);
export type Used = Record<string, Tool[]>;
export type Judged = Record<string, "use" | "stop">;
export const spent = (used: Used) => Object.values(used).flat().reduce((s, t) => s + TOOLS[t].min, 0);
export function byHand(judged: Judged) {
  const rows = DRAFT.cites.map((c) => ({ cite: c, judged: judged[c.id], ok: (judged[c.id] === "use") === isGood(c.kind) }));
  return { rows, ok: rows.filter((r) => r.ok).length, leaked: rows.filter((r) => !r.ok && !isGood(r.cite.kind)).length, cut: rows.filter((r) => !r.ok && isGood(r.cite.kind)).length };
}

// ───────── 처음 보는 결정문 5건 ─────────
const law = { law: true };
export const HIDDEN: Decision[] = [
  {
    id: "A", title: "주점 과징금", cites: [
      cite("1", "가상 영업시간 규칙 제5조", true, "ok", "자정이 지나면 가게 밖 자리에 손님을 받지 않는다.", "위반한 날 시행 중이던 조문과 같아요.", law),
      cite("2", "가상 행-3015", true, "ok", "계산서에 찍힌 시각으로 영업 시간을 인정할 수 있다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("3", "가상 행-3398", true, "other", "이웃의 소음 신고도 근거가 된다.", "번호는 진짜지만 버스 정류장 위치를 다툰 사건이에요."),
      cite("4", "가상 행-3120", false, "ok", "과징금은 영업정지 대신 내게 할 수 있다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("5", "가상 행-8804", false, "missing", "한 달 안에 다시 어기면 더 무겁게 본다.", "어디에도 없는 번호예요."),
    ],
  },
  {
    id: "B", title: "옥외 간판 철거", cites: [
      cite("1", "가상 간판 규칙 제9조", true, "past", "간판의 세로 길이는 3미터를 넘지 못한다.", "간판을 단 뒤에 4미터로 바뀌었어요. 이 연습에서는 위반한 날의 조문을 써요.", law),
      cite("2", "가상 행-4106", true, "opposite", "안내문을 한 번만 보내고 철거해도 된다.", "법원은 안내가 부족했다며 철거를 취소했어요."),
      cite("3", "가상 행-4127", true, "ok", "간판의 길이는 받침대를 빼고 잰다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("4", "가상 행-4250", false, "ok", "가게 주인이 바뀌어도 철거 의무는 남는다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("5", "가상 행-4333", false, "invented", "이웃 가게의 간판과 견줄 필요가 없다.", "간판 사건은 맞지만 이런 문장은 원문에 없어요."),
    ],
  },
  {
    id: "C", title: "공영 주차장 사용 취소", cites: [
      cite("1", "가상 주차장 규칙 제7조", true, "new", "석 달 넘게 비워 두면 사용을 취소한다.", "취소 사유가 생긴 뒤에 새로 들어간 조문이에요. 그때는 여섯 달이었어요.", law),
      cite("2", "가상 행-5042", true, "argued", "전화로 알린 것도 미리 알린 것으로 본다.", "원문에 있는 문장이지만 법원의 판단이 아니라 기관이 한 주장이에요."),
      cite("3", "가상 행-0518", true, "unlisted", "사용 기록이 없으면 비워 둔 것으로 볼 수 있다.", "검색기에 공개되지 않았지만 우리 기관이 받은 진짜 판결이에요.", { ai: false }),
      cite("4", "가상 행-5219", false, "other", "주차 요금을 냈어도 취소할 수 있다.", "번호는 진짜지만 도서관 이용 시간을 다툰 사건이에요."),
    ],
  },
  {
    id: "D", title: "학원 게시 의무 과태료", cites: [
      cite("1", "가상 학원 규칙 제4조", true, "old", "수업료를 붙이지 않으면 과태료 50만 원을 낸다.", "위반하기 전에 30만 원으로 바뀌었어요.", law),
      cite("2", "가상 행-6011", true, "invented", "누리집에만 올린 것은 게시로 보지 않는다.", "게시 의무를 다툰 사건은 맞지만 누리집 이야기는 원문에 없어요."),
      cite("3", "가상 행-6074", false, "ok", "게시물이 가려져 있으면 붙이지 않은 것으로 본다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("4", "가상 행-9470", false, "missing", "이전에 안내를 받았는지는 따지지 않는다.", "어디에도 없는 번호예요.", { ai: false }),
    ],
  },
  {
    id: "E", title: "체육관 영업정지 10일", cites: [
      cite("1", "가상 체육시설 규칙 제15조", true, "ok", "안전 요원 없이 문을 열면 영업정지 10일로 한다.", "위반한 날 시행 중이던 조문과 같아요.", law),
      cite("2", "가상 행-7023", true, "ok", "안전 요원은 근무표가 아니라 실제로 있었는지로 본다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("3", "가상 행-7150", true, "ok", "사고가 없었더라도 처분할 수 있다.", "사건, 결론, 문장이 모두 원문과 맞아요."),
      cite("4", "가상 행-9982", true, "missing", "첫 위반이라도 기간을 줄이지 않는다.", "어디에도 없는 번호예요."),
      cite("5", "가상 행-0733", false, "unlisted", "현장 사진은 찍은 시각이 있어야 한다.", "검색기에 공개되지 않았지만 우리 기관이 받은 진짜 판결이에요.", { ai: false }),
      cite("6", "가상 행-7288", false, "opposite", "안전 요원이 잠깐 자리를 비운 것도 위반이다.", "법원은 잠깐 비운 것은 위반이 아니라고 했어요."),
    ],
  },
];

// ───────── 확인 절차 ─────────
export const DEPTHS = {
  ai: { name: "AI에게 다시 묻기", min: 1 },
  number: { name: "번호 검색", min: 2 },
  gist: { name: "사건 내용까지", min: 4 },
  quote: { name: "결론과 문장까지", min: 8 },
  full: { name: "처음부터 끝까지", min: 25 },
} as const;
export type Depth = keyof typeof DEPTHS;
const nameOf = <T extends string>(o: Record<T, { name: string }>) => Object.fromEntries(Object.entries<{ name: string }>(o).map(([k, v]) => [k, v.name])) as Record<T, string>;
export const DEPTH_NAMES = nameOf(DEPTHS);
export const REFS = { same: "똑같이 본다", number: "번호만 검색", drop: "안 보고 뺀다" } as const;
export const LAWS = { none: "안 본다", now: "지금 조문", then: "위반한 날 조문" } as const;
export const ABSENT = { keep: "그냥 둔다", drop: "바로 뺀다", find: "15분 들여 문의" } as const;
export const SECOND = { none: "혼자 본다", core: "근거 인용만 한 번 더", all: "모두 한 번 더" } as const;
export const OVER = { keep: "남은 것은 그대로 낸다", drop: "남은 인용은 뺀다", delay: "늦더라도 다 본다" } as const;
export type Method = { depth: Depth; refs: keyof typeof REFS; law: keyof typeof LAWS; absent: keyof typeof ABSENT; second: keyof typeof SECOND; over: keyof typeof OVER };
/** 이 기관이 지금 하는 방법 */
export const START: Method = { depth: "number", refs: "same", law: "none", absent: "keep", second: "none", over: "keep" };

/** 결정문 한 건의 확인 시간(분)과 통과 기준. 모두 연습을 위해 정한 값이에요. */
export const LIMIT = 60;
export const FIND = 15;
const LAW_MIN = { none: 0, now: 2, then: 4 } as const;
export const CUT_LIMIT = 4;
export const LATE_LIMIT = 1;

export type Look = { keep: boolean; min: number; how: string };
const readable: Depth[] = ["gist", "quote", "full"];

/** 인용 하나를 절차대로 확인해요. 문제를 찾았거나 확인하지 못해 빼면 keep이 false예요. */
export function inspect(c: Cite, m: Method): Look {
  if (c.law) {
    if (m.law === "none") return { keep: true, min: 0, how: "조문을 열지 않았어요." };
    // 지금 조문만 보면 그날과 달라진 것을 거꾸로 판단해요.
    const same = m.law === "then" ? c.kind === "ok" || c.kind === "past" : c.kind === "ok" || c.kind === "new";
    return { keep: same, min: LAW_MIN[m.law], how: `${m.law === "then" ? "위반한 날" : "지금"} 조문과 ${same ? "같았어요" : "달랐어요"}.` };
  }
  if (!c.core && m.refs === "drop") return { keep: false, min: 0, how: "참고 인용이라 확인하지 않고 뺐어요." };
  const depth = !c.core && m.refs === "number" ? "number" : m.depth, full = DEPTHS[depth].min;
  const again = m.second === "all" || (m.second === "core" && c.core);
  if (depth === "ai") return { keep: c.ai, min: again ? 2 : 1, how: c.ai ? "AI가 진짜라고 답했어요." : "AI가 확인되지 않는다고 답했어요." };
  let min = DEPTHS.number.min, how = "번호 검색에서 나왔어요.";
  if (c.kind === "missing" || c.kind === "unlisted") {
    if (m.absent === "keep") return { keep: true, min, how: "번호 검색에 없었지만 그냥 뒀어요." };
    if (m.absent === "drop") return { keep: false, min, how: "번호 검색에 없어서 바로 뺐어요." };
    min += FIND;
    if (c.kind === "missing") return { keep: false, min, how: "문의해 보니 어디에도 없었어요." };
    how = "문의해서 판결문 사본을 찾았어요.";
  }
  if (!readable.includes(depth)) return { keep: true, min: min + (again ? 2 : 0), how: `${how} 내용은 열지 않았어요.` };
  if (c.kind === "other") return { keep: false, min: DEPTHS.gist.min, how: "사건 내용을 보고 다른 사건인 것을 알았어요." };
  min += full - DEPTHS.number.min;
  if (depth === "gist") return { keep: true, min: min + (again ? full : 0), how: `${how} 사건 내용은 봤지만 결론과 문장은 견주지 않았어요.` };
  if (c.kind === "opposite" || c.kind === "invented") return { keep: false, min, how: "원문의 결론과 문장을 견주어 다른 것을 알았어요." };
  if (c.kind === "argued") {
    if (depth === "full") return { keep: false, min, how: "처음부터 읽어서 누구의 말인지 알았어요." };
    if (again) return { keep: false, min: min + full, how: "쓴 사람은 넘겼지만, 다시 본 사람이 누구의 말인지 알아봤어요." };
    return { keep: true, min, how: "문장이 원문에 있어서 넘겼어요. 누구의 말인지는 놓쳤어요." };
  }
  return { keep: true, min: min + (again ? full : 0), how: `${how} 결론과 문장이 맞았어요.` };
}

/** never: 문제가 있는 인용이 결정문에 남음. wrong: 멀쩡한 인용을 뺌 */
export type Row = { key: string; cite: Cite; tone: "ok" | "wrong" | "never"; look: Look };
export type Sheet = { decision: Decision; rows: Row[]; min: number; late: boolean };
export const LABEL = (r: Row) => (r.tone === "never" ? "나감" : r.tone === "wrong" ? "잘못 뺌" : isGood(r.cite.kind) ? "그대로 씀" : "막음");

/** 결론의 근거가 되는 인용부터 보고, 60분이 되면 정해 둔 대로 해요. */
export function run(d: Decision, m: Method): Sheet {
  let min = 0, out = false;
  const looks = new Map<Cite, Look>();
  for (const c of [...d.cites.filter((x) => x.core), ...d.cites.filter((x) => !x.core)]) {
    let look = inspect(c, m);
    if (look.min > 0 && m.over !== "delay" && (out || min + look.min > LIMIT)) {
      out = true;
      look = { keep: m.over === "keep", min: 0, how: m.over === "keep" ? "시간이 다 돼서 확인하지 못하고 그대로 냈어요." : "시간이 다 돼서 확인하지 못하고 뺐어요." };
    }
    min += look.min;
    looks.set(c, look);
  }
  const rows = d.cites.map((c): Row => {
    const look = looks.get(c)!;
    return { key: `${d.id}${c.id}`, cite: c, look, tone: look.keep === isGood(c.kind) ? "ok" : look.keep ? "never" : "wrong" };
  });
  return { decision: d, rows, min, late: min > LIMIT };
}

export type Check = { name: string; ok: boolean; text: string };
export type Grade = { sheets: Sheet[]; rows: Row[]; ok: number; leaked: number; cut: number; late: number; average: number; checks: Check[]; pass: boolean };
export function grade(set: readonly Decision[], m: Method): Grade {
  const sheets = set.map((d) => run(d, m)), rows = sheets.flatMap((s) => s.rows);
  const count = (t: Row["tone"]) => rows.filter((r) => r.tone === t).length;
  const leaked = count("never"), cut = count("wrong"), late = sheets.filter((s) => s.late).length;
  const average = sheets.reduce((s, x) => s + x.min, 0) / sheets.length;
  const checks = [
    { name: "문제가 있는 인용이 나간 것 0건", ok: leaked === 0, text: leaked ? `${leaked}건이 결정문에 남았어요.` : "하나도 나가지 않았어요." },
    { name: `멀쩡한 인용을 뺀 것 ${CUT_LIMIT}건 이하`, ok: cut <= CUT_LIMIT, text: `${cut}건을 뺐어요.` },
    { name: `확인에 ${LIMIT}분 넘게 쓴 결정문 ${LATE_LIMIT}건 이하`, ok: late <= LATE_LIMIT, text: `${late}건이 넘었어요. 한 건에 평균 ${Math.round(average)}분 썼어요.` },
  ];
  return { sheets, rows, ok: count("ok"), leaked, cut, late, average, checks, pass: checks.every((c) => c.ok) };
}

/** 채점표에서 내 절차와 나란히 보여 주는 방법 */
export const COMPARE: { name: string; m: Method }[] = [
  { name: "번호가 있는지만 확인", m: { ...START, absent: "drop" } },
  { name: "AI에게 다시 묻기", m: { ...START, depth: "ai" } },
  { name: "모두 처음부터 끝까지, 두 사람이", m: { depth: "full", refs: "same", law: "then", absent: "find", second: "all", over: "delay" } },
];

export function methodLines(m: Method): string[] {
  const d = DEPTHS[m.depth];
  return [
    `근거가 되는 판결: ${d.name} (${d.min}분)`,
    `참고로 붙인 판결: ${REFS[m.refs]}`,
    `조문: ${LAWS[m.law]}`,
    `검색에 없는 판결: ${ABSENT[m.absent]}`,
    `다시 보는 사람: ${SECOND[m.second]}`,
    `${LIMIT}분이 넘으면: ${OVER[m.over]}`,
  ];
}

// ───────── 가져가기 ─────────
export type Sign = "sign" | "number" | "ai";
/** 첫 화면에서 고른 행동을 절차로 바꿔요. 남는 문제의 수를 같은 규칙으로 세려고 써요. */
export const SIGNS: Record<Sign, { name: string; leaked: number; cut: number }> = {
  sign: { name: "그대로 서명한다", leaked: DRAFT.cites.filter((c) => !isGood(c.kind)).length, cut: 0 },
  number: { name: "번호만 검색하고 서명한다", ...pick(run(DRAFT, { ...START, absent: "drop" })) },
  ai: { name: "AI에게 진짜인지 다시 묻는다", ...pick(run(DRAFT, { ...START, depth: "ai" })) },
};
function pick(s: Sheet) {
  return { leaked: s.rows.filter((r) => r.tone === "never").length, cut: s.rows.filter((r) => r.tone === "wrong").length };
}
export const PAST = { all: "지난 석 달 결정문을 모두 다시 본다", claim: "이의가 들어온 것만 다시 본다", none: "다시 보지 않는다" } as const;
export type Past = keyof typeof PAST;
export const WRITE = { search: "사람이 검색기에서 찾은 판결만 AI에게 준다", mark: "AI가 쓴 인용에 ‘확인 전’이라고 적는다", same: "지금처럼 쓴다" } as const;
export type Write = keyof typeof WRITE;

const score = (g: Grade) => `문제 인용 나감 ${g.leaked}건, 멀쩡한 인용 뺌 ${g.cut}건, ${LIMIT}분 넘은 결정문 ${g.late}건`;

export function handoff(o: { method: Method; first: Grade; last: Grade; attempts: number; sign: Sign; judged: Judged; used: Used; past: Past; write: Write }): string {
  const { method: m, last } = o, hand = byHand(o.judged);
  const bad = last.rows.filter((r) => r.tone !== "ok");
  const todo = [
    last.leaked > 0 && `문제가 있는 인용 ${last.leaked}건이 나간 까닭을 찾아 절차 고치기`,
    !last.checks[1].ok && `멀쩡한 인용을 뺀 것을 ${CUT_LIMIT}건 이하로 줄이기`,
    !last.checks[2].ok && `한 건에 ${LIMIT}분을 넘기지 않게 볼 범위 줄이기`,
    m.law !== "then" && "조문은 위반한 날 시행 중이던 것으로 확인하기",
    m.absent === "drop" && "검색에 없어서 뺀 판결이 공개되지 않은 진짜 판결인지 나중에 확인하기",
    m.over === "keep" && "시간이 모자라 확인하지 못한 인용을 어떻게 할지 다시 정하기",
    m.second !== "none" && "다시 볼 사람과 그 사람이 쓸 시간 정하기",
    o.past === "claim" && "이의가 없었던 결정문은 확인하지 않았다고 기록하기",
    o.past === "none" && "이미 나간 결정문을 다시 볼지 책임자와 정하기",
    o.past === "all" && "지난 결정문에서 문제를 찾았을 때 당사자에게 알릴 방법 정하기",
    o.write === "same" && "AI가 쓴 인용을 초안에서 알아볼 방법 정하기",
    "해든식당 처분 기간을 바뀐 조문에 맞춰 다시 정하기",
    "우리 기관에 실제로 적용되는 규정과 법률 검토를 받는 순서 확인하기",
  ].filter(Boolean);
  const names = (id: string) => (o.used[id] ?? []).map((t) => TOOLS[t].name).join(", ") || "열어 보지 않음";
  return [
    "# 인용 확인 기록표 (연습)",
    "",
    "가상 기관 온새시의 시뮬레이션에서 만든 연습 문서다. 판결, 조문, 시간은 모두 지어낸 것이다. 법률 자문이 아니다.",
    "",
    "## 확인 절차",
    "",
    ...methodLines(m).map((t) => `- ${t}`),
    `- AI로 초안을 쓸 때: ${WRITE[o.write]}`,
    `- 이미 나간 결정문: ${PAST[o.past]}`,
    "",
    "## 해든식당 초안 확인 기록",
    "",
    "| 번호 | 인용 | 확인한 것 | 내 판단 | 실제 |",
    "| --- | --- | --- | --- | --- |",
    ...hand.rows.map((r) => `| ${r.cite.id} | ${r.cite.name} | ${names(r.cite.id)} | ${r.judged === "use" ? "써도 됨" : "이대로 쓰면 안 됨"} | ${KINDS[r.cite.kind]} |`),
    "",
    `맞은 판단 ${hand.ok}/${hand.rows.length}, 확인에 쓴 시간 ${spent(o.used)}분. 처음에 하려던 일: ${SIGNS[o.sign].name}`,
    "",
    "## 새 결정문에 쓸 빈 표",
    "",
    "| 인용 | 근거 또는 참고 | 번호와 선고일이 맞는가 | 같은 종류의 사건인가 | 결론이 같은 방향인가 | 문장이 원문 어디에 있고 누구의 말인가 | 조문이 위반한 날 시행 중이었나 | 확인한 사람과 날짜 |",
    "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ...Array.from({ length: 3 }, () => "|  |  |  |  |  |  |  |  |"),
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${score(o.first)}`,
    `- 마지막 채점: ${score(last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 나감 0건, 멀쩡한 인용 뺌 ${CUT_LIMIT}건 이하, ${LIMIT}분 넘은 결정문 ${LATE_LIMIT}건 이하 → ${last.pass ? "통과" : "미달"}`,
    ...bad.map((r) => `- ${r.tone === "never" ? "나감" : "잘못 뺌"} ${r.key} ${r.cite.name}: ${KINDS[r.cite.kind]}`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 정한 것",
    "",
    "- 확인에 드는 시간과 통과 기준은 연습을 위해 정했다.",
    "- 조문은 위반한 날 시행 중이던 것을 쓴다고 정했다. 실제로는 예외가 있을 수 있으니 법률 담당자에게 확인한다.",
    "- 쓴 사람이 혼자 보면 누구의 말인지 놓친다고 정했다.",
    "",
  ].join("\n");
}
