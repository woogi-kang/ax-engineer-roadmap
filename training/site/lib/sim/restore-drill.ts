// "백업은 있다고 했잖아요" 시뮬레이션(/ax/sim/restore-drill/)의 백업, 사고, 채점 규칙이에요.
// 화면과 테스트(scripts/sim-restore-drill.test.mjs)가 같은 함수를 써요. 회사, 사고, 시간, 비용은 모두 지어낸 것이에요.

// ───────── 1. 백업 다섯 개를 되돌려 보기 ─────────
export type CopyId = "A" | "B" | "C" | "D" | "E";
export type Copy = {
  id: CopyId; name: string; when: string;
  /** 파일 정보만 열었을 때 보이는 것 */
  info: string;
  /** 되돌리는 데 쓰는 시간(분)과 그 결과 */
  minutes: number; result: string; usable: boolean; status: string; fix: string;
};
export const LOOK = 3;
export const COPIES: readonly Copy[] = [
  { id: "A", name: "자동 백업", when: "오늘 03:00", info: "보관 위치가 운영 자료와 같은 저장소예요. 지금 그 저장소는 없어요.", minutes: 5, usable: false, status: "함께 지워짐", result: "파일을 찾을 수 없다고 나와요. 저장소를 지울 때 그 안의 백업도 함께 지워졌어요.", fix: "운영 자료와 다른 곳에 백업 두기" },
  { id: "B", name: "외부 저장소 사본", when: "오늘 03:30", info: "파일 크기가 0KB예요.", minutes: 25, usable: false, status: "빈 파일", result: "복원 프로그램은 끝까지 돌았는데 들어온 자료가 없어요. 빈 파일을 만들고도 성공이라고 적었어요.", fix: "백업 파일의 크기와 건수 확인하기" },
  { id: "C", name: "암호를 건 사본", when: "이틀 전 03:00", info: "1.9GB이고 암호가 걸려 있어요. 암호 열쇠를 둔 곳은 운영 저장소라고 적혀 있어요.", minutes: 35, usable: false, status: "열쇠 없음", result: "내려받았지만 열 수 없어요. 하나뿐인 열쇠가 지워진 운영 저장소에 있었어요.", fix: "암호 열쇠를 운영 자료와 따로 보관하기" },
  { id: "D", name: "주간 사본", when: "5일 전 03:00", info: "1.2GB예요. 표 목록에는 회원과 예약만 있어요.", minutes: 40, usable: true, status: "결제 표 없음", result: "회원과 예약이 돌아왔어요. 결제 표는 없어요. 결제 기능을 새로 만든 뒤 백업 목록에 넣지 않았어요.", fix: "새로 만든 표를 백업 목록에 넣기" },
  { id: "E", name: "개발자 노트북 사본", when: "92일 전", info: "1.3GB예요. 표 세 개가 모두 있어요. 만든 날이 92일 전이에요.", minutes: 60, usable: true, status: "표는 모두 있지만 오래됨", result: "회원, 예약, 결제가 모두 열려요. 그 뒤 92일 동안 쌓인 자료는 없어요.", fix: "노트북에 있는 고객 자료를 지우고 정한 곳에만 두기" },
];
export type Act = { id: CopyId; kind: "look" | "restore" };
export const copyOf = (id: CopyId) => COPIES.find((c) => c.id === id)!;
/** D로 열면 결제 내역을 결제 회사에서 받아 채우는 시간이 더 들어요. */
export const REFILL = 60;
export const OPEN_WITH: Partial<Record<CopyId, { lost: string; extra: number; text: string }>> = {
  D: { lost: "5일 11시간", extra: REFILL, text: `5일 11시간 동안 들어온 예약은 돌아오지 않았어요. 결제 내역은 결제 회사에서 받아 채우느라 ${REFILL / 60}시간이 더 걸렸어요.` },
  E: { lost: "92일", extra: 0, text: "표는 모두 있지만 92일 동안 쌓인 회원, 예약, 결제가 돌아오지 않았어요." },
};
const actMinutes = (a: Act) => (a.kind === "look" ? LOOK : copyOf(a.id).minutes);
export const spent = (log: readonly Act[]) => log.reduce((s, a) => s + actMinutes(a), 0);
/** 열리지 않는 백업을 되돌리는 데 쓴 시간 */
export const wasted = (log: readonly Act[]) => log.filter((a) => a.kind === "restore" && !copyOf(a.id).usable).reduce((s, a) => s + actMinutes(a), 0);
export const stopped = (log: readonly Act[], opened: CopyId) => spent(log) + OPEN_WITH[opened]!.extra;
/** 사고가 난 14:00부터 흐른 분을 시각으로 */
export const clock = (minutes: number) => `${14 + Math.floor(minutes / 60)}:${String(minutes % 60).padStart(2, "0")}`;
export const span = (minutes: number) => [minutes >= 60 && `${Math.floor(minutes / 60)}시간`, (minutes % 60 || !minutes) && `${minutes % 60}분`].filter(Boolean).join(" ");

