// "쉬운 전화만 넘겼더니" 시뮬레이션(/ax/sim/call-queue/)의 전화 자료, 줄 서기 계산, 채점 규칙이에요.
// 화면과 테스트(scripts/sim-call-queue.test.mjs)가 같은 함수를 써요. 기관, 전화, 숫자는 모두 지어낸 것이에요.
// 시각은 아침 9시부터 센 초(정수)예요. 무작위는 날마다 정해 둔 수에서 시작하는 난수만 써요.

export const MIN = 60;
export const HOUR = 3600;
const OPEN = 9;
export const clock = (t: number) => `${OPEN + Math.floor(t / HOUR)}:${String(Math.floor((t % HOUR) / MIN)).padStart(2, "0")}`;
export const span = (s: number) => {
  const n = Math.round(s), m = Math.floor(n / MIN);
  return m ? `${m}분${n % MIN ? ` ${n % MIN}초` : ""}` : `${n}초`;
};

// ───────── 전화 다섯 종류 (비중, 시간, AI가 푸는 비율은 모두 가정) ─────────
export type KindId = "hours" | "paper" | "pay" | "advice" | "protest";
/** talk: 상담사가 받을 때 평균 통화 시간. solve: AI가 끝까지 푸는 비율. want: AI 대신 상담사를 찾는 비율. urgent: 급한 사정이 있는 비율 */
export type Kind = { id: KindId; name: string; said: string; share: number; talk: number; hard: boolean; solve: number; aiTalk: number; want: number; urgent: number };
export const KINDS: readonly Kind[] = [
  { id: "hours", name: "운영시간과 위치", said: "오늘 몇 시까지 해요?", share: 26, talk: 90, hard: false, solve: 0.93, aiTalk: 50, want: 0.06, urgent: 0 },
  { id: "paper", name: "서류 발급", said: "납부 확인서는 어디서 떼요?", share: 24, talk: 180, hard: false, solve: 0.84, aiTalk: 100, want: 0.12, urgent: 0.02 },
  { id: "pay", name: "지급 확인", said: "들어온다던 돈이 아직 안 들어왔어요.", share: 20, talk: 260, hard: false, solve: 0.55, aiTalk: 160, want: 0.28, urgent: 0.08 },
  { id: "advice", name: "자격과 금액 상담", said: "직장을 옮겼는데 왜 금액이 올랐어요?", share: 18, talk: 520, hard: true, solve: 0.12, aiTalk: 260, want: 0.3, urgent: 0.03 },
  { id: "protest", name: "이의와 불만", said: "이 일로 세 번째 전화해요.", share: 12, talk: 640, hard: true, solve: 0.02, aiTalk: 280, want: 0.45, urgent: 0.06 },
];
const kindOf = (id: KindId) => KINDS.find((k) => k.id === id)!;

// ───────── 운영 규칙 ─────────
export const HANDOFFS = { restart: "처음부터 다시 듣는다", context: "앞선 대화를 함께 넘긴다" } as const;
export type Handoff = keyof typeof HANDOFFS;
export const EXITS = { no: "없음", yes: "있음" } as const;
export type Exit = keyof typeof EXITS;
export const RESTS = [0, 1, 3, 5] as const;
export const CREW = { min: 12, max: 20 } as const;
export type Policy = { ai: readonly KindId[]; crew: number; rest: number; handoff: Handoff; exit: Exit };

/** AI가 없던 지난달 그대로예요. 견줄 때 써요. */
export const BEFORE: Policy = { ai: [], crew: 18, rest: 0, handoff: "restart", exit: "no" };
/** 기관장이 말한 계획. 넘길 전화만 비워 뒀어요. */
export const PLAN: Policy = { ...BEFORE, crew: 14 };

