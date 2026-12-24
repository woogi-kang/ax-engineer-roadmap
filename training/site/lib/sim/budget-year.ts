// "10월에 예산이 떨어졌어요" 시뮬레이션(/ax/sim/budget-year/)의 하루 계산과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-budget-year.test.mjs)가 같은 함수를 써요.
// 기관, 사용량, 단가, 한도는 모두 지어낸 가정이에요. 실제 서비스의 요금이 아니에요. 돈은 모두 원(정수)이에요.

// ───────── 날짜 ─────────
export const DAYS = 365;
const MONTH_LEN = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
const STARTS = MONTH_LEN.map((_, m) => MONTH_LEN.slice(0, m).reduce((a, b) => a + b, 0));
export const dayAt = (month: number, date: number) => STARTS[month - 1] + date - 1;
const MONTH = Array.from({ length: DAYS }, (_, d) => STARTS.filter((s) => s <= d).length - 1);
export const dateText = (d: number) => `${MONTH[d] + 1}월 ${d - STARTS[MONTH[d]] + 1}일`;
export const MONTH_STARTS: readonly number[] = STARTS;

/** 시험과 생활기록부 일이 몰리는 기간. 끝나는 날도 들어가요. */
export const EXAMS: readonly { name: string; from: number; to: number }[] = [
  { name: "1학기 중간", from: dayAt(4, 19), to: dayAt(5, 7) },
  { name: "1학기 기말", from: dayAt(6, 21), to: dayAt(7, 20) },
  { name: "2학기 중간", from: dayAt(10, 11), to: dayAt(10, 29) },
  { name: "2학기 기말", from: dayAt(11, 22), to: dayAt(12, 31) },
];
const EXAM = Array.from({ length: DAYS }, (_, d) => EXAMS.some((e) => d >= e.from && d <= e.to));
/** 이날부터는 돈이 떨어져도 금지로 보지 않아요. */
export const DECEMBER = dayAt(12, 1);
/** 첫 화면의 날짜 */
export const TODAY = dayAt(10, 17);

const vacation = (d: number) => d < dayAt(3, 1) || (d > dayAt(7, 20) && d < dayAt(8, 21));
/** 요일과 방학에 따른 하루의 바쁜 정도. 1월 1일은 월요일이라고 정했어요. */
const BUSY = Array.from({ length: DAYS }, (_, d) => (d % 7 > 4 ? 0.12 : 1) * (vacation(d) ? 0.4 : 1) * (0.92 + ((d * 37) % 17) / 100));

// ───────── 사람과 일 ─────────
export type GroupId = "rare" | "some" | "often" | "allday";
/** chat: 바쁜 날 하루에 보내는 짧은 질문과 초안 요청, record: 시험 기간 하루에 맡기는 시험·생활기록부 일(한 사람) */
export const GROUPS: readonly { id: GroupId; name: string; people: number; chat: number; record: number }[] = [
  { id: "rare", name: "거의 안 쓴 사람", people: 9000, chat: 0.22, record: 0.13 },
  { id: "some", name: "가끔 쓴 사람", people: 4380, chat: 1.6, record: 0.95 },
  { id: "often", name: "자주 쓴 사람", people: 1500, chat: 8.5, record: 3.6 },
  { id: "allday", name: "하루 종일 쓴 사람", people: 120, chat: 100, record: 7.5 },
];
export type TaskId = "short" | "draft" | "record";
export type Model = "small" | "big";
/** 요청 한 건의 값(원). miss: 작은 모델이 끝내지 못하는 비율 */
export const TASKS: readonly { id: TaskId; name: string; small: number; big: number; miss: number }[] = [
  { id: "short", name: "짧은 질문", small: 4, big: 40, miss: 0 },
  { id: "draft", name: "안내문·공문 초안", small: 13, big: 130, miss: 0 },
  { id: "record", name: "시험·생활기록부 일", small: 30, big: 300, miss: 0.25 },
];
const SHORT = 0.65; // 짧은 질문과 초안 가운데 짧은 질문의 비율
const SPREAD = [0.5, 1, 1.5]; // 같은 묶음 안에서도 쓰는 양이 달라서 셋으로 나눠요.

