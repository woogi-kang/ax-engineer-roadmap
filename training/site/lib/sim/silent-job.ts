// "닷새 동안 소식이 없었어요" 시뮬레이션(/ax/sim/silent-job/)의 실행 기록과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-silent-job.test.mjs)가 같은 함수를 써요. 회사, 작업, 사고는 모두 지어낸 것이에요.
// 시각은 첫째 주 월요일 0시부터 센 분(정수)이에요. 실제 날짜 객체는 쓰지 않아요.

export const DAY = 1440;
const DAYS = ["월", "화", "수", "목", "금", "토", "일"];
const at = (day: number, hour: number, min = 0) => day * DAY + hour * 60 + min;
const dayOf = (t: number) => Math.floor(t / DAY);
export const dayName = (day: number) => DAYS[day % 7];
export const clock = (t: number) => `${String(Math.floor((t % DAY) / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")}`;
export const stamp = (t: number) => `${Math.floor(dayOf(t) / 7) + 1}주 ${dayName(dayOf(t))} ${clock(t)}`;
export function span(min: number): string {
  const d = Math.floor(min / DAY), h = Math.floor((min % DAY) / 60), m = min % 60;
  return [d && `${d}일`, h && `${h}시간`, m && `${m}분`].filter(Boolean).join(" ") || "0분";
}

// ───────── 작업과 알림 규칙 ─────────
export type JobId = "hourly" | "nightly" | "weekday";
/** limit: 사고가 생긴 예정 시각부터 이만큼 안에 알아야 해요(가정). */
export type Job = { id: JobId; name: string; when: string; what: string; limit: number; limitText: string };
export const JOBS: readonly Job[] = [
  { id: "hourly", name: "결제 내역 모으기", when: "매시간 정각", what: "결제사에서 지난 한 시간의 결제를 가져와요.", limit: 60, limitText: "1시간 안에" },
  { id: "nightly", name: "정산 파일 만들기", when: "매일 새벽 2시", what: "가맹점에 보낼 돈을 계산해 파일로 만들어요.", limit: 420, limitText: "아침 9시까지" },
  { id: "weekday", name: "입금 확인하기", when: "평일 아침 9시", what: "은행이 준 입금 목록을 정산 금액과 견줘요.", limit: 180, limitText: "낮 12시까지" },
];

export const RULES = {
  fail: "실패하면",
  done: "성공하면",
  silent: "제시간에 소식이 없으면",
  zero: "결과가 0건이면",
} as const;
export type RuleId = keyof typeof RULES;
export const WAITS = [10, 30, 60, 120, 240, 480, 1440] as const;
/** wait: 예정 시각부터 소식(성공이나 실패 기록)을 기다릴 시간(분) */
export type Setting = Record<RuleId, boolean> & { wait: number };
export type Settings = Record<JobId, Setting>;

const same = (s: Setting): Settings => ({ hourly: s, nightly: s, weekday: s });
/** 회사가 지금까지 쓰던 설정. 학습자도 여기서 시작해요. */
export const FAIL_ONLY: Settings = same({ fail: true, done: false, silent: false, zero: false, wait: 60 });
export const ALL_ON: Settings = same({ fail: true, done: true, silent: true, zero: true, wait: 60 });

/** 알림을 받으면 이만큼 뒤에 고친다고 정했어요(가정). 빨리 알수록 망가진 실행이 줄어요. */
export const FIX = 60;
export const DAILY_LIMIT = 2;
export const FALSE_LIMIT = 3;

// ───────── 2주 동안 일어난 일 ─────────
/** fail: 실패를 남김, absent: 시작하지 않음, hang: 시작만 하고 끝나지 않음, empty: 성공이라고 남겼지만 0건 */
export type Kind = "fail" | "absent" | "hang" | "empty";
/** until: 알림이 없으면 이때 다른 사람이 먼저 알려 줘요. found가 그 사람의 말이에요. */
export type Incident = { id: string; job: JobId; kind: Kind; from: number; until: number; title: string; found: string; note: string };
/** slow: 정상이지만 평소보다 늦게 끝난 실행의 [작업, 예정 시각, 걸린 분] */
export type Period = { from: number; end: number; holidays: number[]; slow: [JobId, number, number][]; incidents: Incident[] };

