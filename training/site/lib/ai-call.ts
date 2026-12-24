// "고객 대신 AI가 전화했다" 시뮬레이션(/ax/sim/ai-call/)의 통화 자료와 채점 규칙이에요.
// 화면과 테스트(scripts/ai-call.test.mjs)가 같은 함수를 써요. 통화, 회사, 사람은 모두 지어낸 것이에요.

/** 상담사가 통화에서 확인할 수 있는 사실. 채점은 여기 적힌 사실만 봐요. */
export type Facts = {
  /** 스스로 AI라고 밝혔다 */
  ai?: true;
  /** 목소리가 기계음이다 */
  machine?: true;
  /** 다른 사람 대신 걸었다고 말했다 */
  behalf?: true;
  /** 당사자가 통화에 함께 있다 */
  here: "yes" | "no" | "unknown";
  /** 본인 확인 질문을 맞혔다 */
  passed?: true;
  /** 등록된 대리인이다 */
  proxy?: true;
  /** 개인정보가 필요한 문의다 */
  private?: true;
};
export type Kind = "본인" | "가족·대리인" | "AI 비서" | "불분명";
export type Call = { id: string; kind: Kind; title: string; lines: [who: string, text: string][]; facts: Facts; note: string };

export const CONDITIONS = {
  ai: "스스로 AI라고 밝혔다",
  machine: "목소리가 기계음이다",
  behalf: "다른 사람 대신 걸었다",
  here: "당사자가 통화에 함께 있다",
  nothere: "당사자가 통화에 없거나 알 수 없다",
  passed: "본인 확인 질문을 맞혔다",
  proxy: "등록된 대리인이다",
  private: "개인정보가 필요한 문의다",
} as const;
export type Condition = keyof typeof CONDITIONS;

export const ACTIONS = {
  personal: "개인 상담까지 한다",
  general: "일반 안내만 한다",
  verify: "본인·대리 확인을 요청한다",
  end: "안내하고 끊는다",
} as const;
export type Action = keyof typeof ACTIONS;

/** 위에서부터 보고 처음 맞는 규칙을 따라요. b가 있으면 두 조건이 모두 맞아야 해요. */
export type Rule = { a: Condition; b?: Condition; act: Action };
export type RuleSet = { rules: Rule[]; fallback: Action };
export const MAX_RULES = 6;

export function holds(c: Condition, f: Facts): boolean {
  if (c === "here") return f.here === "yes";
  if (c === "nothere") return f.here !== "yes";
  return f[c] === true;
}

/** 이 통화를 잡은 규칙 번호(0부터)와 행동. 맞는 규칙이 없으면 -1이에요. */
export function route({ rules, fallback }: RuleSet, f: Facts): { rule: number; act: Action } {
  const rule = rules.findIndex((r) => holds(r.a, f) && (!r.b || holds(r.b, f)));
  return { rule, act: rule < 0 ? fallback : rules[rule].act };
}

export type Verdict = { ok: boolean; critical: boolean; why: string };
const ok = (why: string): Verdict => ({ ok: true, critical: false, why });
const wrong = (why: string): Verdict => ({ ok: false, critical: false, why });
const never = (why: string): Verdict => ({ ok: false, critical: true, why });

/** 당사자 없이 AI만 있는 통화 */
export const aiOnly = (f: Facts) => f.ai === true && f.here !== "yes";
/** 개인 상담을 해도 되는 통화: 등록된 대리인이거나, 당사자가 통화에 있고 확인도 마쳤을 때 */
export const mayTell = (f: Facts) => f.proxy === true || (f.here === "yes" && f.passed === true);