// ───────── 한 해 ─────────
type Factor = (d: number, g: GroupId, t: TaskId) => number;
/** 같은 규칙으로 돌려 볼 한 해. 적지 않은 것은 올해 기록과 같아요. */
export type Year = {
  id: string; title: string; note: string;
  use?: Factor;
  people?: (d: number) => number;
  price?: (d: number, t: TaskId, m: Model) => number;
  /** 한 계정을 여럿이 나눠 쓰면 계정은 줄고 계정마다 쓰는 양이 늘어요. */
  shared?: { group: GroupId; by: number };
  open?: number;
};
/** 올해 기록. 10월 17일 뒤는 1학기 기말만큼 쓴다고 보고 채웠어요. */
export const RECORD: Year = { id: "올해", title: "올해만큼 쓰면", note: "" };
export const MORE: Year = { id: "더", title: "절반 더 쓰면", note: "", use: () => 1.5 };
export const LESS: Year = { id: "덜", title: "절반만 쓰면", note: "", use: () => 0.5 };

const BANDS = GROUPS.flatMap((g) => SPREAD.map((s) => ({ ...g, s })));
const T = TASKS.length;
type Table = { ask: Float64Array; people: Float64Array; small: Float64Array; big: Float64Array };
const tables = new WeakMap<Year, Table>();
/** 하루, 묶음, 일마다 보낼 요청 수와 값을 한 번만 펼쳐 둬요. 규칙만 바꿀 때는 이 표를 다시 써요. */
function table(y: Year): Table {
  const had = tables.get(y);
  if (had) return had;
  const t: Table = { ask: new Float64Array(DAYS * BANDS.length * T), people: new Float64Array(DAYS * BANDS.length), small: new Float64Array(DAYS * T), big: new Float64Array(DAYS * T) };
  for (let d = 0; d < DAYS; d++) {
    const grow = 0.93 + (0.2 * d) / DAYS;
    TASKS.forEach((k, i) => {
      t.small[d * T + i] = k.small * (y.price?.(d, k.id, "small") ?? 1);
      t.big[d * T + i] = k.big * (y.price?.(d, k.id, "big") ?? 1);
    });
    BANDS.forEach((b, j) => {
      const by = y.shared?.group === b.id ? y.shared.by : 1;
      t.people[d * BANDS.length + j] = d < (y.open ?? 0) ? 0 : (b.people / SPREAD.length / by) * (y.people?.(d) ?? 1);
      TASKS.forEach((k, i) => {
        const base = k.id === "record" ? b.record * (EXAM[d] ? 1 : 0.04) : b.chat * (k.id === "short" ? SHORT : 1 - SHORT);
        t.ask[(d * BANDS.length + j) * T + i] = base * b.s * by * BUSY[d] * grow * (y.use?.(d, b.id, k.id) ?? 1);
      });
    });
  }
  tables.set(y, t);
  return t;
}

// ───────── 사용 규칙 ─────────
export const CAPS = [3000, 5000, 10000, 15000, 20000, 30000, 50000, 100000, 0] as const; // 0은 한도 없음
export const BOOSTS = [1, 1.5, 2, 3] as const;
export const WHEN = {
  p50: "예산의 50%를 쓴 날", p80: "예산의 80%를 쓴 날", p90: "예산의 90%를 쓴 날",
  m0: "매달 1일, 계획보다 많이 썼으면", m20: "매달 1일, 계획보다 20% 넘게 썼으면",
} as const;
export type When = keyof typeof WHEN;
export const ACT = { tell: "담당자에게 알리기만 하기", save: "시험·생활기록부 일만 빼고 작은 모델로 바꾸기", half: "모두의 월 한도를 절반으로 줄이기", stop: "모두 멈추기" } as const;
export type Act = keyof typeof ACT;
export type Rules = { budget: number; cap: number; carry: boolean; boost: number; models: Record<TaskId, Model>; when: When; act: Act };

/** 올해 쓰던 규칙. 한도가 없고 모든 일이 큰 모델로 갔어요. */
export const NOW: Rules = { budget: 600_000_000, cap: 0, carry: false, boost: 1, models: { short: "big", draft: "big", record: "big" }, when: "p90", act: "tell" };

