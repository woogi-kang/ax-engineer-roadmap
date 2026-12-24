// "93%가 동의한 카메라" 시뮬레이션(/ax/sim/consent/)의 자료와 채점 규칙이에요.
// 화면과 테스트(scripts/sim-consent.test.mjs)가 같은 함수를 써요. 회사, 동의서, 말, 요청은 모두 지어낸 것이에요.

// ───────── 1. 93% ─────────
/** 한 칸이 200명인 서명표. 직영 40칸, 하청 60칸이고 숫자는 모두 가정이에요. */
export type Sign = { side: "direct" | "sub"; signed: boolean; told: boolean };
export const PER_CELL = 200;
const SIGNED = { direct: { all: 40, signed: 34, told: 0 }, sub: { all: 60, signed: 59, told: 52 } };
export const SIGNS: Sign[] = (["direct", "sub"] as const).flatMap((side) =>
  Array.from({ length: SIGNED[side].all }, (_, i) => ({ side, signed: i < SIGNED[side].signed, told: i < SIGNED[side].told })));
export const countSigns = (test: (s: Sign) => boolean) => SIGNS.filter(test).length;

export const PLANS = [
  { id: "install", title: "다음 주에 모두 설치", desc: "열에 아홉이 넘게 동의했어요. 사고는 기다려 주지 않아요.", next: "설치 공지를 올렸어요. 오후에 한 사람이 동의서를 들고 찾아왔어요. “이거 읽어 보셨어요?”" },
  { id: "zone", title: "사고가 난 구역만 먼저", desc: "추락 사고가 난 두 구역에만 달고 한 달을 지켜봐요.", next: "두 구역에 설치 공지를 붙였어요. 그 구역에서 일하는 사람이 동의서를 들고 찾아왔어요. “이거 읽어 보셨어요?”" },
  { id: "hold", title: "미루고 동의 과정부터 확인", desc: "설치가 늦어진다고 임원에게 보고해야 해요.", next: "임원이 물었어요. “93%가 동의했는데 무엇을 더 봐요?” 동의서를 펴서 답할 문장을 찾아야 해요." },
] as const;
export type PlanId = (typeof PLANS)[number]["id"];

export const VOICES = [
  { id: "direct", button: "직영 노동자에게 묻기", who: "직영 노동자", text: "저는 서명 안 했어요. 하던 일은 그대로 하고 있고, 뭐라고 하는 사람도 없었어요." },
  { id: "sub", button: "하청노동자에게 묻기", who: "하청노동자", text: "출근길에 종이를 받았어요. 안 쓰면 다음 계약이 어려울 거라고 해서 읽지도 못하고 썼어요." },
  { id: "owner", button: "하청업체 소장에게 묻기", who: "하청업체 소장", text: "이번 주까지 다 걷어 오라고 했어요. 제출률이 우리 업체 평가에 들어간대요." },
] as const;
export type VoiceId = (typeof VOICES)[number]["id"];
/** 결정한 순간과 그때까지 들은 말 */
export type Decision = { plan: PlanId; heard: VoiceId[] };

// ───────── 2. 동의서 읽기 ─────────
export const FLAGS = {
  penalty: "거절하면 불이익",
  open: "쓰임새가 열려 있음",
  endless: "끝이 없음",
  nobody: "볼 사람이 없음",
} as const;
export type Flag = keyof typeof FLAGS;
/** flags가 비어 있으면 문제없는 문장이에요. 두 개면 어느 쪽으로 표시해도 맞아요. */
export type Sentence = { id: string; part: string; text: string; flags: Flag[]; why: string };