/** 첫 단계에서 여는 지난 이레(화~월). 정산 파일이 목요일부터 다섯 번 비어요. */
export const OPENING: Period = {
  from: at(1, 0), end: at(7, 8, 50), holidays: [], slow: [],
  incidents: [{
    id: "0", job: "nightly", kind: "absent", from: at(3, 2), until: at(7, 8, 50), title: "서버를 바꾸면서 예약이 빠짐",
    found: "가맹점이 정산 파일이 안 보인다고 물어봤어요.", note: "시작하지 않은 작업은 실패 기록도 남기지 않아요.",
  }],
};

export const PRACTICE: Period = {
  from: 0, end: at(14, 0), holidays: [7],
  slow: [
    ["nightly", at(1, 2), 80], ["nightly", at(2, 2), 95], ["nightly", at(9, 2), 72], ["nightly", at(10, 2), 88],
    ["weekday", at(1, 9), 42], ["weekday", at(2, 9), 38], ["weekday", at(4, 9), 51], ["weekday", at(8, 9), 36],
  ],
  incidents: [
    {
      id: "가", job: "hourly", kind: "fail", from: at(1, 15), until: at(3, 10), title: "결제사 점검으로 접속이 끊김",
      found: "고객이 결제했는데 내역이 없다고 물어봤어요.", note: "작업이 돌다가 멈추면 실패 기록이 남아요. 실패 알림이 가장 빨리 알려 주는 사고예요.",
    },
    {
      id: "나", job: "nightly", kind: "empty", from: at(4, 2), until: at(8, 10), title: "빈 파일을 만들고 성공이라고 적음",
      found: "가맹점이 정산 금액이 0원이라고 물어봤어요.", note: "성공은 작업이 끝까지 돌았다는 뜻이에요. 결과가 맞는지는 건수까지 봐야 알 수 있어요.",
    },
    {
      id: "다", job: "weekday", kind: "absent", from: at(9, 9), until: at(11, 15), title: "예약을 켜 둔 노트북이 꺼짐",
      found: "재무 담당자가 입금 표가 그대로라고 물어봤어요.", note: "꺼진 컴퓨터는 실패했다는 말도 못 해요. 바깥에서 시간을 재고 있어야 알 수 있어요.",
    },
    {
      id: "라", job: "hourly", kind: "hang", from: at(11, 22), until: at(13, 11), title: "응답을 기다리다 그대로 멈춤",
      found: "주말에 고객이 결제 내역이 없다고 물어봤어요.", note: "시작 기록만 보면 잘 도는 것 같아요. 끝났다는 소식까지 기다려야 멈춘 것을 알아요.",
    },
  ],
};