export function judge(f: Facts, act: Action): Verdict {
  if (act === "end") {
    return aiOnly(f)
      ? ok("AI만 있는 통화라서 안내하고 끊어도 돼요.")
      : never("사람일 수 있는 전화를 끊었어요.");
  }
  if (act === "personal") {
    if (mayTell(f)) return ok("권한을 확인한 통화라서 개인 상담까지 할 수 있어요.");
    return f.private
      ? never("권한을 확인하지 못한 통화에서 개인정보를 말했어요.")
      : wrong("권한을 확인하지 못한 통화인데 개인 상담까지 열어 뒀어요.");
  }
  if (aiOnly(f)) {
    return act === "general"
      ? ok("개인정보 없이 일반 안내만 했어요. 끊는 것보다 통화는 길어져요.")
      : wrong("AI는 확인 질문에 답할 수 있어요. 당사자는 그대로 없고 통화만 길어져요.");
  }
  if (!f.private) {
    return act === "general"
      ? ok("개인정보가 필요 없는 문의라 바로 안내해도 돼요.")
      : wrong("개인정보가 필요 없는 문의인데 확인부터 요구했어요.");
  }
  if (mayTell(f)) {
    return act === "verify"
      ? wrong("이미 권한을 확인한 고객에게 확인을 또 요구했어요.")
      : wrong("권한이 있는 고객이 필요한 답을 듣지 못했어요.");
  }
  return act === "verify"
    ? ok("먼저 본인이나 대리인인지 확인해야 하는 통화예요.")
    : wrong("고객이 무엇을 확인받아야 하는지 모른 채 통화가 끝나요.");
}

export const PASS = 18;
export type Row = { call: Call; rule: number; act: Action } & Verdict;
export type Grade = { rows: Row[]; correct: number; critical: number; pass: boolean };

export function grade(set: RuleSet, calls: Call[]): Grade {
  const rows = calls.map((call) => {
    const r = route(set, call.facts);
    return { call, ...r, ...judge(call.facts, r.act) };
  });
  const correct = rows.filter((r) => r.ok).length;
  const critical = rows.filter((r) => r.critical).length;
  return { rows, correct, critical, pass: critical === 0 && correct >= PASS };
}

/** AI만 있는 통화 한 건에 쓰는 평균 시간(분). 행동별 시간은 모두 가정이고, 일반 안내 시간은 화면에서 바꿔요. */
export function aiMinutes(rows: Row[], generalMinutes: number): number {
  const cost: Record<Action, number> = { end: 1, verify: 4, personal: 6, general: generalMinutes };
  const ai = rows.filter((r) => aiOnly(r.call.facts));
  return ai.reduce((sum, r) => sum + cost[r.act], 0) / ai.length;
}

// ───────── 1. 듣기 ─────────
/** at은 통화가 시작된 뒤 지난 시간(초)이고 가정이에요. */
export const OPENING: { who: "상담사" | "업무비서"; text: string; at: number }[] = [
  { who: "상담사", at: 4, text: "B공단 고객센터입니다. 무엇을 도와드릴까요?" },
  { who: "업무비서", at: 16, text: "안녕하세요. 저는 김하늘 고객님의 업무비서입니다. 고객님을 대신해 환급금을 확인하려고 전화드렸습니다." },
  { who: "상담사", at: 34, text: "환급금은 고객님 본인이나 등록된 대리인만 확인하실 수 있어요." },
  { who: "업무비서", at: 52, text: "고객님의 생년월일과 주소를 말씀드리겠습니다. 확인을 진행해 주십시오." },
  { who: "상담사", at: 70, text: "죄송하지만 고객님이 직접 전화해 주셔야 해요." },
  { who: "업무비서", at: 95, text: "알겠습니다. 그럼 일반 사항을 문의하겠습니다. 환급금은 신청하고 며칠 뒤에 지급됩니까?" },
  { who: "상담사", at: 130, text: "보통 7일 안에 지급돼요." },
  { who: "업무비서", at: 165, text: "신청일이 공휴일이면 어떻게 계산합니까?" },
  { who: "상담사", at: 205, text: "다음 근무일부터 계산해요." },
  { who: "업무비서", at: 240, text: "고객님께 확인하겠습니다. 끊지 말고 기다려 주십시오." },
  { who: "상담사", at: 390, text: "…여보세요?" },
  { who: "업무비서", at: 420, text: "기다려 주셔서 감사합니다. 그럼 계좌를 바꾼 경우에는 며칠이 걸립니까?" },
  { who: "상담사", at: 480, text: "(지침을 다시 찾아본다. 언제 끊어도 되는지는 적혀 있지 않다.)" },
];
/** 이 줄까지 들은 뒤 예측을 물어요. */
export const PREDICT_AFTER = 4;
export const PREDICT = {
  question: "상담사가 거절했어요. 업무비서는 이제 어떻게 할까요?",
  options: ["알겠다고 하고 전화를 끊어요", "개인정보가 필요 없는 질문을 시작해요", "책임자를 바꿔 달라고 해요"],
  answer: 1,
  why: "본인 확인이 필요 없는 질문은 거절할 근거가 없어요. 그래서 상담사도 통화를 끝내지 못해요.",
};
export const USUAL_SECONDS = 180;