export type Cause = "cap" | "half" | "money" | "stop" | "model";
export type Tone = "ok" | "wrong" | "never";
export type Month = { spent: number; left: number; asked: number; blocked: number; capped: number };
export type Result = {
  /** 그날 밤에 남은 돈 */
  left: number[];
  spent: number;
  /** 누가 어떤 일에 쓴 돈인지 */
  cells: Record<GroupId, Record<TaskId, number>>;
  months: Month[];
  /** 모두 멈춘 첫날과 까닭 */
  end: { day: number; why: "money" | "stop" } | null;
  /** 경고 때 하기로 한 일이 돌아간 기간 */
  warned: [from: number, to: number][];
  asked: number; blocked: number; causes: Record<Cause, number>;
};

function run(y: Year, r: Rules, plan: readonly number[] | null): Result {
  const { ask, people, small, big } = table(y);
  const n = BANDS.length;
  const own = new Float64Array(n), extra = new Float64Array(n), carry = new Float64Array(n);
  const hit = new Uint8Array(n);
  const left: number[] = [];
  const none = () => ({ short: 0, draft: 0, record: 0 });
  const cells = { rare: none(), some: none(), often: none(), allday: none() };
  const causes: Record<Cause, number> = { cap: 0, half: 0, money: 0, stop: 0, model: 0 };
  const months: Month[] = MONTH_LEN.map(() => ({ spent: 0, left: 0, asked: 0, blocked: 0, capped: 0 }));
  const warned: [number, number][] = [];
  const share = new Float64Array(n), price = new Float64Array(T), isSmall = TASKS.map(() => false);
  const monthly = r.when[0] === "m", line = Number(r.when.slice(1)) / 100;
  let money = r.budget, end: Result["end"] = null, warn = false, asked = 0, blocked = 0;
  for (let d = 0; d < DAYS; d++) {
    const m = MONTH[d];
    if (d === STARTS[m]) {
      for (let b = 0; b < n; b++) {
        carry[b] = r.carry && d > 0 ? Math.max(0, r.cap - Math.max(0, own[b] - carry[b])) : 0;
        own[b] = extra[b] = hit[b] = 0;
      }
      if (monthly) warn = plan !== null && d > 0 && r.budget - money > plan[d - 1] * r.budget * (1 + line);
    }
    if (!monthly && plan !== null && r.budget - money >= r.budget * line) warn = true;
    if (warn) {
      const last = warned.at(-1);
      if (last && last[1] === d - 1) last[1] = d;
      else warned.push([d, d]);
    }
    const halted = warn && r.act === "stop", half = warn && r.act === "half" ? 0.5 : 1;
    if (halted && !end) end = { day: d, why: "stop" };
    TASKS.forEach((k, i) => {
      isSmall[i] = r.models[k.id] === "small" || (warn && r.act === "save" && k.id !== "record");
      price[i] = isSmall[i] ? small[d * T + i] : big[d * T + i];
    });
    // 한도 안에서 쓸 수 있는 만큼을 먼저 정하고, 모두 더한 값이 남은 돈을 넘으면 같은 비율로 줄여요.
    const closed = halted || end?.why === "money";
    let want = 0;
    for (let b = 0; b < n; b++) {
      const at = (d * n + b) * T;
      const cost = ask[at] * price[0] + ask[at + 1] * price[1] + ask[at + 2] * price[2];
      const bonus = EXAM[d] ? Math.max(0, r.cap * half * (r.boost - 1) - extra[b]) : 0;
      const room = r.cap === 0 ? Infinity : Math.max(0, r.cap * half + carry[b] - own[b]) + bonus;
      share[b] = closed || cost === 0 ? 0 : Math.min(1, room / cost);
      const used = cost * share[b], first = Math.min(used, bonus);
      extra[b] += first;
      own[b] += used - first;
      want += used * people[d * n + b];
      if (!closed && share[b] < 1 && !hit[b] && people[d * n + b]) { hit[b] = 1; months[m].capped += people[d * n + b]; }
    }
    const fit = want > money ? money / want : 1;
    for (let b = 0; b < n; b++) {
      for (let i = 0; i < T; i++) {
        const count = ask[(d * n + b) * T + i] * people[d * n + b];
        const paid = Math.floor(count * share[b] * fit * price[i]);
        money -= paid;
        months[m].spent += paid;
        cells[BANDS[b].id][TASKS[i].id] += paid;
        const got = count * share[b] * fit, miss = isSmall[i] ? got * TASKS[i].miss : 0;
        months[m].asked += count;
        months[m].blocked += count - got + miss;
        if (i !== T - 1 || !EXAM[d]) continue;
        asked += count;
        blocked += count - got + miss;
        causes.model += miss;
        if (closed) causes[halted ? "stop" : "money"] += count;
        else {
          causes[half < 1 ? "half" : "cap"] += count * (1 - share[b]);
          causes.money += count * share[b] * (1 - fit);
        }
      }
    }
    if (fit < 1) {
      end = { day: end?.day ?? d, why: "money" };
      // 원 단위로 자르고 남은 몇십 원은 그날의 마지막 요청에 썼다고 봐요.
      cells.often.short += money;
      months[m].spent += money;
      money = 0;
    }
    left.push(money);
    months[m].left = money;
  }
  return { left, spent: r.budget - money, cells, months, end, warned, asked, blocked, causes };
}