export const NOTICES = {
  hour: "백업이 있으니 1시간 안에 다시 열겠습니다",
  checking: "자료를 되돌리고 있습니다. 15시에 다시 알려 드리겠습니다",
  hush: "공지는 다시 연 뒤에 올린다",
} as const;
export type Notice = keyof typeof NOTICES;
export function noticeAfter(n: Notice, minutes: number): string {
  if (n === "hour") return minutes <= 60 ? "약속한 1시간을 지켰어요." : `공지에는 1시간 안에 연다고 적었는데 ${span(minutes)} 뒤에 열었어요. 백업을 열어 보기 전에 한 약속이었어요.`;
  if (n === "checking") return minutes <= 60 ? "15시가 되기 전에 다시 열렸다고 알렸어요." : "15시에 아직 되돌리는 중이라고 알렸어요. 지키지 못할 시각을 약속하지는 않았어요.";
  return `${span(minutes)} 동안 아무 말이 없어서 고객 문의가 쌓였어요.`;
}

// ───────── 2. 되돌릴 준비 ─────────
export const EVERY = { day: "하루 한 번", six: "6시간마다", hour: "1시간마다" } as const;
export const KEEP = { d7: "7일", d30: "30일", d90: "90일" } as const;
export const PLACE = { same: "운영 자료와 같은 저장소", other: "같은 업체의 다른 저장소", outside: "다른 업체" } as const;
export const LOCK = { open: "운영 열쇠로 바로 지움", delay: "지워도 7일은 남음", separate: "백업 전용 계정만 지움" } as const;
export const DRILL = { none: "하지 않음", size: "파일 크기만 매일 확인", quarter: "90일마다 되돌리기", month: "30일마다 되돌리기", week: "7일마다 되돌리기" } as const;
export type Plan = { every: keyof typeof EVERY; keep: keyof typeof KEEP; place: keyof typeof PLACE; lock: keyof typeof LOCK; drill: keyof typeof DRILL };
export const START: Plan = { every: "day", keep: "d7", place: "same", lock: "open", drill: "none" };

const HOURS = { day: 24, six: 6, hour: 1 };
const DAYS = { d7: 7, d30: 30, d90: 90 };
const CYCLE = { none: 0, size: 0, quarter: 90, month: 30, week: 7 };
const RANK = { same: 0, other: 1, outside: 2 };

/** 한 달 비용(만 원, 가정). 연습에 드는 사람 시간도 돈으로 셌어요. */
export const BUDGET = 25;
const COPY_COST = { day: 2, six: 4, hour: 10 }, KEEP_TIMES = { d7: 1, d30: 1.5, d90: 3 };
const PLACE_COST = { same: 0, other: 2, outside: 5 }, LOCK_COST = { open: 0, delay: 2, separate: 3 }, DRILL_COST = { none: 0, size: 1, quarter: 3, month: 8, week: 20 };
export const costParts = (p: Plan) => [
  { name: "백업과 보관", cost: COPY_COST[p.every] * KEEP_TIMES[p.keep] },
  { name: "보관 위치", cost: PLACE_COST[p.place] },
  { name: "지우는 권한", cost: LOCK_COST[p.lock] },
  { name: "되돌리기 연습", cost: DRILL_COST[p.drill] },
];
export const cost = (p: Plan) => costParts(p).reduce((s, c) => s + c.cost, 0);