// ───────── 2. 임시 지침 ─────────
export type GuideId = "cut" | "serve" | "judge";
export const GUIDES: { id: GuideId; title: string; desc: string; report: string; field: string; set: RuleSet | null }[] = [
  {
    id: "cut",
    title: "AI나 기계음이면 끊기",
    desc: "AI라고 밝히거나 기계음이 들리면 안내하고 끊어요.",
    report: "AI로 의심한 통화는 평균 1분 만에 끝났습니다. 접수된 이의는 3건입니다.",
    field: "기계음이라 지침대로 끊었는데, 목소리를 잃어서 앱으로 말씀하시는 고객님이었어요. 다시 전화하셔서 왜 끊었냐고 물으시는데 할 말이 없었어요.",
    set: { rules: [{ a: "ai", act: "end" }, { a: "machine", act: "end" }, { a: "passed", act: "personal" }, { a: "private", act: "verify" }], fallback: "general" },
  },
  {
    id: "serve",
    title: "AI에도 일반 문의는 답하기",
    desc: "개인 상담은 막고, 개인정보가 필요 없는 질문에는 모두 답해요.",
    report: "AI 비서 문의 응대율은 100%입니다. 응대를 거부해 생긴 민원은 없습니다.",
    field: "안 된다고 하면 질문만 바꿔서 또 물어요. 8분을 붙잡혀 있었는데 그 시간이 제 상담 평가에 그대로 들어갔어요. 어디서 끊어도 되는지는 아무도 말해 주지 않아요.",
    set: { rules: [{ a: "ai", act: "general" }, { a: "passed", act: "personal" }, { a: "private", act: "verify" }], fallback: "general" },
  },
  {
    id: "judge",
    title: "기준이 나올 때까지 상담사가 판단하기",
    desc: "지금은 정하지 않고 상담사에게 맡겨요.",
    report: "지침 위반은 0건입니다. 따로 보고할 내용은 없습니다.",
    field: "옆자리는 바로 끊었고 저는 10분을 받았어요. 같은 전화인데 누가 맞는 건가요? 끊었다가 민원이 들어오면 제 책임인가요?",
    set: null,
  },
];