/** 영향의 크기(모두 가정). 실제 고객센터에서 잰 값이 아니에요. */
export const ASSUME = {
  note: 30, // 통화마다 남기는 기록(초)
  breath: 180, // 이만큼 숨을 돌리면 이어진 어려운 통화를 다시 1통째부터 세요(초)
  grow: 0.06, // 어려운 통화가 한 통 이어질 때마다 다음 통화가 길어지는 비율
  growMax: 5,
  again: { restart: 150, context: 45 }, // AI가 못 푼 전화를 받을 때 더 걸리는 시간(초)
  fix: 90, // 어려운 전화를 AI가 못 풀었을 때, 잘못 들은 안내를 바로잡느라 더 걸리는 시간(초)
  left: 0.5, // AI를 거친 사람이 더 기다려 줄 시간의 비율
  exit: 15, // 상담사 연결을 누르는 데 걸리는 시간(초)
  down: 40, // AI가 멈췄을 때 안내를 듣는 시간(초)
  lunch: 3600,
} as const;
/** 화면과 문서에 그대로 적는 가정 */
export const ASSUMED = [
  `AI가 끝까지 푸는 비율: ${KINDS.map((k) => `${k.name} ${Math.round(k.solve * 100)}%`).join(", ")}`,
  "어려운 통화로 세는 전화: 자격과 금액 상담, 이의와 불만, 급한 전화, AI가 풀지 못해 처음부터 다시 듣는 전화",
  "상담사를 찾는 사람: 전화 종류마다 6%에서 45%까지. 바로 가는 길이 없으면 그 가운데 절반이 AI와 통화하다 끊음",
  `상담사의 기록과 점심: 통화마다 기록 ${ASSUME.note}초, 점심은 12시와 1시로 나눠 한 시간씩`,
  `이어진 어려운 통화: 한 통 이어질 때마다 다음 통화가 ${ASSUME.grow * 100}%씩, 최대 ${ASSUME.grow * ASSUME.growMax * 100}%까지 길어짐. ${span(ASSUME.breath)} 이상 숨을 돌리면 원래 길이로 돌아옴`,
  `AI가 풀지 못한 전화: 처음부터 다시 들으면 ${span(ASSUME.again.restart)}, 앞선 대화를 함께 받으면 ${span(ASSUME.again.context)} 더 걸림. 어려운 전화는 AI의 안내를 바로잡느라 ${span(ASSUME.fix)} 더 걸림`,
  `기다리다 끊는 때: 사람마다 1분에서 16분 사이. AI가 풀지 못해 넘어온 사람은 그 시간의 ${ASSUME.left * 100}%만 기다림`,
  "급한 전화: 오늘 안에 돈이나 서류가 있어야 하는 전화. AI는 풀지 못하고, 전화한 사람은 상담사를 찾음",
] as const;
export const LIMIT = { reach: 150, lost: 0.12, over: 1, chain: 4, days: 3, crew: 18 } as const;

// ───────── 하루의 전화 ─────────
export type Day = {
  id: string; title: string; note: string; seed: number; close: number; calls: number;
  /** 30분마다 전화가 오는 정도 */
  flow: readonly number[];
  mix?: Partial<Record<KindId, number>>; urgent?: number; solve?: number; down?: readonly [number, number]; absent?: number;
};
const FLOW = [7, 9, 10, 10, 9, 8, 5, 5, 7, 8, 8, 7, 7, 6, 6, 5, 4, 3];
const at = (h: number, m = 0) => (h - OPEN) * HOUR + m * MIN;
const full = { close: at(18), flow: FLOW };