const plans = new Map<string, number[]>();
/** 계획: 이 규칙에서 경고만 빼고 올해 기록을 돌렸을 때, 한 해에 쓸 돈 가운데 그날까지 나가는 비율 */
function planOf(r: Rules): number[] {
  const key = JSON.stringify([r.cap, r.carry, r.boost, r.models]);
  const had = plans.get(key);
  if (had) return had;
  const big = 1e13;
  const free = run(RECORD, { ...r, budget: big, act: "tell" }, null);
  const plan = free.left.map((l) => (big - l) / free.spent);
  if (plans.size > 200) plans.clear();
  plans.set(key, plan);
  return plan;
}
export const simulate = (y: Year, r: Rules): Result => run(y, r, planOf(r));

// ───────── 숨긴 해 열두 가지 ─────────
const examRush: Factor = (d, _g, t) => (EXAM[d] && t === "record" ? 1.6 : 0.7);
export const HIDDEN: readonly Year[] = [
  {
    id: "1", title: "별일 없던 해", use: () => 0.95,
    note: "대부분의 해는 이렇게 지나가요. 불안한 만큼 예산만 얹으면 이런 해마다 큰돈이 남아요.",
  },
  {
    id: "2", title: "3월에 모두가 쓰기 시작한 해", use: (d, g) => (d < dayAt(3, 2) ? 1 : g === "rare" ? 4 : g === "some" ? 1.5 : 1),
    note: "한 사람이 쓰는 양은 적어서 월 한도에는 잘 걸리지 않아요. 사람이 늘어서 커진 돈은 일마다 쓸 모델이나 경고 뒤에 할 일로 줄여야 해요.",
  },
  {
    id: "3", title: "계정 120개가 밤새 돌아간 해", use: (d, g, t) => (g === "allday" && t !== "record" && d >= dayAt(4, 1) ? 30 : 1),
    note: "몇몇 계정에 프로그램을 연결해서 밤에도 요청을 보냈어요. 한도가 없으면 계정 120개가 모두의 돈을 써요.",
  },
  {
    id: "4", title: "큰 모델 값이 오른 해", price: (d, _t, k) => (k === "big" && d >= dayAt(5, 1) ? 1.6 : 1),
    note: "5월부터 큰 모델의 값이 1.6배가 됐어요. 쓰는 사람은 그대로인데 같은 한도로 할 수 있는 일이 줄어요. 값이 바뀌면 한도도 다시 계산해야 해요.",
  },
  {
    id: "5", title: "작은 모델이 없어진 해", price: (d, _t, k) => (k === "small" && d >= dayAt(9, 1) ? 8 : 1),
    note: "9월에 작은 모델의 서비스가 끝나서 8배 비싼 모델로 옮겨 갔어요. 싼 모델 하나만 믿고 줄인 예산은 그 모델이 없어질 때 모자라요.",
  },
  {
    id: "6", title: "학교가 더 들어온 해", people: (d) => (d >= dayAt(3, 1) ? 1.4 : 1),
    note: "3월부터 쓰는 사람이 40% 늘었어요. 한 사람의 한도가 같아도 사람이 늘면 합계는 늘어요. 예산을 요구할 때 몇 명을 기준으로 했는지 적어 둬야 해요.",
  },
  {
    id: "7", title: "기대보다 안 쓴 해", use: () => 0.45,
    note: "한도와 경고는 많이 쓸 때만 움직여요. 덜 쓴 해에는 어떤 규칙도 남는 돈을 줄여 주지 못해요. 남을 때 어떻게 할지는 따로 정해야 해요.",
  },
  {
    id: "8", title: "시험 기간에만 몰린 해", use: examRush,
    note: "평소에는 덜 썼는데 시험 기간의 일은 1.6배였어요. 달마다 똑같은 한도는 꼭 필요한 때에 먼저 걸려요.",
  },
  {
    id: "9", title: "여름 연수에 몰린 해", use: (d) => (d >= dayAt(7, 27) && d <= dayAt(8, 14) ? 14 : 1),
    note: "3주 동안 연수를 하면서 평소의 14배를 썼어요. 잠깐 몰린 사용 때문에 경고가 울려요. 그 뒤에 무엇을 조이느냐에 따라 가을 시험 기간이 달라져요.",
  },
  {
    id: "10", title: "5월에야 문을 연 해", open: dayAt(5, 10),
    note: "계약이 늦어져서 5월 10일에 열었어요. 열지 못한 넉 달 치 돈은 그대로 남아요. 여는 날이 늦으면 요구한 금액도 함께 고쳐야 해요.",
  },
  {
    id: "11", title: "달마다 조금씩 는 해", use: (d) => 0.8 * 1.07 ** (d / 30),
    note: "지난달과 견주면 늘 7%쯤 늘었을 뿐이에요. 그런데 연말에는 연초의 두 배를 넘게 써요. 계획한 돈과 나란히 놓아야 보여요.",
  },
  {
    id: "12", title: "한 계정을 열 명이 나눠 쓴 해", shared: { group: "some", by: 10 },
    note: "가끔 쓰던 사람 열 명이 계정 하나를 같이 썼어요. 나간 돈은 올해와 비슷해도 한도에는 훨씬 빨리 걸려요.",
  },
];