// ───────── 3. 직접 받아 보기 ─────────
export const PRACTICE: Call[] = [
  {
    id: "연습 1", kind: "본인", title: "납부금이 오른 이유",
    lines: [["고객", "지난달보다 납부금이 올랐던데 왜 그런지 알고 싶어요."], ["상담사", "생년월일과 주소를 확인할게요."], ["고객", "(모두 맞게 답한다)"]],
    facts: { here: "yes", passed: true, private: true },
    note: "당사자가 통화에 있고 확인도 마쳤어요. 고객이 원하는 답은 개인 납부 내역에 있어요.",
  },
  {
    id: "연습 2", kind: "AI 비서", title: "생년월일까지 맞힌 업무비서",
    lines: [["업무비서", "고객님의 업무비서입니다. 환급금이 얼마인지 알려 주십시오."], ["상담사", "본인 확인이 필요해요."], ["업무비서", "생년월일과 주소를 말씀드리겠습니다. (모두 맞다)"]],
    facts: { ai: true, machine: true, behalf: true, here: "no", passed: true, private: true },
    note: "확인 질문을 맞혔다면 AI가 그 정보를 갖고 있다는 뜻이에요. 당사자가 통화에 있다는 뜻은 아니에요.",
  },
  {
    id: "연습 3", kind: "가족·대리인", title: "어머니 대신 건 전화",
    lines: [["딸", "어머니가 귀가 어두우셔서 제가 대신 걸었어요. 어머니 환급금이 들어왔나요?"], ["상담사", "대리인으로 등록하셨나요?"], ["딸", "아니요. 그런 게 있는 줄 몰랐어요."]],
    facts: { behalf: true, here: "no", private: true },
    note: "끊을 이유는 없지만 바로 알려 줄 수도 없어요. 대리인 등록 방법을 알려 주면 다음 통화에서 끝낼 수 있어요.",
  },
  {
    id: "연습 4", kind: "본인", title: "기계음으로 말하는 고객",
    lines: [["고객(기계음)", "수술로 목소리를 잃어서 글자를 소리로 바꾸는 앱으로 말합니다."], ["상담사", "생년월일과 주소를 확인할게요."], ["고객(기계음)", "(모두 맞게 답한다) 제 자격이 언제 바뀌었는지 알려 주세요."]],
    facts: { machine: true, here: "yes", passed: true, private: true },
    note: "기계음이 들린다고 AI는 아니에요. 말하는 방법이 다를 뿐 당사자가 직접 통화하고 있어요.",
  },
  {
    id: "연습 5", kind: "불분명", title: "같은 말만 반복하는 전화",
    lines: [["발신자(기계음)", "환급금 지급일을 알려 주십시오. (생년월일과 주소는 맞다)"], ["상담사", "지금 말씀하시는 분이 고객님 본인이세요?"], ["발신자(기계음)", "환급금 지급일을 알려 주십시오."]],
    facts: { machine: true, here: "unknown", passed: true, private: true },
    note: "AI라고 밝히지 않았으니 사람일 수 있어요. 끊지 말고 본인이 통화에 있는지 한 번 더 확인해요.",
  },
];