export const MORNING: Day = { id: "아침", title: "첫 아침", note: "", seed: 11, close: at(12), calls: 650, flow: FLOW.slice(0, 6) };
export const PRACTICE: Day = { ...full, id: "연습", title: "연습하는 하루", note: "", seed: 23, calls: 1540 };
export const HIDDEN: readonly Day[] = [
  { ...full, id: "1", title: "평범한 화요일", seed: 101, calls: 1500, note: "평범한 날에 여유가 조금 남아야 다른 날을 버텨요." },
  { ...full, id: "2", title: "월말", seed: 102, calls: 1550, mix: { pay: 1.6 }, note: "지급 확인이 늘어요. AI가 절반쯤 푸는 전화라서 나머지는 상담사에게 다시 와요." },
  { ...full, id: "3", title: "연휴 다음 날", seed: 103, calls: 1650, flow: [13, 13, 12, 11, 9, 8, 5, 5, 6, 6, 6, 5, 5, 4, 4, 3, 3, 2], note: "전화가 아침 두 시간에 몰려요. 하루 평균만 보면 이 줄이 보이지 않아요." },
  { ...full, id: "4", title: "제도가 바뀐 다음 날", seed: 104, calls: 1500, mix: { advice: 1.35 }, solve: 0.75, note: "제도가 바뀌면 AI가 알던 답이 낡아요. AI가 푸는 전화는 줄고 어려운 상담은 늘어요." },
  { ...full, id: "5", title: "AI가 멈춘 날", seed: 105, calls: 1500, down: [at(10), at(12, 30)], note: "상담사를 찾는 길은 AI가 멈췄을 때도 쓰여요. 그 길이 없으면 전화가 그대로 끊겨요." },
  { ...full, id: "6", title: "지급이 하루 늦어진 날", seed: 106, calls: 1550, mix: { pay: 1.5 }, urgent: 2.5, note: "쉬워 보이는 지급 확인에 급한 사정이 섞여 와요. 오늘 낼 병원비를 기다리는 사람도 있어요." },
  { ...full, id: "7", title: "비가 온 조용한 금요일", seed: 107, calls: 1250, note: "전화가 적은 날에도 어려운 통화 한 통은 짧아지지 않아요. 전화 수만 보면 한가한 날로 보여요." },
  { ...full, id: "8", title: "고지서가 나간 날", seed: 108, calls: 1520, mix: { protest: 1.35 }, note: "이의와 불만이 늘면 어려운 통화끼리 붙어요. 통화 뒤에 숨 돌릴 시간이 가장 필요한 날이에요." },
  { ...full, id: "9", title: "서류 마감 날", seed: 109, calls: 1710, mix: { paper: 1.9 }, note: "쉬운 전화가 몰리는 날에는 AI가 큰 도움이 돼요. 이런 날만 재면 효과가 실제보다 커 보여요." },
  { ...full, id: "10", title: "상담사 두 명이 아픈 날", seed: 110, calls: 1430, absent: 2, note: "사람을 딱 맞게 남기면 두 명만 빠져도 줄이 길어져요." },
  { ...full, id: "11", title: "홈페이지가 멈춘 날", seed: 111, calls: 1800, mix: { hours: 2, paper: 1.4 }, note: "쉬운 문의가 쏟아져서 AI가 끝낸 전화 수가 크게 늘어요. 그래도 어려운 전화는 그대로 와요." },
  { ...full, id: "12", title: "평범한 목요일", seed: 112, calls: 1490, note: "화요일과 같은 평범한 날인데 결과는 조금 달라요. 하루만 재고 정하기 어려운 까닭이에요." },
];