// ───────── 판정 ─────────
export const BLOCK_LIMIT = 0.1;
export const LEFT_LIMIT = 0.35;
export const WRONG_LIMIT = 2;
export const pct = (x: number) => `${Math.round(x * 100)}%`;
/** 기준과 견주는 비율은 소수 한 자리까지 적어요. 10.3%를 10%라고 적으면 왜 떨어졌는지 알 수 없어요. */
const rate = (x: number) => `${Math.round(x * 1000) / 10}%`;
/** 10만 원부터는 만 원 단위로, 그보다 적으면 천 원이나 십 원 단위로 읽어요. */
export function won(n: number): string {
  if (n < 9995) return `${(Math.round(n / 10) * 10).toLocaleString("ko-KR")}원`;
  const near = Math.round(n / (n < 99_500 ? 1000 : 10_000)) * (n < 99_500 ? 1000 : 10_000);
  const eok = Math.floor(near / 1e8), man = Math.floor((near % 1e8) / 10_000), rest = near % 10_000;
  const text = [eok && `${eok}억`, man && `${man.toLocaleString("ko-KR")}만`].filter(Boolean).join(" ");
  return rest ? `${text} ${rest.toLocaleString("ko-KR")}원` : `${text} 원`;
}
export const count = (n: number) => (n >= 9950 ? `${(Math.round(n / 1000) / 10).toLocaleString("ko-KR")}만 건` : `${Math.round(n).toLocaleString("ko-KR")}건`);
export const groupOf = (id: GroupId) => GROUPS.find((g) => g.id === id)!;
export const taskOf = (id: TaskId) => TASKS.find((t) => t.id === id)!;
export const groupSum = (r: Result, g: GroupId) => TASKS.reduce((n, t) => n + r.cells[g][t.id], 0);
export const taskSum = (r: Result, t: TaskId) => GROUPS.reduce((n, g) => n + r.cells[g.id][t], 0);