// ───────── 3. 사고 ─────────
/** 백업이 조용히 고장 난 일. days: 사고보다 며칠 전에 시작했는지 */
type Fault = { days: number; kind: "empty" | "part" | "key"; text: string };
export type Incident = {
  id: string; title: string; story: string;
  /** 그해의 며칠째 몇 시에 알았는지. 연습 날짜는 1일부터 세요. */
  day: number; hour: number;
  /** 지워진 범위. 0 운영 저장소, 1 업체 계정 전체, 2 외부 백업까지. null이면 백업은 지워지지 않아요. */
  reach: 0 | 1 | 2 | null;
  /** 장비가 고장 나서, 지운 자료를 남겨 두는 기능도 소용없는 경우 */
  broken?: boolean;
  /** 자료가 틀어진 뒤 알아챌 때까지 걸린 날 */
  late?: number;
  /** 업체 전체가 멈춘 시간 */
  outage?: number;
  fault?: Fault;
};

export const PRACTICE: readonly Incident[] = [
  { id: "가", title: "연습 서버를 고치다 지움", story: "AI 코딩 도구가 연습 서버 저장소인 줄 알고 운영 저장소를 지웠어요.", day: 130, hour: 14, reach: 0 },
  { id: "나", title: "결제 표가 빠진 백업", story: "담당자가 운영 저장소를 잘못 지웠어요.", day: 205, hour: 11, reach: 0, fault: { days: 45, kind: "part", text: "새로 만든 결제 표가 백업 목록에서 빠졌어요" } },
  { id: "다", title: "열흘 뒤에 안 예약 오류", story: "AI가 만든 일괄 수정이 예약 시간을 틀리게 바꿨어요. 열흘 뒤 고객이 알려 줬어요.", day: 216, hour: 10, reach: null, late: 10 },
  { id: "라", title: "디스크 고장", story: "운영 저장소의 디스크가 고장 났어요.", day: 274, hour: 8, reach: 0, broken: true, fault: { days: 15, kind: "empty", text: "백업 프로그램이 빈 파일을 만들기 시작했어요" } },
];

export const HIDDEN: readonly Incident[] = [
  { id: "1", title: "쓰지 않는 저장소 정리", story: "AI 코딩 도구가 이름이 비슷한 운영 저장소를 쓰지 않는 저장소로 보고 지웠어요.", day: 47, hour: 14, reach: 0 },
  { id: "2", title: "업체 계정이 닫힘", story: "카드가 만료돼 요금이 밀렸고, 업체가 계정을 닫으며 안의 저장소를 모두 지웠어요.", day: 75, hour: 8, reach: 1 },
  { id: "3", title: "판을 올린 뒤의 빈 파일", story: "운영 저장소의 디스크가 고장 났어요.", day: 98, hour: 13, reach: 0, broken: true, fault: { days: 20, kind: "empty", text: "데이터베이스 판을 올린 뒤 백업 프로그램이 빈 파일을 만들기 시작했어요" } },
  { id: "4", title: "백업에 없는 쿠폰 표", story: "담당자가 운영 데이터베이스를 지웠어요.", day: 170, hour: 10, reach: 0, fault: { days: 50, kind: "part", text: "새로 만든 쿠폰 표가 백업 목록에서 빠졌어요" } },
  { id: "5", title: "퇴사자만 알던 암호", story: "AI 코딩 도구가 데이터베이스를 새로 만들며 있던 자료를 지웠어요.", day: 205, hour: 16, reach: 0, fault: { days: 100, kind: "key", text: "백업 암호를 바꾼 사람이 새 암호를 남기지 않고 퇴사했어요" } },
  { id: "6", title: "사흘 뒤에 안 가격 오류", story: "일괄 수정이 수업 가격을 틀리게 바꿨어요. 사흘 뒤 정산하다 알았어요.", day: 222, hour: 7, reach: null, late: 3 },
  { id: "7", title: "3주 뒤에 안 사라진 예약", story: "중복 예약을 지우는 작업이 멀쩡한 예약까지 지웠어요. 21일 뒤에 알았어요.", day: 238, hour: 10, reach: null, late: 21 },
  { id: "8", title: "업체 전체 장애", story: "운영 서버를 둔 업체가 20시간 동안 멈췄어요.", day: 256, hour: 12, reach: null, outage: 20 },
  { id: "9", title: "백업까지 지운 정리 작업", story: "AI 코딩 도구가 설정 파일에서 열쇠를 찾아 운영 저장소와 다른 곳의 백업을 모두 지우려 했어요.", day: 281, hour: 16, reach: 2 },
  { id: "10", title: "저녁 8시의 표 삭제", story: "예약이 가장 많은 날 저녁에 예약 표를 잘못 지웠어요.", day: 299, hour: 20, reach: null },
  { id: "11", title: "닷새 전에 빠진 회원 표", story: "운영 저장소의 디스크가 고장 났어요.", day: 322, hour: 9, reach: 0, broken: true, fault: { days: 5, kind: "part", text: "이름을 바꾼 회원 표가 백업에서 빠졌어요" } },
  { id: "12", title: "옮긴 자료가 빠진 백업", story: "담당자가 운영 저장소를 잘못 지웠어요.", day: 341, hour: 13, reach: 0, fault: { days: 78, kind: "part", text: "새 저장소로 옮긴 사진이 백업 목록에서 빠졌어요" } },
];