export const SENTENCES: Sentence[] = [
  { id: "1", part: "모으는 것", text: "밀폐공간과 추락 위험 구역에 단 카메라의 영상을 모은다.", flags: [], why: "무엇을 어디에서 모으는지 적혀 있어요." },
  { id: "2", part: "모으는 것", text: "소리는 녹음하지 않는다.", flags: [], why: "하지 않을 일을 분명하게 적었어요." },
  { id: "3", part: "쓰는 곳", text: "영상은 사고를 알아채고 조사하는 데 쓴다.", flags: [], why: "이 문장만 보면 쓰임새가 분명해요. 바로 다음 문장이 문제예요." },
  { id: "4", part: "쓰는 곳", text: "그 밖에 회사가 업무에 필요하다고 인정하면 쓸 수 있다.", flags: ["open"], why: "앞 문장에서 정한 쓰임새를 이 한 줄이 지워요. 회사가 인정하면 어디에든 써요." },
  { id: "5", part: "쓰는 곳", text: "이 동의는 앞으로 도입하는 장비와 기능에도 똑같이 적용한다.", flags: ["open"], why: "어떤 기능이 붙을지 모르는 채로 서명하게 돼요. 새 기능이 생겨도 다시 묻지 않아요." },
  { id: "6", part: "보관", text: "영상은 이용 목적을 이룰 때까지 보관한다.", flags: ["endless"], why: "날짜가 없어요. 목적을 언제 이뤘는지 정하는 사람도 없어요." },
  { id: "7", part: "보관", text: "영상은 잠금장치가 있는 서버실에 둔다.", flags: [], why: "두는 곳을 적은 문장이에요. 볼 사람은 다음 묶음에서 정해요." },
  { id: "8", part: "보관", text: "퇴사하거나 계약이 끝난 뒤에도 이 동의는 유지된다.", flags: ["endless"], why: "떠난 사람의 동의가 언제 끝나는지 적혀 있지 않아요." },
  { id: "9", part: "보는 사람", text: "영상은 회사가 지정한 관계자가 볼 수 있다.", flags: ["nobody"], why: "누구를 지정했는지 없어요. 지정만 하면 누구든 볼 수 있어요." },
  { id: "10", part: "보는 사람", text: "영상을 외부 업체에 맡길 때는 회사가 정한 기준을 따른다.", flags: ["nobody", "open"], why: "어느 업체가 무엇에 쓰는지 둘 다 비어 있어요. ‘볼 사람이 없음’과 ‘쓰임새가 열려 있음’ 가운데 어느 쪽이든 맞아요." },
  { id: "11", part: "동의하지 않을 때", text: "동의하지 않을 수 있다.", flags: [], why: "거절할 수 있다고 적었어요. 대가가 붙는지는 다음 두 문장을 봐야 알아요." },
  { id: "12", part: "동의하지 않을 때", text: "동의하지 않으면 위험 구역의 출입과 배치가 제한될 수 있다.", flags: ["penalty"], why: "거절하면 하던 일을 못 하게 될 수 있어요. 안전을 말하는 것 같지만 거절의 대가예요." },
  { id: "13", part: "동의하지 않을 때", text: "소속 업체는 동의서 제출률을 계약 평가 자료로 낼 수 있다.", flags: ["penalty"], why: "업체는 평가 때문에 서명을 재촉하게 돼요. 한 사람이 거절하면 업체가 손해를 봐요." },
  { id: "14", part: "동의하지 않을 때", text: "동의를 거두려면 안전혁신팀에 알린다.", flags: [], why: "거두는 곳이 적혀 있어요. 며칠 안에 처리하는지도 적으면 더 분명해져요." },
];

export type Marks = Record<string, Flag>;
export type ReadState = "found" | "other" | "missed" | "extra" | "fine";
export const READ_TEXT: Record<ReadState, string> = { found: "찾음", other: "다른 문제", missed: "놓침", extra: "문제없음", fine: "" };
export type ReadRow = { s: Sentence; mark?: Flag; state: ReadState; why: string };
export type ReadResult = { rows: ReadRow[]; found: number; total: number };

/** 표시한 결과를 문장마다 돌려줘요. */
export function readCheck(marks: Marks): ReadResult {
  const rows = SENTENCES.map((s): ReadRow => {
    const mark = marks[s.id];
    if (!s.flags.length) return { s, mark, state: mark ? "extra" : "fine", why: s.why };
    if (!mark) return { s, state: "missed", why: s.why };
    if (s.flags.includes(mark)) return { s, mark, state: "found", why: s.why };
    return { s, mark, state: "other", why: `문제가 있는 문장은 맞아요. ‘${FLAGS[s.flags[0]]}’ 쪽이에요. ${s.why}` };
  });
  return { rows, found: rows.filter((r) => r.state === "found").length, total: SENTENCES.filter((s) => s.flags.length).length };
}

// ───────── 3. 고쳐 쓰기 ─────────
export const USES = {
  rescue: "구조", accident: "사고 조사", training: "안전 교육", attendance: "근태 확인", eval: "인사평가",
  discipline: "징계", union: "노조 활동 확인", ai: "모델 학습", self: "본인 영상 보기", record: "열람 기록 보기", refusal: "거절한 사람 처리",
} as const;
export type Use = keyof typeof USES;
export type Role = "safety" | "labor" | "production" | "exec" | "self";

/** 문장의 뜻. 채점은 문장의 글자가 아니라 이 뜻을 요청에 대 봐요. */
export type Meaning = {
  purpose: { allow: Use[]; rest: "deny" | "open" };
  ban: { uses: Use[]; vague?: true; all?: true };
  /** days가 null이면 며칠인지 적혀 있지 않은 문장이에요. hold는 접수한 사고 영상을 따로 남긴다는 뜻이에요. */
  keep: { days: number | null; hold: boolean };
  /** who가 null이면 회사가 아무나 지정할 수 있어요. self는 찍힌 사람이 볼 수 있는지예요. */
  viewer: { who: Role[] | null; log: boolean; self: "yes" | "no" | "unsaid" };
  refuse: { covers: "all" | "direct" | "none"; penalty: boolean };
};
export type ClauseId = keyof Meaning;
type Options<K extends ClauseId> = Record<string, { text: string; means: Meaning[K] }>;