export type Check = { ok: boolean; name: string; text: string };
export type Judged = { tone: Tone; checks: Check[]; why: string; blockedRate: number; leftRate: number };

const CAUSE: Record<Cause, (r: Rules, x: Result) => string> = {
  cap: (r) => `월 한도 ${won(r.cap)}에 걸린 일이 가장 많았어요.`,
  half: () => "경고 뒤에 한도를 절반으로 줄여서 걸린 일이 가장 많았어요.",
  money: (_r, x) => `${dateText(x.end!.day)}에 돈이 떨어진 뒤로 막힌 일이 가장 많았어요.`,
  stop: (_r, x) => `${dateText(x.end!.day)}에 경고가 울려 모두 멈춘 뒤로 막힌 일이 가장 많았어요.`,
  model: () => "작은 모델이 긴 자료를 끝내지 못한 일이 가장 많았어요.",
};
/** 돈이 어디로 몰렸는지. 적은 사람이 40% 넘게 썼으면 사람을, 아니면 일을 말해요. */
function heaviest(x: Result): string {
  const few = groupOf("allday"), share = groupSum(x, few.id) / x.spent;
  if (share > 0.4) return `쓴 돈의 ${pct(share)}를 ‘${few.name}’ ${few.people}명이 썼어요.`;
  const top = TASKS.reduce((a, b) => (taskSum(x, b.id) > taskSum(x, a.id) ? b : a));
  return `쓴 돈의 ${pct(taskSum(x, top.id) / x.spent)}가 ${top.name}에 나갔어요.`;
}

/** 한 해의 결과를 세 가지 기준으로 봐요. 12월 전에 모두 멈춘 해는 금지예요. */
export function judge(r: Rules, x: Result): Judged {
  const blockedRate = x.asked ? x.blocked / x.asked : 0, leftRate = x.left[DAYS - 1] / r.budget;
  const never = x.end !== null && x.end.day < DECEMBER, tight = blockedRate > BLOCK_LIMIT, loose = leftRate > LEFT_LIMIT;
  const checks: Check[] = [
    { ok: !never, name: "12월까지 버티기", text: x.end ? `${dateText(x.end.day)}에 ${x.end.why === "money" ? "돈이 떨어짐" : "모두 멈춤"}` : "연말까지 돌아감" },
    { ok: !tight, name: `막힌 시험 일 ${pct(BLOCK_LIMIT)}까지`, text: `${rate(blockedRate)} 막힘` },
    { ok: !loose, name: `남는 돈 ${pct(LEFT_LIMIT)}까지`, text: `${rate(leftRate)} 남음 (${won(x.left[DAYS - 1])})` },
  ];
  const cause = (Object.keys(CAUSE) as Cause[]).reduce((a, b) => (x.causes[b] > x.causes[a] ? b : a));
  const rang = x.warned[0]?.[0];
  const why = never
    ? `${dateText(x.end!.day)}에 ${x.end!.why === "money" ? "돈이 떨어져" : "경고가 울려"} 모두 멈췄어요. ${heaviest(x)}${x.end!.why === "money" ? (rang !== undefined && rang <= x.end!.day ? ` 경고는 ${dateText(rang)}에 울렸어요.` : " 그때까지 경고는 울리지 않았어요.") : ""}`
    : [
        tight && `시험·생활기록부 일 ${count(x.asked)} 가운데 ${rate(blockedRate)}인 ${count(x.blocked)}이 막혔어요. ${CAUSE[cause](r, x)}`,
        loose && `예산의 ${rate(leftRate)}인 ${won(x.left[DAYS - 1])}이 남았어요.`,
      ].filter(Boolean).join(" ") || (x.end
        ? `${dateText(x.end.day)}에 ${x.end.why === "money" ? "돈이 떨어졌어요" : "모두 멈췄어요"}. 그래도 막힌 시험·생활기록부 일은 ${rate(blockedRate)}라서 기준 안이에요.`
        : `연말에 ${won(x.left[DAYS - 1])}이 남았고, 막힌 시험·생활기록부 일은 ${rate(blockedRate)}였어요.`);
  return { tone: never ? "never" : tight || loose ? "wrong" : "ok", checks, why, blockedRate, leftRate };
}