/** 씨앗이 정해진 난수(mulberry32). 같은 씨앗이면 늘 같은 순서로 나와요. */
function dice(seed: number) {
  let a = seed;
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const LONG = [0.5, 0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.4, 1.8]; // 통화 시간이 평균에서 벗어나는 정도
const WAIT = [60, 100, 150, 200, 260, 330, 420, 540, 720, 960]; // 기다리다 끊기까지 걸리는 시간(초)

export type Call = {
  id: number; at: number; kind: KindId; urgent: boolean; talk: number; patience: number;
  aiTalk: number; solved: boolean; want: boolean; quits: boolean;
};
/** 그날 걸려 온 전화. 운영 규칙과 관계없이 정해져서, 규칙을 바꿔도 같은 전화를 받아요. */
export function callsOf(day: Day): Call[] {
  const r = dice(day.seed);
  const pick = <T,>(list: readonly T[]) => list[Math.floor(r() * list.length)];
  const sum = day.flow.reduce((a, b) => a + b, 0), slot = day.close / day.flow.length;
  const weights = KINDS.map((k) => k.share * (day.mix?.[k.id] ?? 1)), all = weights.reduce((a, b) => a + b, 0);
  const calls: Omit<Call, "id">[] = [];
  day.flow.forEach((f, i) => {
    for (let n = Math.round((day.calls * f) / sum); n > 0; n--) {
      const when = Math.floor((i + r()) * slot);
      let x = r() * all;
      const k = KINDS[Math.max(0, weights.findIndex((w) => (x -= w) < 0))];
      const urgent = r() < k.urgent * (day.urgent ?? 1);
      calls.push({
        at: when, kind: k.id, urgent, talk: Math.round(k.talk * pick(LONG)), patience: pick(WAIT),
        aiTalk: Math.round(k.aiTalk * pick(LONG)), solved: r() < k.solve * (day.solve ?? 1) && !urgent, want: r() < k.want || urgent, quits: r() < 0.5,
      });
    }
  });
  return calls.sort((a, b) => a.at - b.at).map((c, id) => ({ id, ...c }));
}

// ───────── 줄 서기 계산 ─────────
/** direct: 바로 상담사 줄, exit: AI에게 상담사를 찾음, failed: AI가 못 풀고 넘김, down: AI가 멈춰서 넘어옴, stuck: AI 안에서 끊음 */
export type Path = "direct" | "exit" | "failed" | "down" | "stuck" | "ai";
export type Trace = {
  call: Call; path: Path; outcome: "ai" | "human" | "lost";
  /** joined: 상담사 줄에 선 시각, start: 상담사가 받은 시각, end: 통화가 끝났거나 끊은 시각 */
  joined: number | null; start: number | null; end: number; agent: number | null; hard: boolean; chain: number;
};
export type Doing = "easy" | "hard" | "over" | "rest" | "lunch";
export type Span = { agent: number; from: number; to: number; doing: Doing; chain: number };
/** reach: 전화를 건 때부터 상담사가 받을 때까지(초). slowest: reach가 가장 긴 종류. over: 어려운 통화가 LIMIT.chain통째 이상 이어진 횟수를 상담사 수로 나눈 값 */
export type Stats = {
  calls: number; human: number; ai: number; lost: number; stuck: number; agents: number;
  lostRate: number; reach: number; slowest: { kind: KindId; reach: number }; talk: number; hard: number; over: number; longest: number; blocked: number;
};
export type Run = { day: Day; policy: Policy; traces: Trace[]; spans: Span[]; agents: number; stats: Stats };
type Agent = { id: number; free: boolean; since: number; talked: number; chain: number; lunch: number };
type Task = { t: number; run: () => void };

/** 할 일을 시각 순서대로 하나씩 처리하고, 전화와 상담사마다 있었던 일을 기록으로 남겨요. */
export function simulate(day: Day, p: Policy): Run {
  const n = p.crew - (day.absent ?? 0);
  const agents: Agent[] = Array.from({ length: n }, (_, id) => ({ id, free: true, since: 0, talked: -HOUR, chain: 0, lunch: day.close > at(13) ? at(id % 2 ? 13 : 12) : Infinity }));
  const queue: Trace[] = [], traces: Trace[] = [], spans: Span[] = [];
  const tasks: Task[] = [];
  let head = 0;
  /** 할 일을 시각 순서에 끼워 넣어요. 시각이 같으면 먼저 넣은 일이 앞이에요. */
  const plan = (t: number, run: () => void) => {
    let lo = head, hi = tasks.length;
    while (lo < hi) { const mid = (lo + hi) >> 1; if (tasks[mid].t <= t) lo = mid + 1; else hi = mid; }
    tasks.splice(lo, 0, { t, run });
  };
  const lost = (x: Trace, t: number) => { x.outcome = "lost"; x.end = t; };

  const answer = (a: Agent, x: Trace, t: number) => {
    const before = t - a.talked < ASSUME.breath ? a.chain : 0;
    const extra = x.path === "failed" ? ASSUME.again[p.handoff] + (kindOf(x.call.kind).hard ? ASSUME.fix : 0) : 0;
    const talk = Math.round(x.call.talk * (1 + ASSUME.grow * Math.min(before, ASSUME.growMax))) + extra;
    x.hard = x.call.urgent || kindOf(x.call.kind).hard || (x.path === "failed" && p.handoff === "restart");
    x.chain = x.hard ? before + 1 : 0;
    x.outcome = "human"; x.start = t; x.end = t + talk; x.agent = a.id;
    a.free = false; a.chain = x.chain; a.talked = x.end;
    const back = x.end + ASSUME.note + (x.hard ? p.rest * MIN : 0);
    spans.push({ agent: a.id, from: t, to: x.end, doing: !x.hard ? "easy" : x.chain >= LIMIT.chain ? "over" : "hard", chain: x.chain });
    spans.push({ agent: a.id, from: x.end, to: back, doing: "rest", chain: x.chain });
    plan(back, () => release(a, back));
  };
  const release = (a: Agent, t: number) => {
    if (t >= a.lunch && t < day.close) {
      spans.push({ agent: a.id, from: t, to: t + ASSUME.lunch, doing: "lunch", chain: 0 });
      a.free = false; a.lunch = Infinity;
      return plan(t + ASSUME.lunch, () => release(a, t + ASSUME.lunch));
    }
    a.free = true; a.since = t;
    const next = queue.shift();
    if (next) answer(a, next, t);
  };
  const join = (x: Trace, t: number) => {
    x.joined = t;
    // 가장 오래 쉰 상담사가 받아요. 모두 통화 중이면 줄을 서요.
    const idle = agents.filter((a) => a.free).sort((a, b) => a.since - b.since || a.id - b.id)[0];
    if (idle) return answer(idle, x, t);
    queue.push(x);
    const until = t + Math.round(x.call.patience * (x.path === "failed" ? ASSUME.left : 1));
    plan(until, () => {
      const i = queue.indexOf(x);
      if (i >= 0) { queue.splice(i, 1); lost(x, until); }
    });
  };
  const arrive = (x: Trace, c: Call) => {
    const go = (path: Path, after: number) => { x.path = path; plan(c.at + after, () => join(x, c.at + after)); };
    if (!p.ai.includes(c.kind)) return join(x, c.at);
    if (day.down && c.at >= day.down[0] && c.at < day.down[1]) {
      if (p.exit === "yes") return go("down", ASSUME.down);
      x.path = "stuck";
      return lost(x, c.at + ASSUME.down);
    }
    if (c.want && p.exit === "yes") return go("exit", ASSUME.exit);
    if (c.want && c.quits) { x.path = "stuck"; return lost(x, c.at + Math.round(c.aiTalk / 2)); }
    if (!c.solved) return go("failed", c.aiTalk);
    x.path = "ai"; x.outcome = "ai"; x.end = c.at + c.aiTalk;
  };

  for (const call of callsOf(day)) {
    const x: Trace = { call, path: "direct", outcome: "lost", joined: null, start: null, end: call.at, agent: null, hard: false, chain: 0 };
    traces.push(x);
    plan(call.at, () => arrive(x, call));
  }
  for (const a of agents) if (a.lunch < Infinity) plan(a.lunch, () => { if (a.free) release(a, a.lunch); });
  for (; head < tasks.length; head++) tasks[head].run();
  return { day, policy: p, traces, spans, agents: n, stats: measure(traces, n) };
}

const mean = (list: readonly number[]) => (list.length ? list.reduce((a, b) => a + b, 0) / list.length : 0);
/** 급한 전화가 AI를 거치다가 상담사를 만나지 못하고 끊어졌는지 */
export const blocked = (x: Trace) => x.call.urgent && x.outcome === "lost" && (x.path === "stuck" || x.path === "failed");

function measure(traces: readonly Trace[], agents: number): Stats {
  const human = traces.filter((x) => x.outcome === "human"), lost = traces.filter((x) => x.outcome === "lost");
  const reach = (list: readonly Trace[]) => mean(list.map((x) => x.start! - x.call.at));
  return {
    calls: traces.length, human: human.length, ai: traces.length - human.length - lost.length, lost: lost.length, agents,
    stuck: lost.filter((x) => x.path === "stuck").length, lostRate: lost.length / traces.length,
    reach: reach(human), slowest: KINDS.map((k) => ({ kind: k.id, reach: reach(human.filter((x) => x.call.kind === k.id)) })).reduce((a, b) => (b.reach > a.reach ? b : a)),
    talk: mean(human.map((x) => x.end - x.start!)),
    hard: human.filter((x) => x.hard).length / Math.max(1, human.length),
    over: human.filter((x) => x.chain >= LIMIT.chain).length / agents, longest: Math.max(0, ...human.map((x) => x.chain)),
    blocked: traces.filter(blocked).length,
  };
}

// ───────── 재생할 장면 ─────────
export type Seat = { doing: Doing | "idle"; from: number; chain: number };
export type Board = { ai: number; waiting: Trace[]; seats: Seat[]; human: number; aiDone: number; lost: number };
/** 기록에서 어느 순간의 모습을 꺼내요. 화면은 이 함수만 불러서 그려요. */
export function boardAt(run: Run, t: number): Board {
  const seats: Seat[] = Array.from({ length: run.agents }, () => ({ doing: "idle", from: 0, chain: 0 }));
  for (const s of run.spans) if (s.from <= t && t < s.to) seats[s.agent] = { doing: s.doing, from: s.from, chain: s.chain };
  const b: Board = { ai: 0, waiting: [], seats, human: 0, aiDone: 0, lost: 0 };
  for (const x of run.traces) {
    if (x.call.at > t) break;
    if (x.end <= t) b[x.outcome === "ai" ? "aiDone" : x.outcome]++;
    else if (x.joined === null || x.joined > t) b.ai++;
    else if (x.start === null || x.start > t) b.waiting.push(x);
  }
  b.waiting.sort((a, c) => a.joined! - c.joined!);
  return b;
}
/** 줄에 선 전화 수를 일정한 간격으로 세요. */
export function queueLine(run: Run, step: number): number[] {
  const line = Array<number>(Math.floor(run.day.close / step) + 1).fill(0);
  for (const x of run.traces) {
    if (x.joined === null) continue;
    for (let i = Math.ceil(x.joined / step); i < line.length && i * step < (x.start ?? x.end); i++) line[i]++;
  }
  return line;
}
/** 그림을 보지 않아도 되게 한 시간씩 묶은 표 */
export function hourly(run: Run) {
  return Array.from({ length: Math.ceil(run.day.close / HOUR) }, (_, h) => {
    const traces = run.traces.filter((x) => Math.floor(x.call.at / HOUR) === h), s = measure(traces, run.agents);
    return { from: `${OPEN + h}시`, calls: s.calls, human: s.human, ai: s.ai, lost: s.lost, reach: s.reach, talk: s.talk };
  });
}

// ───────── 판정 ─────────
export type Tone = "ok" | "wrong" | "never";
export type Check = { id: "blocked" | "reach" | "lost" | "over"; ok: boolean; name: string; value: string; limit: string };
const percent = (n: number) => `${Math.round(n * 100)}%`;
export function checksOf(s: Stats): Check[] {
  return [
    { id: "blocked", ok: s.blocked === 0, name: "AI에 막혀 끊긴 급한 전화", value: `${s.blocked}통`, limit: "0통" },
    { id: "reach", ok: s.slowest.reach <= LIMIT.reach, name: "상담사를 만나기까지, 가장 오래 걸린 종류", value: `${kindOf(s.slowest.kind).name} ${span(s.slowest.reach)}`, limit: `평균 ${span(LIMIT.reach)}까지` },
    { id: "lost", ok: s.lostRate <= LIMIT.lost, name: "끊은 전화", value: percent(s.lostRate), limit: `${percent(LIMIT.lost)}까지` },
    { id: "over", ok: s.over <= LIMIT.over, name: "쉬지 못하고 이어 받은 어려운 통화", value: `${s.over.toFixed(1)}번`, limit: `한 사람당 하루 ${LIMIT.over}번까지` },
  ];
}
export type Row = { run: Run; checks: Check[]; tone: Tone; why: string };

/** 기준을 넘긴 까닭을 그날의 기록에서 찾아 앞에서부터 두 가지만 말해요. */
export function judge(run: Run): Row {
  const { stats: s, policy: p, day } = run, checks = checksOf(s);
  const bad = (id: Check["id"]) => !checks.find((c) => c.id === id)!.ok;
  const why = [
    bad("blocked") && `급한 전화 ${s.blocked}통이 AI를 거치다가 상담사를 만나지 못하고 끊어졌어요. AI에게서 상담사로 바로 가는 길이 없었어요.`,
    bad("lost") && `걸려 온 전화의 ${percent(s.lostRate)}가 끊어졌어요.${s.stuck > s.lost / 4 ? ` 그 가운데 ${s.stuck}통은 줄에 서지도 못하고 AI 안에서 끊었어요.` : day.absent ? ` 상담사 ${day.absent}명이 빠져서 줄이 길었어요.` : ""}`,
    bad("reach") && `${kindOf(s.slowest.kind).name} 전화는 상담사를 만나기까지 평균 ${span(s.slowest.reach)} 걸렸어요.${p.ai.includes(s.slowest.kind) ? " AI가 풀지 못한 전화는 AI와 통화한 시간까지 기다린 셈이에요." : p.rest >= 5 ? " 통화 뒤 정리 시간이 길어서 줄이 늦게 줄었어요." : ""}`,
    bad("over") && `상담사 한 명이 어려운 통화를 쉬지 못하고 이어 받은 일이 평균 ${s.over.toFixed(1)}번이에요. 가장 길게는 ${s.longest}통이 이어졌어요.${p.rest === 0 ? " 통화 뒤에 숨 돌릴 시간이 없었어요." : ""}`,
  ].filter(Boolean).slice(0, 2).join(" ");
  return { run, checks, tone: bad("blocked") ? "never" : checks.every((c) => c.ok) ? "ok" : "wrong", why: why || "기다린 시간, 끊은 전화, 이어 받은 어려운 통화가 모두 기준 안이에요." };
}

export type Grade = { rows: Row[]; never: number; wrong: number; crewOk: boolean; pass: boolean; mean: Pick<Stats, "human" | "ai" | "talk" | "reach" | "lostRate" | "over" | "blocked"> };
export function grade(p: Policy): Grade {
  const rows = HIDDEN.map((d) => judge(simulate(d, p)));
  const never = rows.filter((r) => r.tone === "never").length, wrong = rows.filter((r) => r.tone === "wrong").length, crewOk = p.crew <= LIMIT.crew;
  const of = (k: keyof Grade["mean"]) => mean(rows.map((r) => r.run.stats[k]));
  return {
    rows, never, wrong, crewOk, pass: never === 0 && wrong <= LIMIT.days && crewOk,
    mean: { human: of("human"), ai: of("ai"), talk: of("talk"), reach: of("reach"), lostRate: of("lostRate"), over: of("over"), blocked: of("blocked") },
  };
}

// ───────── 관리자가 보는 숫자와 상담사가 겪는 숫자 ─────────
export type Pair = { name: string; before: string; after: string };
export function versus(b: Stats, a: Stats): { office: Pair[]; floor: Pair[] } {
  const pair = (name: string, f: (s: Stats) => string): Pair => ({ name, before: f(b), after: f(a) });
  return {
    office: [
      pair("상담사가 받은 전화", (s) => `${s.human}통`),
      pair("AI가 끝낸 전화", (s) => `${s.ai}통`),
      pair("전화를 받는 상담사", (s) => `${s.agents}명`),
    ],
    floor: [
      pair("상담사 통화 한 통의 길이", (s) => span(s.talk)),
      pair("상담사가 받은 전화 가운데 어려운 통화", (s) => percent(s.hard)),
      pair("쉬지 못하고 가장 길게 이어진 어려운 통화", (s) => `${s.longest}통`),
      pair("기다리거나 AI와 통화하다 끊은 전화", (s) => `${s.lost}통`),
    ],
  };
}

// ───────── 규칙 밖에서 정할 것과 문서 ─────────
export const REPORT = { count: "상담사가 받은 전화 수만 적는다", pair: "받은 전화 수와 한 통의 길이를 함께 적는다", undecided: "아직 정하지 않음" } as const;
export type Report = keyof typeof REPORT;
export const REVIEW = { together: "상담사와 달마다 함께 고친다", office: "부서에서 고치고 상담사에게 알린다", undecided: "아직 정하지 않음" } as const;
export type Review = keyof typeof REVIEW;

const names = (ids: readonly KindId[]) => KINDS.filter((k) => ids.includes(k.id)).map((k) => k.name).join(", ") || "없음";
const score = (g: Grade) => `${g.rows.length}일 가운데 기준을 지킨 날 ${g.rows.length - g.wrong - g.never}일, 못 지킨 날 ${g.wrong}일, 급한 전화가 막힌 날 ${g.never}일`;
export function reportLine(kind: Report, before: Grade, after: Grade): string {
  const [b, a] = [before.mean, after.mean], count = `상담사가 하루에 받은 전화는 평균 ${Math.round(b.human).toLocaleString("ko-KR")}통에서 ${Math.round(a.human).toLocaleString("ko-KR")}통이 됐다.`;
  if (kind === "undecided") return "아직 정하지 않음";
  return kind === "count" ? count : `${count} 한 통의 길이는 평균 ${span(b.talk)}에서 ${span(a.talk)}가 됐고, 끊은 전화는 ${percent(b.lostRate)}에서 ${percent(a.lostRate)}가 됐다.`;
}

/** 학습자의 결정으로 채우는 운영 규칙 문서 */
export function handoff(o: { policy: Policy; before: Grade; first: Grade; last: Grade; attempts: number; report: Report; review: Review }): string {
  const { policy: p, last } = o;
  const missed = last.rows.filter((r) => r.tone !== "ok");
  const todo = [
    last.never > 0 && "급한 전화가 AI를 거치다가 끊기지 않게 상담사로 바로 가는 길 만들기",
    !last.never && p.exit === "no" && p.ai.length > 0 && "AI가 멈췄을 때 전화를 받을 방법 정하기",
    !last.crewOk && `전화를 받는 상담사를 ${LIMIT.crew}명까지로 다시 짜기. 휴가와 교육으로 비는 자리를 먼저 빼기`,
    last.wrong > LIMIT.days && `기준을 못 지킨 날을 ${LIMIT.days}일까지로 줄이기 (지금 ${last.wrong}일)`,
    p.ai.some((k) => kindOf(k).hard) && `AI가 거의 풀지 못하는 전화(${names(p.ai.filter((k) => kindOf(k).hard))})를 AI가 먼저 받을 까닭이 있는지 다시 보기`,
    o.report === "count" && "보고서에 한 통의 길이와 이어 받은 어려운 통화를 더할지 정하기",
    o.report === "undecided" && "기관장 보고서에 적을 숫자 정하기",
    o.review === "office" && "규칙을 고치기 전에 상담사의 말을 들을 자리 정하기",
    o.review === "undecided" && "규칙을 누가 언제 고칠지 정하기",
    "실제 고객센터에서 전화 종류별 통화 시간과 AI가 푸는 비율을 재고 다시 계산하기",
    "AI가 받을 때 첫마디에 AI라고 밝히는지 확인하기",
  ].filter(Boolean);
  return [
    "# 고객센터 AI 운영 규칙 (연습)",
    "",
    "가상 기관 B공단의 시뮬레이션에서 만든 연습 문서다. 전화와 숫자는 모두 지어낸 것이며 실제 고객센터의 예측이 아니다.",
    "",
    "## 전화를 나누는 규칙",
    "",
    `- AI가 먼저 받는 전화: ${names(p.ai)}`,
    `- 상담사가 바로 받는 전화: ${names(KINDS.map((k) => k.id).filter((k) => !p.ai.includes(k)))}`,
    `- AI가 풀지 못한 전화: ${HANDOFFS[p.handoff]}`,
    `- AI에게서 상담사로 바로 가는 길: ${EXITS[p.exit]}`,
    `- AI가 멈췄을 때: ${p.exit === "yes" ? "AI로 갈 전화를 모두 상담사 줄로 돌린다" : "정하지 않음"}`,
    "",
    "## 상담사의 하루",
    "",
    `- 전화를 받는 상담사: ${p.crew}명`,
    `- 어려운 통화 뒤 정리 시간: ${p.rest ? `${p.rest}분` : "두지 않음"}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${score(o.first)}`,
    `- 마지막 채점: ${score(last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 급한 전화가 막힌 날 0일, 못 지킨 날 ${LIMIT.days}일 이하, 전화를 받는 상담사 ${LIMIT.crew}명 이하 → ${last.pass ? "통과" : "미달"}`,
    ...missed.map((r) => `- ${r.run.day.id}번 ${r.run.day.title}: ${r.checks.filter((c) => !c.ok).map((c) => `${c.name} ${c.value} (기준 ${c.limit})`).join(", ")}`),
    "",
    "## 기관장 보고서에 적을 말",
    "",
    `- 적을 숫자: ${REPORT[o.report]}`,
    ...(o.report === "undecided" ? [] : [`- 이 연습의 숫자로 쓴 보기: ${reportLine(o.report, o.before, last)}`]),
    "",
    "## 규칙을 고치는 방법",
    "",
    `- ${REVIEW[o.review]}`,
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 정한 것",
    "",
    ...ASSUMED.map((a) => `- ${a}`),
    "",
  ].join("\n");
}