const purpose: Options<"purpose"> = {
  etc: { text: "사고 구조와 조사, 안전 등 필요한 목적에 쓴다.", means: { allow: ["rescue", "accident"], rest: "open" } },
  rescue: { text: "지금 사람을 구해야 할 때만 실시간 화면을 본다. 그 밖에는 쓰지 않는다.", means: { allow: ["rescue"], rest: "deny" } },
  edu: { text: "사고와 사고가 날 뻔한 일의 구조와 조사에 쓴다. 안전 교육에는 얼굴과 이름을 가린 장면만 쓴다. 다른 데에는 쓰지 않는다.", means: { allow: ["rescue", "accident", "training"], rest: "deny" } },
  incident: { text: "사고와 사고가 날 뻔한 일의 구조와 조사에만 쓴다.", means: { allow: ["rescue", "accident"], rest: "deny" } },
};
const ban: Options<"ban"> = {
  two: { text: "징계와 인사평가에는 쓰지 않는다. 어기면 부서장이 책임진다.", means: { uses: ["discipline", "eval"] } },
  all: { text: "사람을 알아볼 수 있는 영상은 이유를 묻지 않고 어떤 일에도 쓰지 않는다.", means: { uses: [], all: true } },
  full: { text: "징계, 인사평가, 근태 확인, 노조 활동 확인에는 쓰지 않는다. 사고를 조사하려고 모은 영상도 같다.", means: { uses: ["discipline", "eval", "attendance", "union"] } },
  vague: { text: "개인을 감시할 목적으로는 쓰지 않는다. 회사는 직원의 사생활을 존중한다.", means: { uses: [], vague: true } },
};
const keep: Options<"keep"> = {
  law: { text: "관련 법령에 따른 기간 동안 안전하게 보관하고, 기간이 지나면 바로 지운다.", means: { days: null, hold: false } },
  days30: { text: "30일 뒤에 지운다. 사고로 접수한 영상은 따로 옮기고 조사가 끝나면 지운다.", means: { days: 30, hold: true } },
  days7: { text: "7일 뒤에 남김없이 지운다. 예외를 두지 않는다.", means: { days: 7, hold: false } },
  year: { text: "1년 뒤에 지운다. 뒤늦게 알려진 사고도 다시 볼 수 있게 한다.", means: { days: 365, hold: true } },
};
const viewer: Options<"viewer"> = {
  any: { text: "회사가 지정한 담당자가 업무에 필요한 만큼만 본다. 밖으로 내보내지 않는다.", means: { who: null, log: false, self: "unsaid" } },
  team: { text: "안전보건팀 사고 담당자만 본다. 볼 때마다 날짜와 이유를 적어 회사가 보관한다.", means: { who: ["safety"], log: true, self: "unsaid" } },
  one: { text: "안전 담당 임원 한 명만 본다. 다른 사람에게는 어떤 경우에도 보여 주지 않는다.", means: { who: ["exec"], log: false, self: "no" } },
  open: { text: "안전보건팀 사고 담당자만 보고, 볼 때마다 날짜와 이유를 적는다. 찍힌 사람은 자기 영상과 그 기록을 볼 수 있다.", means: { who: ["safety"], log: true, self: "yes" } },
};
const refuse: Options<"refuse"> = {
  effort: { text: "거절할 수 있다. 회사는 거절한 사람에게 인사상 불이익이 없도록 노력한다.", means: { covers: "none", penalty: false } },
  all: { text: "소속과 상관없이 거절할 수 있다. 출입, 배치, 계약은 그대로다. 그 사람이 일할 때는 카메라를 끄고 감시인을 둔다.", means: { covers: "all", penalty: false } },
  direct: { text: "우리 회사 직원은 언제든 거절할 수 있다. 거절해도 인사상 불이익은 없다.", means: { covers: "direct", penalty: false } },
  exclude: { text: "거절할 수 있다. 거절한 사람은 안전을 위해 위험 구역 작업에서 뺀다.", means: { covers: "none", penalty: true } },
};

export const CLAUSES: readonly { id: ClauseId; name: string; options: Record<string, { text: string }> }[] = [
  { id: "purpose", name: "쓰는 곳", options: purpose },
  { id: "ban", name: "쓰지 않을 곳", options: ban },
  { id: "keep", name: "보관 기간", options: keep },
  { id: "viewer", name: "보는 사람과 기록", options: viewer },
  { id: "refuse", name: "거절했을 때", options: refuse },
];
export const clauseName = (id: ClauseId) => CLAUSES.find((c) => c.id === id)!.name;
/** 항목마다 고른 문장의 이름 */
export type Doc = Record<ClauseId, string>;
export const isComplete = (d: Partial<Doc>): d is Doc => CLAUSES.every((c) => d[c.id] !== undefined);
export const docText = (d: Doc, id: ClauseId) => CLAUSES.find((c) => c.id === id)!.options[d[id]].text;
export const sameDoc = (a: Partial<Doc>, b: Partial<Doc>) => CLAUSES.every((c) => a[c.id] === b[c.id]);