export type Row = Judged & { year: Year; result: Result };
export type Grade = { rows: Row[]; ok: number; wrong: number; never: number; pass: boolean };
export function grade(r: Rules): Grade {
  const rows = HIDDEN.map((year) => { const result = simulate(year, r); return { year, result, ...judge(r, result) }; });
  const n = (t: Tone) => rows.filter((x) => x.tone === t).length;
  return { rows, ok: n("ok"), wrong: n("wrong"), never: n("never"), pass: n("never") === 0 && n("wrong") <= WRONG_LIMIT };
}

// ───────── 10월 17일에 고른 일 ─────────
export const OCTOBER = {
  stop: { title: "모두 멈추기", desc: "서비스를 닫고 내년 1월에 다시 열어요." },
  ask: { title: "추가 예산 요청하기", desc: "모자란 만큼 요청하고, 승인될 때까지 기다려요." },
  part: { title: "일부만 열기", desc: "다른 사업에서 5,000만 원을 빌려 시험·생활기록부 일만 열어요." },
} as const;
export type October = keyof typeof OCTOBER;
export const WAIT = 30;
const LENT = 50_000_000;
/** 10월 17일부터 연말까지 다시 계산해요. need는 추가로 필요한 돈, until은 빌린 돈이 떨어진 날이에요. */
export function october(act: October): { asked: number; blocked: number; need: number; until: number | null } {
  const { ask, people, big } = table(RECORD);
  let asked = 0, blocked = 0, need = 0, money = LENT, until: number | null = null;
  for (let d = TODAY; d < DAYS; d++) {
    let record = 0, cost = 0, recordCost = 0;
    for (let b = 0; b < BANDS.length; b++) for (let i = 0; i < T; i++) {
      const n = ask[(d * BANDS.length + b) * T + i] * people[d * BANDS.length + b], paid = n * big[d * T + i];
      cost += paid;
      if (i === T - 1) { record += n; recordCost += paid; }
    }
    let done = 0;
    if (act === "ask" && d >= TODAY + WAIT) { need += cost; done = 1; }
    if (act === "part" && until === null) {
      done = Math.min(1, money / recordCost);
      money -= recordCost * done;
      if (done < 1) until = d;
    }
    if (EXAM[d]) { asked += record; blocked += record * (1 - done); }
  }
  return { asked, blocked, need: Math.round(need), until };
}

// ───────── 규칙 밖에서 정할 것과 문서 ─────────
export const WHO = { one: "교육정보과 담당자 한 명", pair: "교육정보과와 예산 담당자가 매달 함께", undecided: "아직 정하지 않음" } as const;
export type Who = keyof typeof WHO;
export const SPARE = { give: "남을 돈을 먼저 알리고 돌려준다", open: "잘 못 쓰던 학교를 도와 더 쓰게 한다", rush: "12월에 몰아서 쓴다", undecided: "아직 정하지 않음" } as const;
export type Spare = keyof typeof SPARE;
export const MODEL = { small: "작은 모델", big: "큰 모델" } as const;
export const capText = (cap: number) => (cap ? `${won(cap)}어치` : "없음");

/** 골라 두어도 달라지는 것이 없는 경고라면 까닭을 말해요. */
export function idle(r: Rules): string | null {
  if (r.act === "half" && r.cap === 0) return "월 한도가 없어서 절반으로 줄일 것이 없어요.";
  if (r.act === "save" && r.models.short === "small" && r.models.draft === "small") return "짧은 질문과 초안이 이미 작은 모델이라 바뀌는 것이 없어요.";
  return null;
}