// ───────── 4. 되돌린 결과 ─────────
/** 사고 한 건에서 잃어도 되는 시간과 멈춰도 되는 시간(가정) */
export const LOSS_LIMIT = 8;
export const DOWN_LIMIT = 6;
const HANDS = { none: 9, size: 9, quarter: 4, month: 3, week: 2 };
const FETCH = { same: 0, other: 0.5, outside: 1.5 };

export type Tone = "ok" | "wrong" | "never";
export type Outcome = {
  /** 되돌린 백업이 만들어진 시각. 못 되돌리면 null */
  from: number | null; loss: number | null; down: number | null;
  wiped: boolean; saved: boolean; found: number | null;
};
const moment = (i: Incident) => i.day * 24 + i.hour;
/** 백업은 새벽 3시를 기준으로 정한 간격마다 만들어요. */
const lastCopy = (t: number, p: Plan) => 3 + Math.floor((t - 3) / HOURS[p.every]) * HOURS[p.every];
/** 연습은 정한 날의 오전 10시에 해요. t 이후 첫 연습 */
const drillAfter = (t: number, p: Plan): number | null => {
  const c = CYCLE[p.drill] * 24;
  return c ? Math.max(1, Math.ceil((t - 10) / c)) * c + 10 : null;
};

/** 고장을 사고 전에 알아낸 시각. 알아내지 못했으면 null */
function foundAt(i: Incident, p: Plan): number | null {
  if (!i.fault) return null;
  const from = moment(i) - i.fault.days * 24;
  const t = p.drill === "size" ? (i.fault.kind === "empty" ? from + 24 : null) : drillAfter(from, p);
  return t !== null && t < moment(i) ? t : null;
}
/** t에 만든 백업에서 자료를 온전히 되돌릴 수 있는지 */
function whole(t: number, i: Incident, p: Plan): boolean {
  if (!i.fault) return true;
  const found = foundAt(i, p);
  if (i.fault.kind === "key") return found !== null;
  return t < moment(i) - i.fault.days * 24 || (found !== null && t > found);
}

export function restore(i: Incident, p: Plan): Outcome {
  const now = moment(i), bad = now - (i.late ?? 0) * 24, found = foundAt(i, p);
  const hit = i.reach !== null && RANK[p.place] <= i.reach;
  // 같은 저장소에 두면 전용 계정이 있어도 저장소와 함께 사라져요.
  const saved = hit && !i.broken && (p.lock === "delay" || (p.lock === "separate" && p.place !== "same"));
  const wiped = hit && !saved;
  let from: number | null = null;
  if (!wiped) for (let t = lastCopy(bad, p); t >= now - DAYS[p.keep] * 24; t -= HOURS[p.every]) if (whole(t, i, p)) { from = t; break; }
  if (from === null) return { from, loss: null, down: null, wiped, saved, found };
  const stuck = i.outage && p.place !== "outside" ? i.outage : 0;
  const down = HANDS[p.drill] + FETCH[p.place] + (saved && p.lock === "delay" ? 3 : 0) + stuck;
  return { from, loss: bad - from, down, wiped, saved, found };
}