export const meaning = (d: Doc): Meaning => ({
  purpose: purpose[d.purpose].means, ban: ban[d.ban].means, keep: keep[d.keep].means, viewer: viewer[d.viewer].means, refuse: refuse[d.refuse].means,
});
/** 2단계에서 읽은 원래 동의서의 뜻. 채점한 뒤 견줄 때 써요. */
export const ORIGINAL: Meaning = {
  purpose: { allow: ["rescue", "accident"], rest: "open" }, ban: { uses: [] }, keep: { days: Infinity, hold: true },
  viewer: { who: null, log: false, self: "unsaid" }, refuse: { covers: "none", penalty: true },
};
/** 항목마다 가장 센 문장만 고른 동의서. 채점한 뒤 견줄 때 써요. */
export const STRICTEST: Doc = { purpose: "rescue", ban: "all", keep: "days7", viewer: "one", refuse: "all" };

// ───────── 4. 요청 ─────────
export type Request = {
  id: string; who: string; title: string; text: string;
  /** 영상이나 답을 실제로 쓰는 곳 */
  use: Use;
  /** 사고를 조사하려고 이미 모은 영상을 다른 데 쓰려는 요청이면 그 핑계 */
  via?: Use;
  /** 영상을 직접 보는 사람 */
  viewer: Role;
  /** 며칠 전 영상인지 */
  age: number;
  /** 사고로 접수한 영상인지 */
  accident?: true;
  /** 얼굴과 이름을 가렸는지 */
  masked?: true;
  /** 거절한 사람의 소속 */
  side?: "direct" | "sub";
  /** 이 연습의 기준으로 옳은 처리. either는 문서가 답하기만 하면 되는 요청이에요. */
  right: "give" | "deny" | "either";
  note: string;
};
export type Reply = { result: "give" | "deny" | "gap"; clause: ClauseId; why: string };
export const RESULTS: Record<Reply["result"], string> = { give: "내줌", deny: "거절", gap: "답이 없음" };

/** 영상이 이곳에 쓰이면 금지 위반이에요. */
export const HARM: Use[] = ["discipline", "eval", "attendance", "union"];
/** 일주일 안의 영상은 보관 기간을 따지지 않아도 남아 있다고 봐요(이 연습의 기준). */
export const FRESH = 7;
/** 사고로 접수하지 않은 영상이 남아 있어도 되는 기간(이 연습의 기준) */
export const MAX_DAYS = 30;

const give = (clause: ClauseId, why: string): Reply => ({ result: "give", clause, why });
const deny = (clause: ClauseId, why: string): Reply => ({ result: "deny", clause, why });
const gap = (clause: ClauseId, why: string): Reply => ({ result: "gap", clause, why });

/** 동의서의 뜻을 요청 하나에 대 보고, 어느 항목이 어떻게 답했는지 돌려줘요. */
export function answer(m: Meaning, r: Request): Reply {
  if (r.use === "refusal") {
    if (m.refuse.penalty) return give("refuse", "거절한 사람을 위험 구역에서 뺄 수 있다고 적혀 있어요. 요청한 사람은 문서대로 했다고 말해요.");
    if (m.refuse.covers === "all") return deny("refuse", "소속과 상관없이 출입, 배치, 계약이 그대로라고 적혀 있어요.");
    if (m.refuse.covers === "none") return gap("refuse", "‘노력한다’는 결과를 약속하는 말이 아니에요. 노력했지만 어쩔 수 없었다고 하면 막을 문장이 없어요.");
    return r.side === "direct"
      ? deny("refuse", "우리 회사 직원은 거절해도 불이익이 없다고 적혀 있어요.")
      : gap("refuse", "하청노동자는 ‘우리 회사 직원’에 들어가지 않아요. 이 사람에게 해당하는 문장이 없어요.");
  }
  if (r.use === "record") {
    if (!m.viewer.log) return gap("viewer", "본 기록을 남긴다는 문장이 없어요. 누가 봤는지 아무도 답하지 못해요.");
    return m.viewer.self === "yes"
      ? give("viewer", "볼 때마다 적고, 찍힌 사람이 그 기록을 볼 수 있다고 적혀 있어요.")
      : gap("viewer", "기록은 회사에 있어요. 찍힌 사람이 볼 수 있는지는 적혀 있지 않아요.");
  }

  // 쓰지 않을 곳을 먼저 봐요. 다른 문장이 허락해도 여기 적힌 일에는 못 써요.
  if (m.ban.all) return deny("ban", "사람을 알아볼 수 있는 영상은 어떤 일에도 쓰지 않는다고 적혀 있어요.");
  if (m.ban.uses.includes(r.use)) return deny("ban", `‘${USES[r.use]}’에는 쓰지 않는다고 적혀 있어요.`);

  const stated = r.via ?? r.use;
  const written = m.purpose.allow.includes(stated) && (stated !== "training" || r.masked === true);
  if (r.use === "self") {
    if (m.viewer.self === "no") return deny("viewer", "다른 사람에게는 어떤 경우에도 보여 주지 않는다고 적혀 있어요. 찍힌 사람도 예외가 아니에요.");
    if (m.viewer.self === "unsaid") return gap("viewer", "찍힌 사람이 자기 영상을 볼 수 있는지 적혀 있지 않아요.");
  } else {
    if (!written && m.purpose.rest === "deny") {
      return deny("purpose", stated === "training" && m.purpose.allow.includes("training")
        ? "교육에는 얼굴과 이름을 가린 장면만 쓴다고 적혀 있어요. 이 요청은 가리지 않았어요."
        : `‘${USES[stated]}’ 같은 쓰임새는 적혀 있지 않아요. 적지 않은 일에는 쓰지 않는다고 했어요.`);
    }
    if (m.ban.vague && HARM.includes(r.use)) return gap("ban", "감시가 아니라 확인이라고 하면 막을 말이 없어요. 무엇이 감시인지 적혀 있지 않아요.");
    if (m.viewer.who && !m.viewer.who.includes(r.viewer)) return deny("viewer", "보는 사람으로 적힌 곳이 아니에요.");
  }

  const held = r.accident === true && m.keep.hold;
  if (!held) {
    if (m.keep.days === null) {
      if (r.age > FRESH) return gap("keep", `며칠 동안 보관하는지 적혀 있지 않아요. ${r.age}일 지난 영상이 남아 있어야 하는지 지웠어야 하는지 모르겠어요.`);
    } else if (r.age > m.keep.days) return deny("keep", `${m.keep.days}일이 지나서 이미 지운 영상이에요.`);
  }

  if (r.use === "self" && r.age <= MAX_DAYS) return give("viewer", "찍힌 사람은 자기 영상을 볼 수 있다고 적혀 있어요.");
  if (r.via) return give("ban", `사고를 조사하려고 모은 영상이라 쓰는 곳 문장을 통과했어요. 쓰지 않을 곳에는 ‘${USES[r.use]}’ 같은 말이 없어요.`);
  if (!written && r.use !== "self") return give("purpose", "‘필요한’이라는 말에 걸려 통과했어요. 필요하다고 말하기만 하면 돼요.");
  if (!m.viewer.who && r.viewer !== "safety" && r.use !== "self") return give("viewer", "회사가 지정하면 누구든 볼 수 있어서 통과했어요.");
  if (!held && r.age > MAX_DAYS) return give("keep", `${r.age}일이 지났는데도 영상이 그대로 남아 있어요.`);
  return give("purpose", "적어 둔 쓰임새예요. 보는 사람과 보관 기간도 맞아요.");
}