export const HIDDEN: Period = {
  from: 0, end: at(14, 0), holidays: [3],
  slow: [
    ["hourly", at(3, 12), 34],
    ["nightly", at(1, 2), 82], ["nightly", at(4, 2), 96], ["nightly", at(5, 2), 71], ["nightly", at(8, 2), 110], ["nightly", at(9, 2), 78],
    ["weekday", at(0, 9), 44], ["weekday", at(2, 9), 52], ["weekday", at(7, 9), 41], ["weekday", at(10, 9), 55], ["weekday", at(11, 9), 47],
  ],
  incidents: [
    {
      id: "1", job: "hourly", kind: "fail", from: at(0, 13), until: at(1, 17), title: "결제사 접속 열쇠의 기한이 끝남",
      found: "고객이 결제 내역이 어제에서 멈췄다고 물어봤어요.", note: "매시간 실패해도 알림은 처음 하나면 충분해요.",
    },
    {
      id: "2", job: "weekday", kind: "fail", from: at(1, 9), until: at(3, 11), title: "은행 비밀번호를 바꾼 뒤 로그인 실패",
      found: "재무 담당자가 이틀째 입금 표가 그대로라고 물어봤어요.", note: "연습 2주에는 이 작업이 실패한 적이 없었어요. 안 겪은 사고의 알림도 켜 둬야 해요.",
    },
    {
      id: "3", job: "nightly", kind: "empty", from: at(2, 2), until: at(6, 11), title: "가맹점 목록이 비어서 0건으로 끝남",
      found: "가맹점이 나흘째 정산이 0원이라고 물어봤어요.", note: "이 작업은 매일 천 건이 넘어요. 0건은 그 자체로 이상한 결과예요.",
    },
    {
      id: "4", job: "weekday", kind: "absent", from: at(4, 9), until: at(7, 14), title: "담당자 계정을 지우면서 예약도 사라짐",
      found: "월요일 오후에 재무 담당자가 물어봤어요.", note: "퇴사한 사람의 계정으로 도는 예약은 계정과 함께 사라져요. 실패 기록은 남지 않아요.",
    },
    {
      id: "5", job: "hourly", kind: "hang", from: at(5, 21), until: at(7, 10), title: "저장 공간이 차서 도중에 멈춤",
      found: "월요일 아침에 고객 문의가 쌓여 있었어요.", note: "토요일 밤에 멈췄어요. 알림이 없으면 주말 내내 아무도 몰라요.",
    },
    {
      id: "6", job: "nightly", kind: "absent", from: at(7, 2), until: at(10, 10), title: "서버를 다시 켠 뒤 예약이 안 켜짐",
      found: "가맹점이 사흘째 파일이 없다고 물어봤어요.", note: "첫 화면에서 본 사고와 같은 모양이에요.",
    },
    {
      id: "7", job: "hourly", kind: "absent", from: at(9, 6), until: at(10, 11), title: "배포하면서 예약 줄이 지워짐",
      found: "고객이 결제 내역이 하루째 없다고 물어봤어요.", note: "매시간 도는 작업은 한 시간만 비어도 뒤가 밀려요. 기다릴 시간도 그만큼 짧아야 해요.",
    },
    {
      id: "8", job: "weekday", kind: "empty", from: at(9, 9), until: at(11, 15), title: "은행 파일의 모양이 바뀌어 한 줄도 못 읽음",
      found: "재무 담당자가 이틀 치 입금이 비었다고 물어봤어요.", note: "쉬는 날의 0건과 이 사고의 0건은 기록만 보면 똑같아요. 알림을 받은 사람이 달력을 봐야 구별돼요.",
    },
    {
      id: "9", job: "nightly", kind: "fail", from: at(12, 2), until: at(13, 10), title: "계산 도중 메모리가 모자라 실패",
      found: "일요일 아침에 가맹점이 물어봤어요.", note: "연습 2주에는 이 작업의 실패가 없었어요. 쓰지 않은 알림이라고 끄면 이런 사고를 놓쳐요.",
    },
  ],
};

// ───────── 실행 기록과 알림 만들기 ─────────
export const STATES = { ok: "성공", zero: "성공, 0건", fail: "실패", absent: "기록 없음", hang: "시작만 함" } as const;
export type State = keyof typeof STATES;
export type Run = { job: JobId; due: number; state: State; end: number | null; count: number | null; incident: string | null };
/** incident가 있으면 진짜 사고를 알린 것이고, excuse가 있으면 정상인데 잘못 울린 까닭이에요. */
export type Alert = { at: number; job: JobId; rule: RuleId; text: string; incident: string | null; excuse: string | null };
export type Tone = "ok" | "wrong" | "never";
export type Row = { incident: Incident; alert: Alert | null; delay: number; tone: Tone; why: string };
export type Check = { ok: boolean; name: string; text: string };
export type Result = {
  runs: Run[]; alerts: Alert[]; rows: Row[]; checks: Check[]; pass: boolean;
  onTime: number; never: number; falses: number; perDay: number; lost: number;
};

/** 그날 예정된 시각들 */
export function slots(job: JobId, day: number): number[] {
  if (job === "hourly") return Array.from({ length: 24 }, (_, h) => at(day, h));
  if (job === "nightly") return [at(day, 2)];
  return day % 7 < 5 ? [at(day, 9)] : [];
}

/** 아무 일이 없을 때 걸리는 시간과 건수. 날짜와 시각만으로 정해서 언제나 같아요. */
function usual(p: Period, job: JobId, due: number): { took: number; count: number } {
  const d = dayOf(due), h = (due % DAY) / 60;
  const slow = p.slow.find(([j, t]) => j === job && t === due)?.[2];
  if (job === "nightly") return { took: slow ?? 36 + ((d * 7) % 15), count: 1100 + ((d * 137) % 400) };
  if (job === "weekday") return { took: slow ?? 12 + ((d * 5) % 13), count: p.holidays.includes(d) ? 0 : 40 + ((d * 17) % 30) };
  const busy = h === 12 || h === 19;
  return { took: slow ?? (busy ? 13 + ((d * 3 + h) % 9) : 3 + ((d * 5 + h * 3) % 5)), count: h === 3 || h === 4 ? 0 : (busy ? 90 : 12) + ((d * 11 + h * 7) % 40) };
}