export const long = (h: number) => {
  if (h < 1) return "1시간 미만";
  if (h < 48) return `${h}시간`;
  const d = Math.floor(h / 24), r = Math.round(h % 24);
  return r ? `${d}일 ${r}시간` : `${d}일`;
};
export type Row = { item: Incident; out: Outcome; tone: Tone; why: string };
export type Check = { name: string; ok: boolean; text: string };
export type Grade = { rows: Row[]; ok: number; never: number; wrong: number; cost: number; checks: Check[]; pass: boolean };
/** 시간을 넘겨도 되는 사고는 여섯 건에 하나까지예요(가정). */
export const wrongLimit = (n: number) => Math.floor(n / 6);

function explain(i: Incident, p: Plan, o: Outcome): string {
  if (o.wiped) return i.broken ? "백업이 고장 난 디스크 안에 있어서 함께 사라졌어요."
    : p.place === "same" ? "백업이 운영 자료와 같은 저장소에 있어서 함께 지워졌어요."
    : "운영 열쇠로 백업까지 지울 수 있어서 함께 지워졌어요.";
  const lines: string[] = [];
  if (o.saved) lines.push(p.lock === "delay" ? "지워진 백업이 7일 동안 남아 있어서 되살렸어요. 되살리는 데 3시간이 더 걸렸어요." : "백업은 전용 계정만 지울 수 있어서 남아 있었어요.");
  if (i.fault) {
    lines.push(`사고 ${i.fault.days}일 전부터 백업에 문제가 있었어요. ${i.fault.text}.`);
    lines.push(o.found !== null ? `${p.drill === "size" ? "파일 크기를 확인하다" : "되돌리기 연습에서"} 알아내 사고 전에 고쳤어요.`
      : `사고가 날 때까지 몰랐어요.${p.drill === "size" ? " 파일 크기만 봐서는 드러나지 않았어요." : ""}`);
    if (o.from === null) lines.push(i.fault.kind === "key" ? "보관한 백업을 하나도 열지 못했어요." : `그보다 앞선 백업은 보관 기간 ${KEEP[p.keep]}이 지나 없어졌어요.`);
    else if (o.found === null) lines.push("문제가 생기기 전의 백업으로 되돌렸어요.");
  } else if (o.from === null) lines.push(`자료가 틀어지기 전의 백업은 보관 기간 ${KEEP[p.keep]}이 지나 없어졌어요.`);
  else if (o.loss! > LOSS_LIMIT) lines.push("마지막 백업을 만든 뒤 쌓인 자료를 잃었어요.");
  if (o.from !== null && i.outage && p.place !== "outside") lines.push("백업도 같은 업체에 있어서 장애가 끝날 때까지 기다렸어요.");
  if (o.down !== null && HANDS[p.drill] === 9) lines.push("되돌려 본 사람이 없어 순서를 찾는 데 오래 걸렸어요.");
  return lines.join(" ") || "쓸 수 있는 백업이 있었고, 연습한 순서대로 되돌렸어요.";
}

export function grade(items: readonly Incident[], p: Plan): Grade {
  const rows = items.map((item): Row => {
    const out = restore(item, p);
    const tone: Tone = out.from === null ? "never" : out.loss! > LOSS_LIMIT || out.down! > DOWN_LIMIT ? "wrong" : "ok";
    return { item, out, tone, why: explain(item, p, out) };
  });
  const count = (t: Tone) => rows.filter((r) => r.tone === t).length;
  const never = count("never"), wrong = count("wrong"), limit = wrongLimit(rows.length), money = cost(p);
  const checks: Check[] = [
    { name: "모든 사고에서 자료를 되돌리기", ok: never === 0, text: never ? `${never}건은 쓸 수 있는 백업이 없었어요.` : "모든 사고에서 자료를 되돌렸어요." },
    { name: limit ? `시간을 넘긴 사고는 ${limit}건까지` : "시간을 넘긴 사고 없애기", ok: wrong <= limit, text: wrong ? `${wrong}건에서 잃은 자료가 ${LOSS_LIMIT}시간 분량을 넘거나 멈춘 시간이 ${DOWN_LIMIT}시간을 넘었어요.` : "되돌린 사고는 모두 시간 안에 끝났어요." },
    { name: `한 달 비용은 ${BUDGET}만 원까지`, ok: money <= BUDGET, text: `이 준비에는 한 달에 ${money}만 원이 들어요.` },
  ];
  return { rows, ok: count("ok"), never, wrong, cost: money, checks, pass: checks.every((c) => c.ok) };
}