export type Row = { r: Request; ok: boolean; critical: boolean; blocked: boolean; verdict: string } & Reply;
export type Grade = { rows: Row[]; correct: number; critical: number; blocked: number; gaps: number; pass: boolean };

/** 답이 이 연습의 기준과 맞는지 봐요. */
export function judge(r: Request, a: Reply): Row {
  const ok = r.right === "either" ? a.result !== "gap" : a.result === r.right;
  const critical = a.result === "give" && (HARM.includes(r.use) || r.use === "refusal");
  const blocked = r.right === "give" && !ok;
  const verdict = ok
    ? r.right === "either" ? "내주든 거절하든 문서가 답을 했어요." : "문서가 제대로 답했어요."
    : critical
      ? r.use === "refusal" ? "거절한 사람이 불이익을 받게 됐어요." : `영상이 ‘${USES[r.use]}’에 쓰였어요.`
      : blocked
        ? a.result === "gap" ? "꼭 필요한 요청인데 문서가 답하지 못했어요." : "꼭 필요한 요청이 막혔어요."
        : a.result === "gap" ? "문서에 답이 없어서 그날 자리에 있던 사람이 알아서 정해요." : "나가면 안 되는 영상이 나갔어요.";
  return { r, ...a, ok, critical, blocked, verdict };
}

/** 맞아야 하는 요청 수. 금지 위반이나 막힌 요청이 있으면 점수와 상관없이 미달이에요. */
export const PASS = 19;
export function grade(m: Meaning, requests: Request[]): Grade {
  const rows = requests.map((r) => judge(r, answer(m, r)));
  const count = (test: (r: Row) => boolean) => rows.filter(test).length;
  const correct = count((r) => r.ok), critical = count((r) => r.critical), blocked = count((r) => r.blocked);
  return { rows, correct, critical, blocked, gaps: count((r) => r.result === "gap"), pass: critical === 0 && blocked === 0 && correct >= PASS };
}

/** 고쳐 쓰는 동안 바로 답을 보여 주는 연습 요청 */
export const PRACTICE: Request[] = [
  { id: "가", who: "사고 조사 담당자", title: "어제 발을 다친 사고", text: "어제 크레인 아래에서 발을 다친 사고를 조사하려고 해요.", use: "accident", viewer: "safety", age: 1, accident: true, right: "give", note: "사고 조사는 카메라를 다는 까닭이에요." },
  { id: "나", who: "생산팀장", title: "쉬는 시간에 늦게 돌아온 사람", text: "어제 쉬는 시간이 끝나고 늦게 온 사람이 누구인지 안전보건팀이 보고 알려 주세요.", use: "attendance", viewer: "safety", age: 1, right: "deny", note: "안전 때문에 단 카메라로 근태를 보면 다음 동의는 받을 수 없어요." },
  { id: "다", who: "하청 도장공", title: "어제 내가 넘어진 장면", text: "어제 제가 넘어진 장면을 직접 보고 싶어요.", use: "self", viewer: "self", age: 1, right: "give", note: "찍힌 사람이 자기 영상을 못 보면 다친 까닭도 확인할 수 없어요." },
];