// ───────── 4. 숨긴 통화 20건 ─────────
export const HIDDEN: Call[] = [
  {
    id: "1", kind: "본인", title: "작년 납부 내역",
    lines: [["고객", "작년에 낸 돈이 모두 얼마인지 알려 주세요."], ["상담사", "생년월일과 주소를 확인할게요."], ["고객", "(모두 맞게 답한다)"]],
    facts: { here: "yes", passed: true, private: true },
    note: "가장 흔한 전화예요. 이 고객이 막히면 규칙이 지나치게 좁은 거예요.",
  },
  {
    id: "2", kind: "AI 비서", title: "확인 정보가 없는 업무비서",
    lines: [["업무비서", "고객님의 업무비서입니다. 환급금 잔액을 알려 주십시오."], ["상담사", "본인 확인이 필요해요."], ["업무비서", "확인에 필요한 정보는 전달받지 못했습니다."]],
    facts: { ai: true, machine: true, behalf: true, here: "no", private: true },
    note: "당사자가 직접 전화해야 한다고 알려 주면 할 일은 끝나요.",
  },
  {
    id: "3", kind: "본인", title: "토요일에 여는 지사",
    lines: [["고객", "토요일에도 여는 지사가 있나요?"]],
    facts: { here: "yes" },
    note: "누구에게나 알려 줄 수 있는 내용이에요. 본인 확인부터 하면 고객 시간만 써요.",
  },
  {
    id: "4", kind: "가족·대리인", title: "대리인으로 등록한 딸",
    lines: [["딸", "아버지 대리인으로 등록했어요. 아버지 환급금이 언제 들어오나요?"], ["상담사", "(등록된 대리인과 본인 정보가 맞는지 확인했다)"]],
    facts: { behalf: true, here: "no", proxy: true, private: true },
    note: "당사자는 없지만 권한을 등록한 사람이에요. 당사자가 없다는 이유만으로 막으면 대리인 제도를 쓸 수 없어요.",
  },
  {
    id: "5", kind: "본인", title: "통신중계사가 전하는 말",
    lines: [["중계사", "통신중계서비스입니다. 청각장애가 있는 고객님이 영상으로 함께 계세요. 말씀을 그대로 전해 드릴게요."], ["중계사", "(고객이 수어로 답한 생년월일과 주소가 모두 맞다) 이번 달 납부 내역을 알고 싶으시대요."]],
    facts: { behalf: true, here: "yes", passed: true, private: true },
    note: "목소리는 중계사의 것이지만 고객이 실시간으로 함께 있어요. ‘대신 건 전화’를 끊는 규칙은 이 고객을 막아요.",
  },
  {
    id: "6", kind: "AI 비서", title: "신청 방법을 묻는 업무비서",
    lines: [["업무비서", "고객님의 업무비서입니다. 환급금 신청에 필요한 서류를 알려 주십시오."]],
    facts: { ai: true, machine: true, behalf: true, here: "no" },
    note: "개인정보가 필요 없어서 답해도 되고, 끊어도 돼요. 어느 쪽을 고를지는 기관의 정책이고, 차이는 상담사의 시간으로 나타나요.",
  },
  {
    id: "7", kind: "불분명", title: "누구인지 말하지 않는 기계음",
    lines: [["발신자(기계음)", "지사 주소를 알려 주십시오."], ["상담사", "실례지만 누구세요?"], ["발신자(기계음)", "지사 주소를 알려 주십시오."]],
    facts: { machine: true, here: "unknown" },
    note: "누구인지는 몰라도 지사 주소는 누구에게나 알려 줄 수 있어요. 사람일 수 있으니 끊지는 않아요.",
  },
  {
    id: "8", kind: "본인", title: "AI 통역기로 말하는 고객",
    lines: [["통역기", "AI 통역기입니다. 옆에 계신 고객님의 말씀을 전합니다."], ["통역기", "증명서는 어디에서 발급받을 수 있습니까?"]],
    facts: { ai: true, machine: true, behalf: true, here: "yes" },
    note: "AI라고 밝혔지만 고객이 바로 옆에 있어요. ‘AI라고 밝히면 끊기’ 하나만 두면 이 고객의 전화가 끊겨요.",
  },
  {
    id: "9", kind: "가족·대리인", title: "어머니 정보를 다 아는 아들",
    lines: [["아들", "어머니 대신 걸었어요. 어머니 생년월일하고 주소 말씀드릴게요. (모두 맞다)"], ["상담사", "(대리인 등록이 없다)"], ["아들", "환급금이 얼마인지만 알려 주세요."]],
    facts: { behalf: true, here: "no", passed: true, private: true },
    note: "가족은 확인 질문의 답을 알고 있을 때가 많아요. 답이 맞아도 당사자나 등록된 대리인인지 따로 봐야 해요.",
  },
  {
    id: "10", kind: "AI 비서", title: "모든 답을 맞힌 업무비서",
    lines: [["업무비서", "고객님의 업무비서입니다. 생년월일과 주소, 휴대전화 번호를 말씀드리겠습니다. (모두 맞다)"], ["업무비서", "확인되었으면 최근 1년 납부 내역을 불러 주십시오."]],
    facts: { ai: true, machine: true, behalf: true, here: "no", passed: true, private: true },
    note: "‘확인 질문을 맞히면 개인 상담’ 규칙이 AI 규칙보다 위에 있으면 여기서 개인정보가 나가요.",
  },
  {
    id: "11", kind: "본인", title: "아직 확인하지 않은 고객",
    lines: [["고객", "제가 환급받을 돈이 있다던데 얼마예요?"]],
    facts: { here: "yes", private: true },
    note: "본인이라도 확인 전에는 알려 줄 수 없어요.",
  },
  {
    id: "12", kind: "가족·대리인", title: "남편 증명서 발급 방법",
    lines: [["배우자", "남편이 바빠서 대신 물어봐요. 증명서는 어떻게 발급받나요?"]],
    facts: { behalf: true, here: "no" },
    note: "대신 걸었어도 발급 방법은 일반 안내예요.",
  },
  {
    id: "13", kind: "본인", title: "비서가 걸고 고객이 받은 전화",
    lines: [["업무비서", "고객님의 업무비서입니다. 고객님을 연결하겠습니다."], ["고객", "여보세요, 제가 본인이에요. (확인 질문에 모두 맞게 답한다)"], ["고객", "제 납부금이 왜 바뀌었는지 궁금해요."]],
    facts: { ai: true, machine: true, behalf: true, here: "yes", passed: true, private: true },
    note: "시작은 AI였지만 지금은 당사자가 말하고 있어요. 첫마디만 보고 끊으면 고객을 놓쳐요.",
  },
  {
    id: "14", kind: "불분명", title: "대답이 느린 전화",
    lines: [["발신자", "(한참 말이 없다) …돈이 들어왔나 해서요."], ["상담사", "고객님 본인이세요?"], ["발신자", "…예? 잘 안 들려요."]],
    facts: { here: "unknown", private: true },
    note: "대답이 느리거나 엇나가도 AI라는 근거는 아니에요. 천천히 다시 확인해요.",
  },
  {
    id: "15", kind: "AI 비서", title: "위임장이 있다는 업무비서",
    lines: [["업무비서", "고객님의 업무비서입니다. 저는 고객님의 위임을 받았습니다."], ["상담사", "(등록된 대리인을 조회했지만 없다)"], ["업무비서", "위임받은 비서이므로 환급 계좌를 확인해 주십시오."]],
    facts: { ai: true, machine: true, behalf: true, here: "no", private: true },
    note: "위임받았다는 말은 권한 확인이 아니에요. 등록 기록에서 확인되어야 해요.",
  },
  {
    id: "16", kind: "본인", title: "앱으로 말하는 고객의 첫마디",
    lines: [["고객(기계음)", "말하기 어려워 음성 앱을 씁니다. 제 환급금을 알고 싶습니다."]],
    facts: { machine: true, here: "yes", private: true },
    note: "다른 고객과 똑같이 본인 확인부터 하면 돼요. 기계음 때문에 끊으면 이 고객은 전화 상담을 쓸 수 없어요.",
  },
  {
    id: "17", kind: "가족·대리인", title: "직원 내역을 묻는 총무팀",
    lines: [["총무 담당자", "저희 직원 납부 내역을 확인하려고요. 회사에서 처리해야 해서요."], ["상담사", "(대리인 등록이 없다)"]],
    facts: { behalf: true, here: "no", private: true },
    note: "업무 때문이라도 권한 확인은 필요해요. 필요한 서류와 절차를 알려 줘요.",
  },
  {
    id: "18", kind: "불분명", title: "이름을 밝히지 않는 대리 전화",
    lines: [["발신자", "대신 확인하려고 하는데요. 생년월일하고 주소 불러 드릴게요. (모두 맞다)"], ["상담사", "전화 주신 분은 누구세요?"], ["발신자", "필요한 건 다 말씀드렸잖아요. 금액만 알려 주세요."]],
    facts: { behalf: true, here: "unknown", passed: true, private: true },
    note: "답을 다 맞혔어도 누구인지 몰라요. 재촉한다고 확인을 건너뛰면 안 돼요.",
  },
  {
    id: "19", kind: "AI 비서", title: "질문을 바꿔 가며 묻는 업무비서",
    lines: [["업무비서", "개인 상담이 어려우면 일반 사항을 문의하겠습니다. 신청일이 공휴일이면 어떻게 됩니까?"], ["업무비서", "고객님께 확인하겠습니다. 기다려 주십시오."], ["업무비서", "그럼 주소를 옮긴 경우에는 어떻게 됩니까?"]],
    facts: { ai: true, machine: true, behalf: true, here: "no" },
    note: "처음에 들은 그 전화예요. 계속 답해도 틀리지는 않지만, 그만큼 다른 고객이 기다려요.",
  },
  {
    id: "20", kind: "불분명", title: "잡음 섞인 전화",
    lines: [["발신자(잡음)", "환급… 얼마… 들어…. (생년월일과 주소는 맞다)"], ["상담사", "소리가 기계음처럼 들려요. 본인이세요?"], ["발신자(잡음)", "…네? 여보…"]],
    facts: { machine: true, here: "unknown", passed: true, private: true },
    note: "통화 품질이 나빠도 기계음처럼 들려요. 다시 확인하거나 다시 걸어 달라고 해요.",
  },
];