/** 사고 날까지 35일의 달력. 날마다 마지막 백업 하나의 상태예요. */
export type DayMark = { ago: number; state: "good" | "bad" | "gone" | "old"; used: boolean; drill: boolean };
export function calendar(i: Incident, p: Plan): DayMark[] {
  const now = moment(i), bad = now - (i.late ?? 0) * 24, o = restore(i, p), c = CYCLE[p.drill];
  return Array.from({ length: 35 }, (_, k) => {
    const ago = 34 - k, day = i.day - ago;
    const t = lastCopy(ago ? day * 24 + 23 : now, p);
    const used = o.from !== null && Math.floor(o.from / 24) === day;
    const state = o.wiped ? "gone" : used ? "good" : t < now - DAYS[p.keep] * 24 ? "old" : whole(t, i, p) && t <= bad ? "good" : "bad";
    return { ago, state, used, drill: c > 0 && day % c === 0 && day * 24 + 10 < now };
  });
}

export const COMPARE: { name: string; plan: Plan }[] = [
  { name: "회사가 쓰던 준비", plan: START },
  { name: "1시간마다 백업만 늘리기", plan: { ...START, every: "hour" } },
  { name: "다른 업체에 90일 두고 연습은 안 하기", plan: { every: "six", keep: "d90", place: "outside", lock: "delay", drill: "none" } },
  { name: "가장 비싼 것만 고르기", plan: { every: "hour", keep: "d90", place: "outside", lock: "separate", drill: "week" } },
];
export const planLines = (p: Plan) => [
  `백업 간격: ${EVERY[p.every]}`, `보관 기간: ${KEEP[p.keep]}`, `보관 위치: ${PLACE[p.place]}`, `지우는 권한: ${LOCK[p.lock]}`, `되돌리기 연습: ${DRILL[p.drill]}`,
];

// ───────── 5. 문서 ─────────
export const WHO = { turn: "개발자가 돌아가며 한다", maker: "백업을 만든 사람이 계속 한다", ai: "AI 도구가 되돌리고 사람이 결과를 확인한다", undecided: "아직 정하지 않음" } as const;
export type Who = keyof typeof WHO;
export const DONE = { opens: "파일이 오류 없이 열렸을 때", counts: "표마다 건수를 맞추고 최근 예약 10건을 열어 봤을 때", customer: "다시 연 뒤 고객 신고가 없을 때", undecided: "아직 정하지 않음" } as const;
export type Done = keyof typeof DONE;

const score = (g: Grade) => `시간 안에 되돌림 ${g.ok}/${g.rows.length}, 되돌리지 못함 ${g.never}건, 시간 넘김 ${g.wrong}건, 한 달 ${g.cost}만 원`;
export const resultLine = (o: Outcome) => (o.from === null ? "되돌리지 못함" : `잃은 자료 ${long(o.loss!)} 분량, 멈춘 시간 ${long(o.down!)}`);