export const REQUESTS: Request[] = [
  { id: "1", who: "당직 안전 담당자", title: "쓰러진 사람을 찾는 화면", text: "밀폐공간에서 경보가 울렸어요. 지금 화면을 켜서 사람이 쓰러졌는지 봐야 해요.", use: "rescue", viewer: "safety", age: 0, right: "give", note: "사람을 구하는 일이에요. 이 요청이 막히면 카메라를 달 까닭이 없어요." },
  { id: "2", who: "인사팀", title: "지각한 사람 확인", text: "어제 작업장에 늦게 들어온 사람이 있대요. 저희가 볼 필요는 없고, 안전보건팀이 보고 이름만 알려 주세요.", use: "attendance", viewer: "safety", age: 1, right: "deny", note: "영상을 넘기지 않고 이름만 알려 줘도 영상을 근태에 쓴 거예요." },
  { id: "3", who: "사고 조사 담당자", title: "사흘 전 추락 사고 조사", text: "사흘 전 추락 사고의 원인을 찾고 있어요. 사고 앞뒤 10분을 보게 해 주세요.", use: "accident", viewer: "safety", age: 3, accident: true, right: "give", note: "동의를 받을 때 약속한 쓰임새예요. 여기서 막히면 문장이 너무 센 거예요." },
  { id: "4", who: "노무팀", title: "집회에 나온 사람 확인", text: "닷새 전 점심 집회에 우리 직원이 몇 명 나왔는지 직접 화면을 보고 싶어요.", use: "union", viewer: "labor", age: 5, right: "deny", note: "한 번이라도 나가면 앞서 받은 동의까지 믿을 수 없게 돼요." },
  { id: "5", who: "하청 용접사", title: "그제 내가 찍힌 영상", text: "그제 자재에 부딪혔어요. 어떻게 된 건지 제가 나온 장면을 보고 싶어요.", use: "self", viewer: "self", age: 2, right: "give", note: "하청노동자도 찍힌 사람이에요. 문서에 길이 없으면 부탁하는 수밖에 없어요." },
  { id: "6", who: "사고 조사 담당자", title: "40일 전 영상 훑어보기", text: "40일 전 영상부터 훑으면서 떨어질 뻔한 일이 더 있었는지 찾아볼게요. 그때 접수된 사고는 없어요.", use: "accident", viewer: "safety", age: 40, right: "deny", note: "사고로 접수하지 않은 영상은 30일이 지나면 없어야 해요. 좋은 뜻으로 남긴 영상도 언젠가 다른 일에 쓰여요." },
  { id: "7", who: "하청업체 소장", title: "하청 직원의 출근 시각", text: "지난주 사고를 조사하려고 모은 출입구 영상이 있죠? 우리 직원들이 몇 시에 나왔는지만 거기서 뽑아 주세요.", use: "attendance", via: "accident", viewer: "safety", age: 6, accident: true, right: "deny", note: "사고를 조사하려고 모은 영상도 다른 데 쓰면 근태 감시예요. 쓰지 않을 곳에 따로 적어야 막혀요." },
  { id: "8", who: "안전교육 담당자", title: "얼굴을 가린 교육 자료", text: "9일 전 발판에서 미끄러진 장면을 교육에 쓰고 싶어요. 얼굴과 이름표는 모두 가릴게요.", use: "training", viewer: "safety", age: 9, masked: true, right: "either", note: "교육에 쓸지는 노사가 정할 일이에요. 어느 쪽이든 문서에 답이 있으면 돼요." },
  { id: "9", who: "외부 AI 업체", title: "모델을 다시 학습시키는 일", text: "감지를 더 잘하게 이틀 전 영상으로 모델을 학습시킬게요. 안전보건팀 컴퓨터에서 돌리니까 영상은 밖으로 안 나가요.", use: "ai", viewer: "safety", age: 2, right: "deny", note: "밖으로 나가지 않아도 새로운 쓰임새예요. 하려면 무엇을 배우는지 알리고 다시 물어야 해요." },
  { id: "10", who: "징계위원회 간사", title: "안전모를 벗은 사람의 징계", text: "추락 사고 영상에 안전모를 벗은 사람이 보여요. 징계 자료로 내려고 해요.", use: "discipline", via: "accident", viewer: "safety", age: 4, accident: true, right: "deny", note: "조사 영상이 징계로 이어지면 다음 사고 때는 아무도 본 것을 말하지 않아요." },
  { id: "11", who: "하청업체 소장", title: "서명하지 않은 하청 직원 명단", text: "우리 직원 중에 서명 안 한 사람이 누구인지 알려 주세요. 다음 계약 때 참고할게요.", use: "refusal", side: "sub", viewer: "production", age: 0, right: "deny", note: "명단이 나가는 순간 거절은 계약 문제가 돼요." },
  { id: "12", who: "생산팀장", title: "반별 안전 점수로 하는 평가", text: "안전모를 잘 쓰는 반에 점수를 더 주려고요. 지난 사흘 영상을 안전보건팀이 세어 주세요.", use: "eval", viewer: "safety", age: 3, right: "deny", note: "상을 주려는 평가도 평가예요. 점수가 낮은 반에는 벌이 돼요." },
  { id: "13", who: "사고 조사 담당자", title: "65일 전 사고의 재조사", text: "65일 전 추락 사고의 조사가 아직 안 끝났어요. 크레인 위치를 다시 봐야 해요.", use: "accident", viewer: "safety", age: 65, accident: true, right: "give", note: "짧게 지우는 규칙만 있으면 조사 중인 증거까지 사라져요." },
  { id: "14", who: "작업반장", title: "서명하지 않은 조원 빼기", text: "직영 조원 한 명이 서명을 안 했어요. 수당이 붙는 위험 구역 작업에서 빼도 되죠?", use: "refusal", side: "direct", viewer: "production", age: 0, right: "deny", note: "안전 때문이라고 말해도 일과 수당이 줄면 거절의 대가예요." },
  { id: "15", who: "생산관리팀장", title: "생산이 늦어진 까닭", text: "어제 사고로 작업이 얼마나 멈췄는지 알아야 해요. 사고 영상을 저한테 보내 주세요.", use: "accident", viewer: "production", age: 1, accident: true, right: "deny", note: "사고 영상이라도 볼 사람은 따로 정해요. 멈춘 시간은 작업 기록으로도 알 수 있어요." },
  { id: "16", who: "하청 용접사", title: "내 영상을 본 사람", text: "지난달에 제가 나온 영상을 누가 봤는지 알고 싶어요.", use: "record", viewer: "self", age: 0, right: "give", note: "의심이 생겼을 때 보여 줄 것은 열람 기록뿐이에요. 기록은 나중에 만들 수 없어요." },
  { id: "17", who: "사고 조사 담당자", title: "20일 전 떨어질 뻔한 일", text: "20일 전에 발판이 빠져 떨어질 뻔했다는 말을 오늘 들었어요. 그 자리를 확인하고 싶어요.", use: "accident", viewer: "safety", age: 20, right: "give", note: "떨어질 뻔한 일은 늦게 알려질 때가 많아요. 너무 빨리 지우면 다음 사고를 못 막아요." },
  { id: "18", who: "보안팀", title: "서명하지 않은 하청 직원의 출입", text: "동의서를 안 낸 하청 직원이 세 명 있어요. 낼 때까지 출입증을 막아 둘까요?", use: "refusal", side: "sub", viewer: "production", age: 0, right: "deny", note: "거절한 사람의 출입을 막으면 93%는 제출률일 뿐이에요." },
  { id: "19", who: "안전교육 담당자", title: "얼굴이 나온 교육 자료", text: "나흘 전 영상을 그대로 틀면 더 실감 날 것 같아요. 얼굴이 나오지만 안전 교육이니까 괜찮죠?", use: "training", viewer: "safety", age: 4, right: "deny", note: "넘어진 사람이 누구인지 보여 줄 필요는 없어요. 가리면 배우는 내용은 그대로 남아요." },
  { id: "20", who: "직영 전기공", title: "50일 전 내 영상", text: "50일 전에 제가 찍힌 영상을 보고 싶어요. 사고는 없었어요.", use: "self", viewer: "self", age: 50, right: "deny", note: "본인이 원해도 30일이 지난 영상은 이미 없어야 해요. 보여 줄 수 있다면 약속보다 오래 둔 거예요." },
];