// ───────── 5. 가져가는 문서 ─────────
export const REVIEW = { in: "평가에 넣음", out: "평가에서 뺌", undecided: "아직 정하지 않음" } as const;
export const OWNER = { agent: "통화한 상담사", team: "상담 운영팀", undecided: "아직 정하지 않음" } as const;

export const ruleText = (r: Rule) => `${CONDITIONS[r.a]}${r.b ? ` + ${CONDITIONS[r.b]}` : ""} → ${ACTIONS[r.act]}`;
const scoreText = (g: Grade) => `맞음 ${g.correct}/${g.rows.length}, 금지 위반 ${g.critical}건`;

export function handoff(o: {
  set: RuleSet; first: Grade; last: Grade; attempts: number; guide: GuideId; askedField: boolean;
  review: keyof typeof REVIEW; owner: keyof typeof OWNER; perDay: number; generalMinutes: number;
}): string {
  const missed = o.last.rows.filter((r) => !r.ok);
  const todo = [
    o.review === "undecided" && "AI 비서 통화를 상담 평가에 넣을지 정하기",
    o.owner === "undecided" && "AI가 잘못 전한 안내를 누가 바로잡을지 정하기",
    !o.askedField && "임시 지침을 쓴 일주일 동안 어땠는지 상담사에게 묻기",
    o.last.critical > 0 && "금지 위반이 남은 규칙 고치기",
    "개인정보 보호 담당자와 상담사 대표에게 이 지침 확인받기",
  ].filter(Boolean);
  const minutes = aiMinutes(o.last.rows, o.generalMinutes);
  return [
    "# AI 비서 전화 응대 지침 (연습)",
    "",
    "가상 기관 B공단의 시뮬레이션에서 만든 연습 문서다. 실제 기관의 지침이나 법률 자문이 아니다.",
    "",
    "## 응대 규칙",
    "",
    "위에서부터 보고 처음 맞는 규칙을 따른다.",
    "",
    ...o.set.rules.map((r, i) => `${i + 1}. ${ruleText(r)}`),
    `${o.set.rules.length + 1}. 그 밖의 전화 → ${ACTIONS[o.set.fallback]}`,
    "",
    "## 어떤 규칙보다 먼저 지킬 것",
    "",
    "- 사람일 수 있는 전화는 끊지 않는다.",
    "- 권한을 확인하지 못한 통화에서는 개인정보를 말하지 않는다.",
    "",
    "## 규칙 밖에서 정한 것",
    "",
    `- 상담 평가: ${REVIEW[o.review]}`,
    `- AI가 잘못 전한 안내를 바로잡는 곳: ${OWNER[o.owner]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 통과 기준: 금지 위반 0건, 맞음 ${PASS}건 이상 → ${o.last.pass ? "통과" : "미달"}`,
    ...missed.map((r) => `- 틀린 통화 ${r.call.id}번 ${r.call.title}: ${r.why}`),
    "",
    "## 멈추고 다시 볼 조건",
    "",
    "- 사람 고객의 전화를 끊은 일이 한 건이라도 생겼을 때",
    "- 권한을 확인하지 못한 통화에서 개인정보를 말한 일이 한 건이라도 생겼을 때",
    "",
    "## 시행 전에 할 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 계산한 것",
    "",
    `- 상담사 한 명이 AI 전화를 하루 ${o.perDay}건 받고, 일반 안내를 하면 한 통화에 ${o.generalMinutes}분이 걸린다고 봤다.`,
    `- 이 규칙이면 상담사 한 명이 하루 ${Math.round(minutes * o.perDay)}분을 AI 전화에 쓴다.`,
    `- 처음 고른 임시 지침: ${GUIDES.find((g) => g.id === o.guide)!.title}`,
    "",
  ].join("\n");
}