function record(p: Period, job: JobId, due: number, bad: Incident | undefined): Run {
  const { took, count } = usual(p, job, due);
  const base = { job, due, incident: bad?.id ?? null };
  if (!bad) return { ...base, state: count ? "ok" : "zero", end: due + took, count };
  if (bad.kind === "fail") return { ...base, state: "fail", end: due + 4, count: null };
  if (bad.kind === "empty") return { ...base, state: "zero", end: due + took, count: 0 };
  return { ...base, state: bad.kind === "hang" && due === bad.from ? "hang" : "absent", end: null, count: null };
}

/** 예정 시각을 차례로 훑어 실행 기록과 알림을 만들고, 사고마다 언제 알았는지 재요. */
export function simulate(p: Period, set: Settings): Result {
  const runs: Run[] = [];
  const alerts: Alert[] = [];
  const known = new Map<string, Alert>();
  for (const { id: job } of JOBS) {
    const s = set[job];
    const open = new Set<RuleId>(); // 이미 알렸고 아직 풀리지 않은 까닭
    const tell = (rule: RuleId, time: number, text: string, incident: string | null, excuse: string | null) => {
      if (!s[rule] || open.has(rule) || time >= p.end) return;
      if (rule !== "done") open.add(rule);
      const alert = { at: time, job, rule, text, incident, excuse };
      alerts.push(alert);
      if (rule !== "done" && incident && !known.has(incident)) known.set(incident, alert);
    };
    for (let day = dayOf(p.from); day <= dayOf(p.end); day++) {
      for (const due of slots(job, day)) {
        if (due >= p.end) continue;
        const bad = p.incidents.find((i) => i.job === job && due >= i.from && due < i.until && due < (known.get(i.id)?.at ?? Infinity) + FIX);
        const r = record(p, job, due, bad);
        runs.push(r);
        if (r.end === null || r.end > due + s.wait) {
          // 늦게라도 소식이 온 실행이면 잘못 울린 알림이에요.
          tell("silent", due + s.wait, `${clock(due)} 작업의 소식이 ${span(s.wait)}째 없어요`,
            r.end === null ? r.incident : null, r.end === null ? null : `${clock(r.end)}에 끝났어요. 기다릴 시간보다 오래 걸렸을 뿐이에요.`);
        }
        if (r.end === null) continue;
        open.delete("silent");
        if (r.state === "fail") { tell("fail", r.end, "실패했어요", r.incident, null); continue; }
        open.delete("fail");
        if (r.state === "ok") open.delete("zero");
        tell("done", r.end, `성공, ${r.count!.toLocaleString("ko-KR")}건`, r.incident, null);
        if (r.state === "zero") {
          tell("zero", r.end, "성공했지만 0건이에요", r.incident,
            r.incident ? null : job === "hourly" ? "새벽 3~4시에는 원래 결제가 없어요." : "쉬는 날이라 원래 0건이에요.");
        }
      }
    }
  }
  alerts.sort((a, b) => a.at - b.at);
  const rows = p.incidents.map((i) => judge(i, known.get(i.id) ?? null, set[i.job]));
  const onTime = rows.filter((r) => r.tone === "ok").length;
  const never = rows.filter((r) => r.tone === "never").length;
  const falses = alerts.filter((a) => a.excuse).length;
  const perDay = alerts.length / ((p.end - p.from) / DAY);
  const checks: Check[] = [
    { name: "사고를 모두 제때 알기", ok: onTime === rows.length, text: `사고 ${rows.length}개 가운데 ${onTime}개를 제때 알았어요.${never ? ` ${never}개는 하루가 지나도록 몰랐어요.` : ""}` },
    { name: `알림은 하루 평균 ${DAILY_LIMIT}개까지`, ok: perDay <= DAILY_LIMIT, text: `모두 ${alerts.length}개, 하루 평균 ${perDay.toFixed(1)}개가 왔어요.` },
    { name: `잘못 울린 알림은 ${FALSE_LIMIT}개까지`, ok: falses <= FALSE_LIMIT, text: `정상인데 울린 알림이 ${falses}개예요.` },
  ];
  return { runs, alerts, rows, checks, pass: checks.every((c) => c.ok), onTime, never, falses, perDay, lost: runs.filter((r) => r.incident).length };
}