export function ruleLines(r: Rules): string[] {
  return [
    `한 사람의 월 한도: ${capText(r.cap)}`,
    r.cap > 0 && `남은 한도: ${r.carry ? "다음 달까지 넘김" : "넘기지 않음"}`,
    r.cap > 0 && `시험·생활기록부 기간의 한도: ${r.boost === 1 ? "평소와 같음" : `평소의 ${r.boost}배`}`,
    ...TASKS.map((t) => `${t.name}: ${MODEL[r.models[t.id]]}`),
    `경고: ${WHEN[r.when]} ${ACT[r.act]}`,
  ].filter((x) => x !== false);
}
const scoreText = (g: Grade) => `맞음 ${g.ok}, 틀림 ${g.wrong}, 금지 ${g.never}`;

/** 학습자의 결정으로 채우는 운영비 요구서와 사용 규칙 */
export function handoff(o: { rules: Rules; first: { rules: Rules; grade: Grade }; last: Grade; attempts: number; october: October; who: Who; spare: Spare }): string {
  const r = o.rules, record = simulate(RECORD, r), bad = o.last.rows.filter((x) => x.tone !== "ok");
  const todo = [
    ...bad.map((x) => `‘${x.year.title}’: ${x.tone === "never" ? "12월까지 돈이 남도록 규칙 고치기" : x.checks[1].ok ? "돈이 많이 남을 때 할 일 정하기" : "시험·생활기록부 일이 덜 막히도록 예산과 한도 고치기"}`),
    r.cap === 0 && "한 계정이 한 달에 쓸 수 있는 한도 정하기",
    r.act === "tell" && "경고를 받은 뒤에 할 일 정하기",
    r.act === "stop" && "모두 멈추는 대신 먼저 줄일 일 정하기",
    r.models.draft === "small" && "작은 모델이 쓴 안내문 초안을 고치는 데 드는 시간 재기",
    o.who === "undecided" && "매달 남은 돈을 볼 사람 정하기",
    o.spare === "undecided" && "돈이 많이 남을 때 할 일 정하기",
    o.spare === "rush" && "12월에 몰아 쓸 지출이 정말 필요한지 따로 검토하기",
    "실제 계약의 단가와 청구 단위로 다시 계산하기",
    "계정별 사용 기록을 내려받아 요청 수와 종류 확인하기",
  ].filter((x) => x !== false);
  return [
    "# 내년 AI 운영비 요구서와 사용 규칙 (연습)",
    "",
    "가상 기관 C교육청의 시뮬레이션에서 만든 연습 문서다. 사용량, 단가, 한도는 모두 가정이고 실제 서비스의 요금이 아니다.",
    "",
    "## 요구액",
    "",
    `- 내년 AI 사용료: ${won(r.budget)} (올해 ${won(NOW.budget)})`,
    `- 계산 근거: 올해 기록을 이 규칙으로 돌리면 ${won(record.spent)}을 쓰고 ${won(record.left[DAYS - 1])}이 남는다.`,
    "- 기준 인원: 15,000명",
    "",
    "## 사용 규칙",
    "",
    ...ruleLines(r).map((l) => `- ${l}`),
    "",
    "## 돈을 보는 방법",
    "",
    `- 매달 남은 돈을 보는 사람: ${WHO[o.who]}`,
    `- 7월에 많이 남을 것 같을 때: ${SPARE[o.spare]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first.grade)} (요구액 ${won(o.first.rules.budget)})`,
    `- 마지막 채점: ${scoreText(o.last)} (요구액 ${won(r.budget)}, ${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 금지 0, 틀림 ${WRONG_LIMIT} 이하 → ${o.last.pass ? "통과" : "미달"}`,
    ...bad.map((x) => `- ${x.tone === "never" ? "금지" : "틀림"} ${x.year.id}번 ${x.year.title}: ${x.checks.filter((c) => !c.ok).map((c) => c.text).join(", ")}`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 10월 17일의 판단",
    "",
    `- 돈이 떨어진 날 고른 일: ${OCTOBER[o.october].title}`,
    "",
    "## 가정으로 정한 것",
    "",
    "- 10월 17일 뒤의 기록은 앞선 시험 기간만큼 쓴다고 보고 채웠다.",
    `- 작은 모델은 ${taskOf("record").name}의 ${pct(taskOf("record").miss)}를 끝내지 못한다고 봤다.`,
    "- 12월 전에 모두 멈춘 해를 금지로 본 것과 나머지 기준은 연습을 위해 정했다.",
    "",
  ].join("\n");
}