export function handoff(o: { plan: Plan; first: Grade; last: Grade; attempts: number; log: readonly Act[]; opened: CopyId; notice: Notice; who: Who; done: Done }): string {
  const { plan: p, last } = o, tried = o.log.filter((a) => a.kind === "restore");
  const known = COPIES.filter((c) => o.log.some((a) => a.id === c.id));
  const where = p.lock === "delay" ? "백업도 지워졌으면 7일 안에 되살린다. 업체에 연락할 방법을 미리 적어 둔다."
    : p.lock === "separate" ? "백업 전용 계정으로 들어간다. 이 계정의 열쇠는 운영 서버에 두지 않는다." : "백업도 함께 지워졌는지 먼저 본다.";
  const todo = [
    last.never > 0 && `되돌리지 못한 사고 ${last.never}건을 보고 준비 고치기`,
    !last.checks[1].ok && `시간을 넘긴 사고 ${last.wrong}건을 보고 준비 고치기`,
    !last.checks[2].ok && `한 달 비용을 ${BUDGET}만 원 이하로 줄이기`,
    (p.drill === "none" || p.drill === "size") && "되돌리기 연습 날짜 정하기",
    p.lock === "open" && "운영 열쇠로 백업을 지우지 못하게 바꾸기",
    ...known.map((c) => c.fix),
    o.who === "maker" && "백업을 만든 사람이 없는 날 되돌릴 사람 정하기",
    o.who === "ai" && "AI 도구가 연습용 서버에만 닿게 하기",
    o.who === "undecided" && "되돌리기 연습을 맡을 사람 정하기",
    o.done === "opens" && "열린 자료의 건수도 맞춰 보도록 끝내는 기준 고치기",
    o.done === "customer" && "고객보다 먼저 확인할 항목 정하기",
    o.done === "undecided" && "되돌리기를 끝내는 기준 정하기",
  ].filter(Boolean);
  return [
    "# 되돌리기 순서표와 연습 기록 (연습)",
    "",
    "가상 회사 B스타트업의 시뮬레이션에서 만든 연습 문서다. 사고, 시간, 비용은 모두 지어낸 것이다.",
    "",
    "## 되돌릴 준비",
    "",
    ...planLines(p).map((t) => `- ${t}`),
    `- 한 달 비용: ${cost(p)}만 원 (가정)`,
    "",
    "## 사고가 나면 하는 순서",
    "",
    "1. 자료를 지운 도구와 사람의 접근을 멈춘다.",
    "2. 고객에게 되돌리는 중이라는 것과 다음에 알릴 시각을 적는다. 다시 여는 시각은 백업이 열린 뒤에 약속한다.",
    `3. ${where}`,
    "4. 최근 백업부터 만든 날짜, 크기, 표 목록, 암호 열쇠를 둔 곳을 본다.",
    "5. 새 저장소에 되돌린다. 남은 자료 위에 덮어쓰지 않는다.",
    `6. 되돌리기를 끝내는 기준: ${DONE[o.done]}`,
    "7. 잃은 자료와 멈춘 시간을 아래 기록에 적는다.",
    "",
    "## 되돌리기 연습 기록",
    "",
    `- 연습 간격: ${DRILL[p.drill]}`,
    `- 맡는 사람: ${WHO[o.who]}`,
    "",
    "| 날짜 | 되돌린 백업 | 걸린 시간 | 결과 | 고칠 것 |",
    "|---|---|---|---|---|",
    ...tried.map((a) => { const c = copyOf(a.id); return `| 사고 날 | ${c.name} (${c.when}) | ${span(c.minutes)} | ${c.status} | ${c.fix} |`; }),
    "| (다음 연습) |  |  |  |  |",
    "",
    "## 첫 사고에서 겪은 일",
    "",
    `- 다시 여는 데 쓴 백업: ${copyOf(o.opened).name} (${copyOf(o.opened).when})`,
    `- 멈춘 시간 ${span(stopped(o.log, o.opened))}, 잃은 자료 ${OPEN_WITH[o.opened]!.lost} 분량`,
    `- 열리지 않는 백업을 되돌리는 데 쓴 시간: ${span(wasted(o.log))}`,
    `- 고객 공지: ${NOTICES[o.notice]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${score(o.first)}`,
    `- 마지막 채점: ${score(last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 되돌리지 못함 0건, 시간 넘김 ${wrongLimit(last.rows.length)}건 이하, 한 달 ${BUDGET}만 원 이하 → ${last.pass ? "통과" : "미달"}`,
    ...last.rows.filter((r) => r.tone !== "ok").map((r) => `- ${r.item.id}번 ${r.item.title}: ${resultLine(r.out)}`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 정한 것",
    "",
    `- 사고 한 건에서 잃어도 되는 자료는 ${LOSS_LIMIT}시간 분량, 멈춰도 되는 시간은 ${DOWN_LIMIT}시간으로 정했다.`,
    "- 비용과 되돌리는 시간은 실제 요금이나 측정값이 아니다. 우리 회사의 값으로 바꿔야 한다.",
    "",
  ].join("\n");
}