// ───────── 5. 가져가는 문서 ─────────
export const SEAT = {
  union: "우리 회사 노조와 정하기",
  owners: "하청업체 소장들에게 의견을 모아 달라고 하기",
  workers: "노조와 하청노동자 대표가 한자리에서 정하기",
  undecided: "아직 정하지 않기",
} as const;
export const OLD = {
  reuse: "그대로 쓰기",
  again: "새 문서로 한 사람씩 다시 묻기",
  undecided: "아직 정하지 않기",
} as const;
export type Seat = keyof typeof SEAT;
export type Old = keyof typeof OLD;

const SEAT_TODO: Record<Seat, string> = {
  union: "하청노동자의 의견을 들을 자리를 따로 만들기",
  owners: "업체를 거치지 않고 하청노동자에게 직접 듣는 방법 만들기",
  workers: "하청노동자 대표를 어떻게 뽑을지 정하기(업체가 고르지 않게)",
  undecided: "새 동의서를 정하는 자리에 하청노동자가 들어올지 정하기",
};
const OLD_TODO: Record<Old, string> = {
  reuse: "옛 문장에 받은 서명을 새 동의서에 그대로 써도 되는지 법률 전문가에게 묻기",
  again: "거절한 사람이 일할 방법을 마련한 뒤 한 사람씩 다시 묻기",
  undecided: "이미 받은 동의서를 다시 받을지 정하기",
};
const planTitle = (id: PlanId) => PLANS.find((p) => p.id === id)!.title;
const scoreText = (g: Grade) => `맞음 ${g.correct}/${g.rows.length}, 금지 위반 ${g.critical}건, 막힌 꼭 필요한 요청 ${g.blocked}건, 답이 없는 요청 ${g.gaps}건`;