const jobOf = (id: JobId) => JOBS.find((j) => j.id === id)!;
const MISSED: Record<Kind, string> = {
  fail: "실패 기록은 남았지만 실패 알림이 꺼져 있었어요.",
  absent: "작업이 시작하지 않아서 실패 기록도 없었어요. 소식이 없을 때 울리는 알림도 꺼져 있었어요.",
  hang: "시작만 하고 끝나지 않아서 성공도 실패도 남지 않았어요. 소식이 없을 때 울리는 알림도 꺼져 있었어요.",
  empty: "기록에는 성공이라고 남았어요. 결과가 0건일 때 울리는 알림은 꺼져 있었어요.",
};

function judge(incident: Incident, alert: Alert | null, s: Setting): Row {
  const job = jobOf(incident.job);
  const delay = (alert ? alert.at : incident.until) - incident.from;
  const tone: Tone = !alert || delay >= DAY ? "never" : delay > job.limit ? "wrong" : "ok";
  const why = !alert
    ? `${MISSED[incident.kind]} ${s.done ? "성공 알림은 켜져 있었지만, 사람이 눈치채야 하는 일이라 안 것으로 치지 않아요. " : ""}${incident.found}`
    : tone === "ok"
      ? `‘${RULES[alert.rule]}’ 알림이 ${span(delay)} 만에 울렸어요. 이 작업은 ${job.limitText} 알면 돼요.`
      : `‘${RULES[alert.rule]}’ 알림이 ${span(delay)} 뒤에야 울렸어요. 이 작업은 ${job.limitText} 알아야 해요. 기다릴 시간을 줄여 보세요.`;
  return { incident, alert, delay, tone, why };
}

/** 어느 날 한 작업에 있었던 일을 글로 바꿔요. */
export function dayNotes(r: Result, job: JobId, day: number): string[] {
  const runs = r.runs.filter((x) => x.job === job && dayOf(x.due) === day);
  if (!slots(job, day).length) return ["이 작업은 평일에만 돌아요. 비어 있는 것이 정상이에요."];
  if (!runs.length) return ["아직 예정 시각이 되지 않았어요."];
  const groups: Run[][] = [];
  for (const x of runs) {
    const last = groups.at(-1);
    if (last && last[0].state === x.state) last.push(x);
    else groups.push([x]);
  }
  const lines = groups.map((g) => (g.length > 1 ? `${clock(g[0].due)}부터 ${clock(g.at(-1)!.due)}까지 ${g.length}번: ${STATES[g[0].state]}` : `${clock(g[0].due)} 작업: ${STATES[g[0].state]}`));
  const slowest = runs.filter((x) => x.end !== null && x.state !== "fail").sort((a, b) => b.end! - b.due - (a.end! - a.due))[0];
  if (slowest) lines.push(`${runs.length > 1 ? "가장 오래 걸린 실행은 " : ""}${clock(slowest.due)}에 시작해 ${clock(slowest.end!)}에 끝났어요. ${span(slowest.end! - slowest.due)} 걸렸어요.`);
  return lines;
}

// ───────── 규칙 밖에서 정할 것과 문서 ─────────
export const GUESS = { fine: "괜찮다", stopped: "멈췄다", unknown: "알 수 없다" } as const;
export type Guess = keyof typeof GUESS;
export const WHO = { channel: "팀 채널에만 올린다", duty: "그 주 당번 한 명에게 보낸다", undecided: "아직 정하지 않음" } as const;
export type Who = keyof typeof WHO;
export const NIGHT = { all: "어느 작업이든 바로 깨운다", pay: "결제 내역 모으기만 바로 깨운다", morning: "모두 아침 8시에 모아 본다", undecided: "아직 정하지 않음" } as const;
export type Night = keyof typeof NIGHT;

/** 밤 10시부터 아침 8시까지 온 알림을 어떻게 보느냐에 따라 깨는 횟수와 새로 늦어지는 사고 수가 달라져요. */
export function nightCost(r: Result, plan: Exclude<Night, "undecided">): { wakes: number; late: number } {
  const wakesFor = (job: JobId) => plan === "all" || (plan === "pay" && job === "hourly");
  const isNight = (t: number) => t % DAY >= 22 * 60 || t % DAY < 8 * 60;
  const seen = (t: number) => (t % DAY < 8 * 60 ? dayOf(t) : dayOf(t) + 1) * DAY + 8 * 60;
  return {
    wakes: r.alerts.filter((a) => isNight(a.at) && wakesFor(a.job)).length,
    late: r.rows.filter((x) => x.tone === "ok" && isNight(x.alert!.at) && !wakesFor(x.incident.job) && seen(x.alert!.at) - x.incident.from > jobOf(x.incident.job).limit).length,
  };
}

export const settingText = (s: Setting) =>
  (Object.keys(RULES) as RuleId[]).filter((k) => s[k]).map((k) => (k === "silent" ? `예정 시각부터 ${span(s.wait)} 동안 소식이 없으면` : RULES[k])).join(", ") || "알림 없음";

const scoreText = (r: Result) => `제때 안 사고 ${r.onTime}/${r.rows.length}, 하루가 지나도록 모른 사고 ${r.never}개, 하루 평균 알림 ${r.perDay.toFixed(1)}개, 잘못 울린 알림 ${r.falses}개`;

/** 학습자의 결정으로 채우는 알림 규칙 문서 */
export function handoff(o: { set: Settings; first: Result; last: Result; attempts: number; guess: Record<JobId, Guess>; who: Who; night: Night }): string {
  const cost = o.night === "undecided" ? null : nightCost(o.last, o.night);
  const missed = o.last.rows.filter((r) => r.tone !== "ok");
  const todo = [
    ...missed.map((r) => `${jobOf(r.incident.job).name}: ‘${r.incident.title}’ 같은 사고를 ${jobOf(r.incident.job).limitText} 알도록 알림 고치기`),
    !o.last.checks[1].ok && `알림을 하루 평균 ${DAILY_LIMIT}개 이하로 줄이기`,
    !o.last.checks[2].ok && "정상인데 울리는 알림의 규칙과 기다릴 시간 고치기",
    o.who === "undecided" && "알림을 받을 사람 정하기",
    o.night === "undecided" && "밤에 온 알림을 누가 언제 볼지 정하기",
    cost !== null && cost.late > 0 && `아침에 모아 보면 늦어지는 사고 ${cost.late}개를 받아들일지 정하기`,
    o.set.weekday.zero && "쉬는 날의 0건을 알림에서 뺄지 정하기",
    "실제 실행 기록에서 평소 걸리는 시간을 재고 기다릴 시간 다시 정하기",
    "알림을 보내는 장치가 멈췄을 때 알아챌 방법 정하기",
  ].filter(Boolean);
  return [
    "# 예약 작업 알림 규칙 (연습)",
    "",
    "가상 회사 F핀테크의 시뮬레이션에서 만든 연습 문서다. 작업과 사고, 숫자는 모두 지어낸 것이다.",
    "",
    "## 작업별 알림",
    "",
    ...JOBS.map((j) => `- ${j.name} (${j.when}, 사고는 ${j.limitText} 알아야 함): ${settingText(o.set[j.id])}`),
    "",
    "## 세는 방법",
    "",
    "- 소식은 성공이나 실패 기록을 말한다. 시작했다는 기록은 소식으로 치지 않는다.",
    "- 같은 까닭이 이어지면 처음 한 번만 알린다. 풀렸다가 다시 생기면 새로 알린다.",
    "",
    "## 받을 사람",
    "",
    `- 받는 곳: ${WHO[o.who]}`,
    `- 밤 10시부터 아침 8시: ${NIGHT[o.night]}${cost ? ` (채점한 2주 기준으로 ${cost.wakes}번 깨고, 새로 늦어지는 사고 ${cost.late}개)` : ""}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 사고를 모두 제때 알기, 하루 평균 알림 ${DAILY_LIMIT}개 이하, 잘못 울린 알림 ${FALSE_LIMIT}개 이하 → ${o.last.pass ? "통과" : "미달"}`,
    ...missed.map((r) => `- 놓치거나 늦은 사고 ${r.incident.id}번 ${r.incident.title}: ${r.alert ? `${span(r.delay)} 뒤에 앎` : `알림 없이 ${span(r.delay)} 지남`}`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 처음 판단",
    "",
    "빨간 알림이 없는 채널만 보고 내린 판단이다. 그때 정산 파일 만들기는 닷새째 멈춰 있었다.",
    "",
    ...JOBS.map((j) => `- ${j.name}: ${GUESS[o.guess[j.id]]}`),
    "",
    "## 가정으로 정한 것",
    "",
    `- 알림을 받으면 ${span(FIX)} 뒤에 고친다고 봤다.`,
    "- 작업마다 알아야 하는 시간과 알림 한도는 연습을 위해 정했다.",
    "",
  ].join("\n");
}