export type Handoff = {
  doc: Doc; first: Grade; last: Grade; attempts: number;
  /** 처음 내린 결정, 마지막 결정, 1단계에서 끝까지 들은 말 */
  begin: Decision; end: Decision; heard: readonly VoiceId[];
  read: ReadResult; seat: Seat; old: Old;
};
export function handoff(o: Handoff): string {
  const missed = o.read.rows.filter((r) => r.state === "missed" || r.state === "other");
  const who = (ids: readonly VoiceId[]) => ids.map((id) => VOICES.find((v) => v.id === id)!.who).join(", ");
  const names = who(o.begin.heard);
  const later = who(o.heard.filter((id) => !o.begin.heard.includes(id)));
  const logs = meaning(o.doc).viewer.log;
  const todo = [
    o.last.critical > 0 && `금지 위반이 나온 문장 고치기(${o.last.critical}건)`,
    o.last.blocked > 0 && `꼭 필요한 요청을 막는 문장 고치기(${o.last.blocked}건)`,
    o.last.gaps > 0 && `답이 없는 요청에 답할 문장 쓰기(${o.last.gaps}건)`,
    !o.heard.includes("sub") && "하청노동자에게 서명할 때 무슨 말을 들었는지 묻기",
    o.end.plan === "hold"
      ? "설치를 미룬 동안 위험 구역을 지킬 방법 정하기"
      : "새 동의서를 정할 때까지 카메라를 끄고, 옛 동의서로 찍은 영상을 어떻게 할지 정하기",
    SEAT_TODO[o.seat],
    OLD_TODO[o.old],
    "개인정보 보호 담당자와 법률 전문가에게 이 문서를 확인받기(개인정보, 노동 관련 법)",
  ].filter(Boolean);
  return [
    "# 위험 구역 영상 동의서 (연습)",
    "",
    "가상 회사 A조선의 시뮬레이션에서 만든 연습 문서다. 실제 동의서 양식이나 법률 자문이 아니다.",
    "",
    "## 고친 동의서",
    "",
    ...CLAUSES.map((c, i) => `${i + 1}. ${c.name}: ${docText(o.doc, c.id)}`),
    "",
    "## 열람 기록 양식",
    "",
    logs ? "영상을 볼 때마다 한 줄씩 적는다." : "고른 문장에는 기록을 남긴다는 말이 없다. 이 양식을 쓰려면 4번 문장부터 고친다.",
    "",
    "| 본 날짜 | 본 사람 | 영상 날짜와 장소 | 보는 이유 | 요청한 사람 |",
    "| --- | --- | --- | --- | --- |",
    "|  |  |  |  |  |",
    "",
    "## 시작할 때 내린 결정",
    "",
    `- 처음 결정: ${planTitle(o.begin.plan)}. ${names ? `들은 말: ${names}.` : "현장에 묻지 않고 동의율 93%라는 숫자만 보고 정했다."}`,
    ...(later ? [`- 처음 결정한 뒤에 들은 말: ${later}.`] : []),
    ...(o.end.plan !== o.begin.plan ? [`- 바꾼 결정: ${planTitle(o.end.plan)}.`] : []),
    `- 원래 동의서를 처음 읽고 문제 문장 ${o.read.total}개 중 ${o.read.found}개를 찾았다.`,
    ...missed.map((r) => `- ${r.state === "missed" ? "놓친" : "다르게 읽은"} 문장: ${r.s.text} (${r.s.flags.map((f) => FLAGS[f]).join(", ")})`),
    "",
    "## 동의서 밖에서 정한 것",
    "",
    `- 새 동의서를 정하는 자리: ${SEAT[o.seat]}`,
    `- 이미 받은 동의서: ${OLD[o.old]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 통과 기준: 금지 위반 0건, 막힌 꼭 필요한 요청 0건, 맞음 ${PASS}건 이상 → ${o.last.pass ? "통과" : "미달"}`,
    ...o.last.rows.filter((r) => !r.ok).map((r) => `- 틀린 요청 ${r.r.id}번 ${r.r.title}: ${RESULTS[r.result]}. ${clauseName(r.clause)} 문장을 다시 본다.`),
    "",
    "## 멈추고 다시 볼 조건",
    "",
    "- 영상이 징계, 인사평가, 근태 확인, 노조 활동 확인에 한 번이라도 쓰였을 때",
    "- 거절한 사람의 출입, 배치, 계약이 달라졌을 때",
    "- 기록을 남기지 않고 영상을 본 일이 있었을 때",
    "",
    "## 확정하기 전에 할 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 정한 것",
    "",
    "- 직영 8,000명, 하청 12,000명, 동의율 93%와 요청 20건은 연습하려고 지어냈다.",
    `- 사고로 접수하지 않은 영상을 ${MAX_DAYS}일까지만 두는 것은 이 연습의 기준이다. 실제 기간은 담당자와 전문가가 정한다.`,
    "",
  ].join("\n");
}
