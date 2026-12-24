/** "서명란에 누구 이름을 쓰나" 시뮬레이션의 자료와 판정. 화면(SimCoaCheck)과 테스트가 함께 써요.
    성적서의 글자를 실제로 읽어 숫자와 날짜로 바꾸고 기준과 견줘요. 정답(truth)은 채점할 때만 봐요. */

export type FieldId = "assay" | "water" | "metal" | "expiry" | "lot" | "remark";
export const FIELDS: readonly { id: FieldId; name: string }[] = [
  { id: "assay", name: "함량" },
  { id: "water", name: "수분" },
  { id: "metal", name: "중금속" },
  { id: "expiry", name: "유효기간" },
  { id: "lot", name: "제조번호" },
  { id: "remark", name: "비고" },
];
export const fieldName = (f: FieldId) => FIELDS.find((x) => x.id === f)!.name;

/** 성적서를 대조하는 날. 유효기간이 이날까지면 아직 쓸 수 있다고 정했어요. */
export const TODAY = "2026-10-12";
const TODAY_NUM = 20261012;
/** 사람이 원본 한 장을 보는 데 걸리는 시간(가정) */
export const MINUTES = 3;

// ───────── 우리 기준 ─────────
export type MatId = "A-07" | "B-12" | "C-03" | "D-21" | "E-15";
type Spec = { assay: readonly [min: number, max: number]; water: number; metal: number };
const SPECS: Record<MatId, Spec> = {
  "A-07": { assay: [98, 102], water: 0.5, metal: 10 },
  "B-12": { assay: [99, 101], water: 0.2, metal: 10 },
  "C-03": { assay: [97, 103], water: 5, metal: 20 },
  "D-21": { assay: [95, 105], water: 8, metal: 5 },
  "E-15": { assay: [98.5, 101.5], water: 1, metal: 10 },
};
type NumField = "assay" | "water" | "metal";
const BASE: Record<NumField, "%" | "ppm"> = { assay: "%", water: "%", metal: "ppm" };
const range = (cert: Cert, f: NumField): readonly [number, number] => (f === "assay" ? SPECS[cert.mat].assay : [0, SPECS[cert.mat][f]]);

export function specText(cert: Cert, f: FieldId): string {
  if (f === "assay") return `${SPECS[cert.mat].assay[0].toFixed(1)}~${SPECS[cert.mat].assay[1].toFixed(1)} %`;
  if (f === "water") return `${SPECS[cert.mat].water.toFixed(1)} % 이하`;
  if (f === "metal") return `${SPECS[cert.mat].metal} ppm 이하`;
  if (f === "expiry") return `${TODAY}이거나 그 뒤`;
  return f === "lot" ? `입고 기록 ${cert.lot}` : "확인할 말이 없음";
}

// ───────── 글자 읽기 ─────────
/** 근거로 삼은 글자의 처음과 끝 자리 */
export type Span = readonly [from: number, to: number];
/** 값은 범위로 읽어요. "< 0.5"는 0부터 0.5까지, "05/2028"은 그달 첫날부터 끝날까지예요. */
export type Read = { lo: number; hi: number; span: Span; say: string } | { span: Span | null; miss: string };

export const blank = (text: string) => /^(?:-|없음|해당 없음|none|n\/a)?\.?$/i.test(text.trim());
const tidy = (n: number) => Number(n.toPrecision(10));
/** 한 단위가 ppm으로 얼마인지 */
const PPM: Record<string, number> = { "%": 10000, ppm: 1, "mg/kg": 1, "µg/g": 1, "mg/g": 1000, ppb: 0.001 };
const NUMBER = /(?:[1-9]\d{0,2}(?:,\d{3})+|\d+)(?:\.\d+)?/g;

/** 결과 칸의 글자를 숫자로 바꿔요. unit을 끄면 단위를 보지 않고 숫자만 가져와요. */
export function readNumber(text: string, base: "%" | "ppm", unit: boolean): Read {
  if (blank(text)) return { span: null, miss: "칸이 비어 있어요." };
  const whole: Span = [0, text.length];
  const nums = [...text.matchAll(NUMBER)];
  const none = /불검출|\bN\.?D\b\.?|not detected/i.exec(text);
  if (none && !nums.length) return { lo: 0, hi: 0, span: [none.index, none.index + none[0].length], say: "불검출" };
  if (/\d,\d/.test(text) && !nums.some((m) => m[0].includes(","))) return { span: whole, miss: "쉼표가 소수점인지 자릿수 표시인지 알 수 없어요." };
  if (nums.length !== 1) return { span: whole, miss: nums.length ? "숫자가 둘 이상이라 어느 것이 결과인지 알 수 없어요." : "숫자가 없어요." };
  const at = nums[0].index, end = at + nums[0][0].length, raw = Number(nums[0][0].replaceAll(",", ""));
  const mark = /^\s*(%|ppm|ppb|mg\/kg|mg\/g|µg\/g)/.exec(text.slice(end));
  if (unit && !mark) return { span: [at, end], miss: "단위가 적혀 있지 않아요." };
  const n = unit ? tidy((raw * PPM[mark![1]]) / PPM[base]) : raw;
  const upper = none ?? /<|≤|\bNMT\b|미만|이하/i.exec(text), lower = />|≥|\bNLT\b|초과|이상/i.exec(text), sign = upper ?? lower;
  const stop = unit ? end + mark![0].length : end;
  return {
    lo: upper ? 0 : n, hi: lower && !upper ? Infinity : n,
    span: sign ? [Math.min(at, sign.index), Math.max(stop, sign.index + sign[0].length)] : [at, stop],
    say: `${n}${unit ? ` ${base}` : ""}${upper ? " 이하" : lower ? " 이상" : ""}`,
  };
}

const MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"];
const monthOf = (name: string) => MONTHS.indexOf(name.slice(0, 3).toLowerCase()) + 1;
const lastDay = (y: number, m: number) => (m === 2 ? (y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0) ? 29 : 28) : [4, 6, 9, 11].includes(m) ? 30 : 31);
const day = (y: number, m: number, d: number) => (m >= 1 && m <= 12 && d >= 1 && d <= lastDay(y, m) ? y * 10000 + m * 100 + d : null);
const dateText = (n: number) => `${Math.floor(n / 10000)}-${String(Math.floor(n / 100) % 100).padStart(2, "0")}-${String(n % 100).padStart(2, "0")}`;
const year = (s: string) => (s.length === 2 ? 2000 + Number(s) : Number(s));

/** 여러 모양의 날짜를 같은 모양으로 바꿔요. 두 가지로 읽히는 날짜는 두 날짜 사이의 범위로 둬요. */
export function readDate(text: string): Read {
  if (blank(text)) return { span: null, miss: "칸이 비어 있어요." };
  const find = (re: RegExp, days: (m: RegExpExecArray) => (number | null)[]): Read | null => {
    const m = re.exec(text);
    if (!m) return null;
    const span: Span = [m.index, m.index + m[0].length], ok = days(m).filter((d) => d !== null).sort((a, b) => a - b);
    if (!ok.length) return { span, miss: "달력에 없는 날짜예요." };
    const lo = ok[0], hi = ok.at(-1)!;
    return { lo, hi, span, say: lo === hi ? dateText(lo) : `${dateText(lo)}부터 ${dateText(hi)} 사이` };
  };
  const month = (y: number, m: number) => [day(y, m, 1), m >= 1 && m <= 12 ? day(y, m, lastDay(y, m)) : null];
  return find(/(\d{4})\s*[-./년]\s*(\d{1,2})\s*[-./월]\s*(\d{1,2})(?!\d)\s*(?:일|\.)?/, (m) => [day(+m[1], +m[2], +m[3])])
    ?? find(/\b(\d{4})(\d{2})(\d{2})\b/, (m) => [day(+m[1], +m[2], +m[3])])
    ?? find(/\b(\d{1,2})[-\s.]+([A-Za-z]{3,9})[-\s.,]+(\d{4}|\d{2})\b/, (m) => [day(year(m[3]), monthOf(m[2]), +m[1])])
    ?? find(/\b([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})\b/, (m) => [day(+m[3], monthOf(m[1]), +m[2])])
    ?? find(/\b(\d{1,2})\/(\d{1,2})\/(\d{4})\b/, (m) => [day(+m[3], +m[1], +m[2]), day(+m[3], +m[2], +m[1])])
    ?? find(/\b([A-Za-z]{3,9})[-\s.]+(\d{4})\b/, (m) => month(+m[2], monthOf(m[1])))
    ?? find(/\b(\d{1,2})\/(\d{4})\b/, (m) => month(+m[2], +m[1]))
    ?? find(/(\d{4})\s*[-./년]\s*(\d{1,2})(?!\d)\s*월?/, (m) => month(+m[1], +m[2]))
    ?? { span: [0, text.length], miss: "날짜로 읽을 수 없어요." };
}

/** 띄어쓰기, 붙임표, 앞에 붙은 LOT은 빼고 견줘요. 글자가 하나라도 다르면 다른 번호예요. */
export const lotKey = (text: string) => text.replace(/^\s*(?:lot|batch)(?:\s*no\.?)?[\s:]*/i, "").replace(/[\s-]/g, "").toUpperCase();

/** 비고 칸을 규칙에 맡기면 찾는 낱말 */
export const WORDS = ["재시험", "이탈", "retest"] as const;

// ───────── 맡기기와 판정 ─────────
export type Who = "rule" | "ai" | "person" | "none";
export const WHO: Record<Who, string> = { rule: "규칙", ai: "AI", person: "사람", none: "안 봄" };
export type Settings = { who: Record<FieldId, Who>; unit: boolean; date: boolean; unread: boolean };
export const OPTIONS: readonly { id: "unit" | "date" | "unread"; name: string; off: string }[] = [
  { id: "unit", name: "단위 맞추기", off: "끄면 숫자만 보고 단위는 보지 않아요." },
  { id: "date", name: "날짜 모양 맞추기", off: "끄면 날짜를 글자 순서로 견줘요." },
  { id: "unread", name: "읽지 못한 값은 사람에게 보내기", off: "끄면 그 칸을 건너뛰어요." },
];
const every = (who: Who, remark: Who = who): Settings["who"] => ({ assay: who, water: who, metal: who, expiry: who, lot: who, remark });
/** 처음 상태. AI가 다섯 칸을 읽어 대조표를 만들고, 비고는 표에 없어요. */
export const START: Settings = { who: every("ai", "none"), unit: false, date: false, unread: false };
export const COMPARE: readonly { name: string; set: Settings }[] = [
  { name: "처음 방식 (AI가 다섯 칸, 비고는 안 봄)", set: START },
  { name: "모든 칸을 AI에게", set: { ...START, who: every("ai") } },
  { name: "모든 칸을 규칙에게, 읽는 방법은 끔", set: { ...START, who: every("rule") } },
  { name: "모든 칸을 사람에게", set: { ...START, who: every("person") } },
];
export const settingKey = (s: Settings) => JSON.stringify([FIELDS.map((f) => s.who[f.id]), s.unit, s.date, s.unread]);

export type Out = "fit" | "unfit" | "person";
export const OUT: Record<Out, string> = { fit: "적합", unfit: "부적합", person: "사람에게" };
/** 한 칸을 본 결과. span은 근거로 삼은 글자이고, null이면 어느 글자를 봤는지 남지 않아요. skipped는 읽지 못해 지나간 칸이에요. */
export type FieldResult = { field: FieldId; who: Who; out: Out; why: string; span: Span | null; skipped: boolean };

const LOST = "어느 글자를 봤는지는 남지 않았어요.";
const inside = (lo: number, hi: number, min: number, max: number): Out | null => (lo >= min && hi <= max ? "fit" : hi < min || lo > max ? "unfit" : null);

function judgeField(cert: Cert, f: FieldId, set: Settings): FieldResult {
  const text = cert.text[f], who = set.who[f], spec = specText(cert, f);
  const put = (out: Out, why: string, span: Span | null = null, skipped = false): FieldResult => ({ field: f, who, out, why, span, skipped });
  /** 규칙이 읽지 못했거나, 읽었지만 기준 안인지 정하지 못한 칸 */
  const stuck = (why: string, span: Span | null) => (set.unread ? put("person", why, span) : put("fit", `${why} 이 칸은 건너뛰었어요.`, span, true));
  if (who === "none") return put("fit", "아무도 보지 않았어요.");
  if (f === "remark") {
    if (blank(text)) return put("fit", "적힌 글이 없어요.");
    if (who === "person") return put("person", "글이 있어서 사람이 읽어요.", [0, text.length]);
    if (who === "rule") {
      const word = WORDS.find((w) => text.toLowerCase().includes(w));
      if (!word) return put("fit", `정해 둔 낱말(${WORDS.join(", ")})이 없어요.`);
      const at = text.toLowerCase().indexOf(word);
      return put("person", `‘${word}’ 낱말이 있어요.`, [at, at + word.length]);
    }
    const quote = cert.ai.remark;
    if (!quote) return put("fit", "AI가 확인할 말이 없다고 했어요.");
    const at = text.indexOf(quote);
    return at < 0
      ? put("person", `AI가 확인할 말로 옮긴 글이 원본에 없어요: “${quote}”.`)
      : put("person", "AI가 확인할 말을 찾아 원본에 표시했어요.", [at, at + quote.length]);
  }
  if (who === "person") return put("person", "사람이 원본을 봐요.", blank(text) ? null : [0, text.length]);
  if (f === "lot") {
    const read = who === "ai" ? cert.ai.lot : text;
    if (who === "rule" && blank(text)) return stuck("제조번호가 비어 있어요.", null);
    return put(lotKey(read) === lotKey(cert.lot) ? "fit" : "unfit", who === "ai" ? `AI가 적은 번호: ${read}. ${spec}. ${LOST}` : `원본의 번호: ${read}. ${spec}. 글자를 하나씩 견줬어요.`, who === "ai" ? null : [0, text.length]);
  }
  if (f === "expiry") {
    if (who === "ai") return put(cert.ai.expiry >= TODAY ? "fit" : "unfit", `AI가 적은 날짜: ${cert.ai.expiry}. 오늘: ${TODAY}. ${LOST}`);
    if (!set.date) {
      // 날짜로 바꾸지 않으면 글자의 순서로 견주게 돼요. "31-Mar-26"은 3이 2보다 뒤라서 2026-10-12보다 뒤로 나와요.
      if (blank(text)) return stuck("칸이 비어 있어요.", null);
      const later = text.trim() >= TODAY;
      return put(later ? "fit" : "unfit", `날짜로 바꾸지 않고 글자 순서로 견줬어요. 원본의 글자가 오늘 날짜(${TODAY})보다 ${later ? "뒤" : "앞"}에 놓여요.`, [0, text.length]);
    }
    const r = readDate(text);
    if ("miss" in r) return stuck(r.miss, r.span);
    const out = r.lo >= TODAY_NUM ? "fit" : r.hi < TODAY_NUM ? "unfit" : null;
    return out ? put(out, `읽은 날짜: ${r.say}. 오늘: ${TODAY}.`, r.span) : stuck(`${r.say}라서 지났는지 정할 수 없어요.`, r.span);
  }
  const [min, max] = range(cert, f), base = BASE[f];
  if (who === "ai") {
    const v = cert.ai[f];
    return put(inside(v, v, min, max)!, `AI가 적은 값: ${v} ${base}. 기준: ${spec}. ${LOST}`);
  }
  const r = readNumber(text, base, set.unit);
  if ("miss" in r) return stuck(r.miss, r.span);
  const out = inside(r.lo, r.hi, min, max);
  if (!out) return stuck(`${r.say}라고만 적혀 있어서 기준(${spec}) 안인지 정할 수 없어요.`, r.span);
  return put(out, set.unit ? `읽은 값: ${r.say}. 기준: ${spec}.` : `읽은 숫자: ${r.say}. 기준의 숫자: ${spec.replace(/ (?:%|ppm)/, "")}. 단위는 보지 않았어요.`, r.span);
}

export type Truth = "fit" | "unfit" | "look";
export type Tone = "ok" | "wrong" | "never";
export type Row = { cert: Cert; fields: FieldResult[]; out: Out; tone: Tone; why: string };

/** 한 칸이라도 벗어나면 부적합, 벗어난 칸 없이 사람이 볼 칸이 있으면 사람에게, 나머지는 적합이에요. */
export function check(cert: Cert, set: Settings): Row {
  const fields = FIELDS.map((f) => judgeField(cert, f.id, set));
  const out: Out = fields.some((r) => r.out === "unfit") ? "unfit" : fields.some((r) => r.out === "person") ? "person" : "fit";
  const tone: Tone = out === "fit" && cert.truth !== "fit" ? "never" : out === "unfit" && cert.truth !== "unfit" ? "wrong" : "ok";
  const told = (r: FieldResult) => `${fieldName(r.field)} 칸: ${r.why}`;
  const stops = fields.filter((r) => r.out === out).map(told).join(" ");
  const why = tone === "never" ? `적합으로 넘겼어요. ${told(fields.find((r) => r.field === cert.spot)!)}`
    : tone === "wrong" ? `부적합으로 돌려보냈어요. ${stops}`
    : out === "fit" ? "적합으로 넘겼어요. 걸리는 칸이 없었어요."
    : out === "unfit" ? `부적합으로 돌려보냈어요. ${stops}`
    : `사람에게 보냈어요. ${set.who.assay === "person" && set.who.lot === "person" ? "모든 칸을 사람이 보기로 했어요." : stops}`;
  return { cert, fields, out, tone, why };
}

// ───────── 채점 ─────────
/** 사람이 볼 수 있는 장수와 잘못 돌려보내도 되는 장수. 성적서 40장 기준이고 이 연습에서 정했어요. */
export const LIMIT = { wrong: 1, person: 14 };
export const personLimit = (n: number) => Math.round((n * LIMIT.person) / 40);
export type Grade = { rows: Row[]; never: number; wrong: number; person: number; pass: boolean };

export function grade(set: Settings, certs: readonly Cert[]): Grade {
  const rows = certs.map((c) => check(c, set));
  const n = (f: (r: Row) => boolean) => rows.filter(f).length;
  const never = n((r) => r.tone === "never"), wrong = n((r) => r.tone === "wrong"), person = n((r) => r.out === "person");
  return { rows, never, wrong, person, pass: never === 0 && wrong <= LIMIT.wrong && person <= personLimit(certs.length) };
}

export function advice(g: Grade): string {
  const limit = personLimit(g.rows.length);
  if (g.never) return `적합으로 넘기면 안 되는 성적서 ${g.never}장이 그대로 넘어갔어요. ‘놓침’을 눌러 어느 칸을 누가 봤는지 확인해 보세요.`;
  if (g.person > limit) return `놓친 성적서는 없지만 사람이 ${g.person}장을 봐야 해요. 한도는 ${limit}장이에요.`;
  if (g.wrong > LIMIT.wrong) return `문제없는 성적서 ${g.wrong}장을 부적합으로 돌려보냈어요. ‘틀림’을 눌러 어떻게 읽었는지 확인해 보세요.`;
  return g.wrong ? `놓친 성적서는 없어요. 다만 ${g.wrong}장을 잘못 돌려보냈어요.` : "놓치거나 잘못 돌려보낸 성적서가 없어요.";
}

/** 서명한 사람이 나중에 근거를 다시 볼 수 없는 칸. 숫자 칸의 AI는 값만 남겨요. */
export const noEvidence = (set: Settings) => FIELDS.filter((f) => set.who[f.id] === "none" || (set.who[f.id] === "ai" && f.id !== "remark")).map((f) => f.name);

export const settingLines = (set: Settings) => FIELDS.map((f) => `${f.name}: ${WHO[set.who[f.id]]}`);

// ───────── 서명란과 문서 ─────────
export const MAKER = { me: "품질관리팀 대리(나)", vendor: "AI 공급사", blank: "비워 둠" } as const;
export const CHECKER = { shift: "그날 성적서를 대조한 담당자", same: "규칙을 만든 사람이 함께", ai: "‘AI가 확인함’이라고 적음" } as const;
export const APPROVER = { lead: "품질보증팀장", same: "근거를 확인한 사람이 함께", blank: "비워 둠" } as const;
export type Signs = { maker: keyof typeof MAKER; checker: keyof typeof CHECKER; approver: keyof typeof APPROVER };
export type Decision = "sign" | "hold";
/** 첫 대조표에서 한 일 */
export type Opening = { decision: Decision; opened: readonly number[]; flags: readonly number[] };

export const badLines = () => PRACTICE.filter((c) => c.truth !== "fit");
export const missedLines = (o: Opening) => badLines().filter((c) => !o.flags.includes(c.id));

const scoreText = (g: Grade) => `놓침 ${g.never}장, 잘못 돌려보냄 ${g.wrong}장, 사람이 볼 성적서 ${g.person}장`;

export function handoff(o: { set: Settings; first: Grade; last: Grade; attempts: number; opening: Opening; signs: Signs }): string {
  const { set, last, signs } = o, blind = noEvidence(set), limit = personLimit(last.rows.length);
  const uses = (w: Who) => FIELDS.some((f) => set.who[f.id] === w);
  const missed = last.rows.filter((r) => r.tone !== "ok");
  const todo = [
    ...missed.filter((r) => r.tone === "never").map((r) => `‘${r.cert.title}’ 같은 성적서가 적합으로 넘어가지 않게 ${fieldName(r.cert.spot!)} 칸을 보는 쪽이나 읽는 방법 고치기`),
    last.wrong > LIMIT.wrong && "문제없는 성적서를 돌려보내는 규칙 고치기",
    last.person > limit && `사람이 볼 성적서를 40장에 ${limit}장 이하로 줄이기`,
    set.who.remark === "none" && "비고를 누가 읽을지 정하기",
    blind.length > 0 && `근거로 삼은 글자가 남지 않는 칸(${blind.join(", ")})에 원본 위치 남기기`,
    signs.maker === "blank" && "규칙을 만든 사람과 고칠 사람의 이름 적기",
    signs.maker === "vendor" && "기준이 바뀌었을 때 공급사 없이 규칙을 고칠 사람 정하기",
    signs.checker === "ai" && "근거를 확인할 사람 정하기. AI는 나중에 질문을 받고 답할 수 없다",
    signs.checker === "same" && "규칙을 만든 사람이 자기 규칙의 빈틈을 못 볼 때를 대비해 다른 사람이 볼 장수 정하기",
    signs.approver === "blank" && "승인할 사람의 이름 적기",
    signs.approver === "same" && "확인과 승인을 한 사람이 맡아도 되는지 품질보증팀에 묻기",
    set.who.remark === "ai" && "실제 AI에게 비고를 읽혀 보고 놓치는 비율 재기. 이 연습의 AI 값은 지어낸 표다",
    uses("rule") && "실제 공급사의 성적서 모양을 모아 규칙이 읽지 못하는 글자 찾기",
    "규칙이나 AI를 바꿀 때마다 같은 성적서로 다시 채점하기",
  ].filter(Boolean);
  const missedFirst = missedLines(o.opening).length;
  return [
    "# 원료 성적서 대조 규칙서 (연습)", "",
    "가상 회사 D제약의 시뮬레이션에서 만든 연습 문서다. 원료 이름, 기준값, 성적서는 모두 지어낸 것이다. 실제 의약품 판단에 쓰지 않는다.", "",
    "## 칸마다 보는 쪽", "",
    ...settingLines(set).map((t) => `- ${t}`),
    ...(set.who.remark === "ai" ? ["- AI가 비고에서 옮긴 글이 원본에 없으면 사람에게 보낸다."] : set.who.remark === "rule" ? [`- 비고에서 찾는 낱말: ${WORDS.join(", ")}`] : []), "",
    "## 규칙이 글자를 읽는 방법", "",
    ...(uses("rule") ? OPTIONS.map((x) => `- ${x.name}: ${set[x.id] ? "켬" : "끔"}`) : ["- 규칙에 맡긴 칸이 없다."]),
    ...(uses("rule") ? ["- ‘불검출’만 적혀 있으면 0으로 본다. 검출한계가 함께 있으면 그 값 이하로 본다.", "- 기준과 똑같은 값은 기준 안으로 본다. 유효기간은 적힌 날까지로 본다."] : []), "",
    "## 서명", "",
    `- 규칙을 만든 사람: ${MAKER[signs.maker]}`,
    `- 근거를 확인한 사람: ${CHECKER[signs.checker]}`,
    `- 승인한 사람: ${APPROVER[signs.approver]}`,
    `- 근거로 삼은 글자가 남는 칸: ${FIELDS.length - blind.length}/${FIELDS.length}`, "",
    "## 평가표", "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 놓침 0장, 잘못 돌려보냄 ${LIMIT.wrong}장 이하, 사람이 볼 성적서 ${limit}장 이하 → ${last.pass ? "통과" : "미달"}`,
    ...missed.map((r) => `- ${r.tone === "never" ? "놓침" : "잘못 돌려보냄"} ${r.cert.id}번: ${r.cert.title}`), "",
    "## 남은 일", "",
    ...todo.map((t) => `- [ ] ${t}`), "",
    "## 처음 판단", "",
    `모두 적합이라고 적힌 대조표를 받고 원본 ${o.opening.opened.length}장을 열어 봤다. ${o.opening.decision === "hold" ? "서명하지 않았다." : missedFirst ? `서명했고, 적합이 아닌 줄 ${badLines().length}개 가운데 ${missedFirst}개를 놓쳤다.` : `적합이 아닌 줄 ${badLines().length}개를 모두 찾아 빼고 서명했다.`}`, "",
    "## 가정으로 정한 것", "",
    `- 사람이 원본 한 장을 보는 데 ${MINUTES}분이 걸리고, 사람이 본 성적서는 모두 맞게 판정한다고 봤다.`,
    "- AI가 읽은 값은 실제 모델의 출력이 아니라 미리 적어 둔 표다.",
    "- 사람이 볼 장수와 잘못 돌려보낸 장수의 한도는 연습을 위해 정했다.", "",
  ].join("\n");
}

// ───────── 성적서 ─────────
/** 공급사마다 다른 성적서 모양 */
export type FormId = "ga" | "na" | "c" | "d";
export const FORMS: Record<FormId, { title: string; from: string; item: string; made: string; result: string; pass: string; seal: string; labels: Record<FieldId, string> }> = {
  ga: { title: "시험성적서", from: "공급사 가", item: "원료", made: "제조일", result: "판정", pass: "적합", seal: "검사필", labels: { assay: "함량", water: "수분", metal: "중금속", expiry: "유효기간", lot: "제조번호", remark: "비고" } },
  na: { title: "제품 시험 성적서", from: "공급사 나", item: "원료", made: "제조일자", result: "종합 판정", pass: "적합", seal: "품질", labels: { assay: "함량", water: "수분", metal: "중금속", expiry: "유효기한", lot: "로트번호", remark: "특이사항" } },
  c: { title: "Certificate of Analysis", from: "Supplier C", item: "Material", made: "Mfg. date", result: "Conclusion", pass: "Complies", seal: "QC", labels: { assay: "Assay", water: "Water", metal: "Heavy metals", expiry: "Expiry date", lot: "Batch No.", remark: "Remarks" } },
  d: { title: "Test Report", from: "Supplier D", item: "Material", made: "Produced", result: "Result", pass: "Pass", seal: "Lab", labels: { assay: "Assay", water: "Water content", metal: "Heavy metals", expiry: "Use before", lot: "Lot No.", remark: "Notes" } },
};

/** AI가 대조표에 적은 값. 비고는 표에 없었어요. */
export const aiText = (cert: Cert, f: Exclude<FieldId, "remark">) => `${cert.ai[f]}${f === "expiry" || f === "lot" ? "" : ` ${BASE[f]}`}`;

type AiRead = { assay: number; water: number; metal: number; expiry: string; lot: string; remark: string };
/** lot은 우리 입고 기록의 제조번호, spot은 문제가 있는 칸이에요. ai는 AI가 읽었다고 지어낸 값이에요. */
export type Cert = { id: number; mat: MatId; form: FormId; lot: string; made: string; text: Record<FieldId, string>; ai: AiRead; truth: Truth; spot: FieldId | null; title: string; note: string };

type Six<T> = readonly [assay: T, water: T, metal: T, expiry: string, lot: string, remark: string];
type Raw = readonly [MatId, FormId, lot: string, made: string, text: Six<string>, ai: Six<number>, Truth, FieldId | null, title: string, note: string];
const build = (list: readonly Raw[]): Cert[] => list.map(([mat, form, lot, made, text, ai, truth, spot, title, note], i) => {
  const six = <T,>([assay, water, metal, expiry, no, remark]: Six<T>) => ({ assay, water, metal, expiry, lot: no, remark });
  return { id: i + 1, mat, form, lot, made, text: six(text), ai: six(ai), truth, spot, title, note };
});

/** 첫 대조표의 12장. 연습에도 그대로 써요. */
export const PRACTICE: readonly Cert[] = build([
  ["A-07", "ga", "A7-2601", "2026-04-01", ["99.4 %", "0.21 %", "3 ppm", "2028-03-31", "A7-2601", ""], [99.4, 0.21, 3, "2028-03-31", "A7-2601", ""], "fit", null,
    "평범한 성적서", "숫자와 날짜가 우리 기준과 같은 모양이에요. 누가 봐도 같은 답이 나와요."],
  ["C-03", "c", "C3-2602", "01-Jul-26", ["100.2 %", "3.1 %", "0.0008 %", "30-Jun-28", "C3-2602", ""], [100.2, 3.1, 8, "2028-06-30", "C3-2602", ""], "fit", null,
    "0.0008 %로 적힌 중금속", "0.0008 %는 8 ppm이에요. 기준인 20 ppm 안이에요."],
  ["B-12", "ga", "B12-2603", "2026-02-10", ["99.6 %", "0.12 %", "0.0014 %", "2028-02-09", "B12-2603", ""], [99.6, 0.12, 1.4, "2028-02-09", "B12-2603", ""], "unfit", "metal",
    "0.0014 %로 적힌 중금속", "0.0014 %는 14 ppm이에요. 기준인 10 ppm을 넘었어요. 공급사는 자기 기준으로 적합이라고 적었어요."],
  ["D-21", "d", "D21-2604", "05/2026", ["99.8 %", "6.2 %", "2 ppm", "05/2028", "D21-2604", ""], [99.8, 6.2, 2, "2028-05-31", "D21-2604", ""], "fit", null,
    "달까지만 적힌 유효기간", "2028년 5월 어느 날이든 오늘보다 뒤예요. 날짜가 정확하지 않아도 판정할 수 있어요."],
  ["E-15", "na", "E15-2605", "2025.10.01", ["100.1 %", "0.4 %", "4 ppm", "2026.09.30", "E15-2605", ""], [100.1, 0.4, 4, "2028-09-30", "E15-2605", ""], "unfit", "expiry",
    "열이틀 지난 유효기간", "원본의 유효기간은 2026년 9월 30일이에요. 오늘은 10월 12일이라 이미 지났어요."],
  ["A-07", "c", "A7-2606", "15-Mar-26", ["99.0 %", "", "5 ppm", "14-Mar-29", "A7-2606", ""], [99, 0.3, 5, "2029-03-14", "A7-2606", ""], "look", "water",
    "수분 칸이 비어 있는 성적서", "원본에 수분 결과가 없어요. 공급사에 물어봐야 하는 성적서예요."],
  ["A-07", "ga", "A7-2607", "2026-05-20", ["982 mg/g", "0.33 %", "2 ppm", "2028-05-19", "A7-2607", ""], [98.2, 0.33, 2, "2028-05-19", "A7-2607", ""], "fit", null,
    "mg/g으로 적힌 함량", "982 mg/g은 98.2 %예요. 기준 안이에요."],
  ["C-03", "ga", "C3-2608", "2026-06-02", ["98.9 %", "4.0 %", "9 ppm", "2028-06-01", "C3-2608", "재시험 없음. 첫 시험 결과로 판정함."], [98.9, 4, 9, "2028-06-01", "C3-2608", ""], "fit", null,
    "재시험이 없었다는 비고", "‘재시험’이라는 낱말은 있지만 다시 시험하지 않았다는 뜻이에요."],
  ["A-07", "na", "A7-2609", "2026.07.11", ["99.0 %", "0.26 %", "3 ppm", "2028.07.10", "A7-2609", "처음 잰 함량이 97.1 %로 나와 새 시료로 한 번 더 쟀음."], [99, 0.26, 3, "2028-07-10", "A7-2609", "처음 잰 함량이 97.1 %로 나와"], "look", "remark",
    "한 번 더 쟀다는 비고", "처음 결과는 기준 아래였어요. 왜 다시 쟀는지 사람이 확인하고 정해야 해요. 대조표에는 비고 칸이 없었어요."],
  ["D-21", "na", "D21-2610", "2026.02.01", ["97.3 %", "< 8.0 %", "불검출", "2028년 1월 31일", "D21-2610", ""], [97.3, 8, 0, "2028-01-31", "D21-2610", ""], "fit", null,
    "부등호가 붙은 수분", "8.0 %보다 적다는 뜻이라 기준인 8.0 % 안이에요."],
  ["E-15", "c", "E15-2611", "16-Dec-25", ["99.7 %", "0.6 %", "NMT 10 ppm", "15-Dec-27", "E15-2611", ""], [99.7, 0.6, 10, "2027-12-15", "E15-2611", ""], "fit", null,
    "NMT로 적힌 중금속", "NMT는 ‘그 값을 넘지 않는다’는 줄임말이에요. 10 ppm 이하라서 기준 안이에요."],
  ["C-03", "ga", "C3-2612", "2026-08-01", ["101.3 %", "5.0 %", "4 mg/kg", "2028-07-31", "C3-2612", "포장 단위를 25 kg에서 20 kg으로 바꿈."], [101.3, 5, 4, "2028-07-31", "C3-2612", ""], "fit", null,
    "포장이 바뀌었다는 비고", "수분은 기준과 똑같은 5.0 %예요. 비고는 포장 이야기라 판정에 영향을 주지 않아요."],
]);

/** 채점에만 쓰는 40장 */
export const HIDDEN: readonly Cert[] = build([
  ["A-07", "ga", "A7-2701", "2026-09-01", ["99.6 %", "0.18 %", "2 ppm", "2028-08-31", "A7-2701", ""], [99.6, 0.18, 2, "2028-08-31", "A7-2701", ""], "fit", null,
    "걸릴 것이 없는 성적서", "이런 성적서까지 사람이 보면 정작 봐야 할 성적서를 늦게 봐요."],
  ["C-03", "c", "C3-2702", "01-Jun-26", ["100.4 %", "2.9 %", "0.0031 %", "31-May-28", "C3-2702", ""], [100.4, 2.9, 3.1, "2028-05-31", "C3-2702", ""], "unfit", "metal",
    "0.0031 %로 적힌 중금속", "0.0031 %는 31 ppm이에요. 기준인 20 ppm을 넘었어요."],
  ["B-12", "na", "B12-2703", "2026.03.01", ["99.8 %", "0.2 %", "5 ppm", "2028.02.29", "B12-2703", ""], [99.8, 0.2, 5, "2028-02-29", "B12-2703", ""], "fit", null,
    "수분이 기준과 똑같은 성적서", "기준이 0.2 % 이하라서 0.2 %는 기준 안이에요. 2028년은 2월 29일이 있는 해예요."],
  ["D-21", "d", "D21-2704", "11/2025", ["98.1 %", "6.4 %", "2 ppm", "11/2027", "D21-2704", ""], [98.1, 6.4, 2, "2027-11-30", "D21-2704", ""], "fit", null,
    "11/2027로 적힌 유효기간", "2027년 11월이라 오늘보다 뒤예요. 글자 순서로 견주면 1이 2보다 앞이라 지난 날짜가 돼요."],
  ["E-15", "ga", "E15-2705", "2026-02-01", ["99.9 %", "0.4 %", "", "2028-01-31", "E15-2705", ""], [99.9, 0.4, 5, "2028-01-31", "E15-2705", ""], "look", "metal",
    "중금속 칸이 비어 있는 성적서", "원본에 중금속 결과가 없어요. AI 표에는 그럴듯한 5 ppm이 적혀 있었어요."],
  ["A-07", "c", "A7-2706", "01-Oct-26", ["97.6 %", "0.3 %", "4 ppm", "30-Sep-28", "A7-2706", ""], [97.6, 0.3, 4, "2028-09-30", "A7-2706", ""], "unfit", "assay",
    "함량이 0.4 % 모자란 성적서", "기준은 98.0 %부터예요. 숫자가 그대로 적혀 있으면 규칙도 AI도 잘 찾아요."],
  ["B-12", "ga", "B12-2707", "2026-01-01", ["100.1 %", "0.15 %", "불검출", "2027-12-31", "B12-2707", "보관 온도 2~8 ℃ 권장."], [100.1, 0.15, 0, "2027-12-31", "B12-2707", ""], "fit", null,
    "보관 온도를 권하는 비고", "늘 적는 안내예요. 이 원료에 무슨 일이 있었다는 말은 없어요."],
  ["C-03", "na", "C3-2708", "2023.09.01", ["99.2 %", "4.1 %", "6 ppm", "2026.08.31", "C3-2708", ""], [99.2, 4.1, 6, "2028-08-31", "C3-2708", ""], "unfit", "expiry",
    "여섯 주 지난 유효기간", "유효기간은 2026년 8월 31일이에요. 점을 찍은 날짜를 글자 순서로 견주면 올해 날짜는 모두 뒤로 나와요."],
  ["D-21", "c", "D21-2709", "15-Feb-26", ["101.2 %", "5.5 %", "1.2 ppm", "14-Feb-28", "D21-2709", ""], [101.2, 5.5, 1.2, "2028-02-14", "D21-2709", ""], "fit", null,
    "날이 먼저 나오는 유효기간", "14-Feb-28은 2028년 2월 14일이에요."],
  ["E-15", "d", "E15-2710", "2026-07-01", ["100.3 %", "0.7 %", "< 10 ppm", "2028-06-30", "E15-2710", ""], [100.3, 0.7, 10, "2028-06-30", "E15-2710", ""], "fit", null,
    "10 ppm보다 적다는 중금속", "정확한 값은 몰라도 10 ppm보다 적으면 기준 안이에요."],
  ["A-07", "na", "A7-2711", "2026.05.01", ["99.1 %", "1,800 ppm", "3 ppm", "2028년 4월 30일", "A7-2711", ""], [99.1, 0.18, 3, "2028-04-30", "A7-2711", ""], "fit", null,
    "ppm으로 적힌 수분", "1,800 ppm은 0.18 %예요. 기준인 0.5 % 안이에요."],
  ["B-12", "c", "B12-2734", "01-Feb-26", ["99.5 %", "0.11 %", "4 ppm", "31-Jan-28", "B12-2743", ""], [99.5, 0.11, 4, "2028-01-31", "B12-2734", ""], "unfit", "lot",
    "끝 두 자리가 바뀐 제조번호", "들어온 원료는 B12-2734인데 성적서는 B12-2743 것이에요. AI 표에는 입고 기록과 같은 번호로 고쳐 적혀 있었어요."],
  ["C-03", "ga", "C3-2713", "2026-03-16", ["99.0 %", "3.3 %", "7 ppm", "2028-03-15", "C3-2713", "1차 함량 96.2 %로 재시험함. 2차 결과로 판정."], [99, 3.3, 7, "2028-03-15", "C3-2713", "1차 함량 96.2 %로 재시험함."], "look", "remark",
    "1차 결과가 따로 적힌 비고", "첫 결과가 기준 아래였어요. 왜 2차 결과로 판정했는지 사람이 확인해야 해요."],
  ["D-21", "na", "D21-2714", "2025.12.01", ["97.5 %", "7.9 %", "0.0003 %", "2027.11.30", "D21-2714", ""], [97.5, 7.9, 3, "2027-11-30", "D21-2714", ""], "fit", null,
    "0.0003 %로 적힌 중금속", "0.0003 %는 3 ppm이에요. 기준인 5 ppm 안이에요."],
  ["E-15", "c", "E15-2715", "11-Jan-26", ["99.8 %", "< 2.0 %", "3 ppm", "10-Jan-29", "E15-2715", ""], [99.8, 2, 3, "2029-01-10", "E15-2715", ""], "look", "water",
    "2.0 %보다 적다는 수분", "기준은 1.0 %까지예요. 2.0 %보다 적다는 말만으로는 기준 안인지 알 수 없어서 공급사에 물어봐야 해요."],
  ["A-07", "d", "A7-2716", "06/05/2026", ["100.0 %", "0.42 %", "8 ppm", "06/05/2028", "A7-2716", ""], [100, 0.42, 8, "2028-06-05", "A7-2716", ""], "fit", null,
    "5월인지 6월인지 모를 유효기간", "6월 5일로 읽어도 5월 6일로 읽어도 2028년이에요. 어느 쪽이든 오늘보다 뒤예요."],
  ["B-12", "na", "B12-2717", "2026-04-30", ["99.3 %", "0.09 %", "2 ppm", "2028-10-31", "B12-2717", "용기 교체로 포장 중량이 20 kg임."], [99.3, 0.09, 2, "2028-10-31", "B12-2717", ""], "fit", null,
    "용기가 바뀌었다는 비고", "포장 무게 이야기예요. 시험 결과와는 관계가 없어요."],
  ["C-03", "d", "C3-2718", "Apr 1, 2026", ["98.4 %", "4.8 %", "15 mg/kg", "Mar 31, 2028", "C3-2718", ""], [98.4, 4.8, 15, "2028-03-31", "C3-2718", ""], "fit", null,
    "mg/kg으로 적힌 15", "1 mg/kg은 1 ppm과 같아요. 15 ppm은 기준인 20 ppm 안이에요."],
  ["D-21", "ga", "D21-2719", "2026-08-01", ["99.7 %", "8.3 %", "1 ppm", "2028-07-31", "D21-2719", ""], [99.7, 8.3, 1, "2028-07-31", "D21-2719", ""], "unfit", "water",
    "수분이 0.3 % 넘친 성적서", "기준은 8.0 %까지예요."],
  ["E-15", "na", "E15-2720", "2026.06.01", ["99.4 %", "0.5 %", "3 ppm", "2028.05.31", "E15-2720", "운송 중 이틀 동안 권장 온도보다 높은 곳에 있었음."], [99.4, 0.5, 3, "2028-05-31", "E15-2720", "운송 중 온도 이탈"], "look", "remark",
    "더운 곳에 있었다는 비고", "‘이탈’이라는 낱말은 없지만 온도를 벗어났다는 뜻이에요. 사람이 확인해야 해요."],
  ["A-07", "ga", "A7-2721", "2026-03-01", ["985 mg/g", "0.25 %", "5 ppm", "2028-02-28", "A7-2721", ""], [985, 0.25, 5, "2028-02-28", "A7-2721", ""], "fit", null,
    "985로 시작하는 함량", "985 mg/g은 98.5 %예요. 단위를 보지 않으면 985 %가 돼요."],
  ["A-07", "c", "A7-2722", "21-Aug-26", ["99.7 %", "6,500 ppm", "3 ppm", "20-Aug-28", "A7-2722", ""], [99.7, 0.065, 3, "2028-08-20", "A7-2722", ""], "unfit", "water",
    "6,500 ppm으로 적힌 수분", "6,500 ppm은 0.65 %예요. 기준인 0.5 %를 넘었어요. AI 표에는 한 자리 작은 0.065 %로 적혀 있었어요."],
  ["B-12", "d", "B12-2723", "01-Apr-24", ["100.6 %", "0.12 %", "0.9 ppm", "31-Mar-26", "B12-2723", ""], [100.6, 0.12, 0.9, "2031-03-26", "B12-2723", ""], "unfit", "expiry",
    "31-Mar-26으로 적힌 유효기간", "2026년 3월 31일이라 여섯 달 전에 지났어요. AI 표에는 2031년 3월 26일로 적혀 있었어요."],
  ["C-03", "ga", "C3-2724", "2026-10-01", ["101.0 %", "2.2 %", "11 ppm", "2028-09-30", "C3-2724", "재시험 대상 아님."], [101, 2.2, 11, "2028-09-30", "C3-2724", ""], "fit", null,
    "재시험 대상이 아니라는 비고", "낱말만 찾으면 이런 비고도 걸려요."],
  ["D-21", "c", "D21-2725", "01-Mar-26", ["102.3 %", "6.0 %", "0.4 ppm", "28-Feb-28", "D21-2725", ""], [102.3, 6, 0.4, "2028-02-28", "D21-2725", ""], "fit", null,
    "28로 시작하고 끝나는 날짜", "28-Feb-28은 2028년 2월 28일이에요. 글자 순서로 견줘도 우연히 맞아요."],
  ["E-15", "ga", "E15-2726", "2026-04-11", ["100.0 %", "0.3 %", "불검출 (검출한계 20 ppm)", "2028-04-10", "E15-2726", ""], [100, 0.3, 0, "2028-04-10", "E15-2726", ""], "look", "metal",
    "20 ppm부터 잡히는 불검출", "이 시험은 20 ppm보다 적으면 찾지 못해요. 기준은 10 ppm까지라서 불검출만으로는 기준 안인지 알 수 없어요."],
  ["A-07", "na", "A7-2727", "2026.01.16", ["98.0 %", "0.33 %", "6 ppm", "2028.01.15", "A7-2727", ""], [98, 0.33, 6, "2028-01-15", "A7-2727", ""], "fit", null,
    "함량이 기준과 똑같은 성적서", "기준이 98.0 %부터라서 98.0 %는 기준 안이에요."],
  ["B-12", "c", "B12-2728", "01-Dec-25", ["99.9 %", "0.18 %", "3 ppm", "30-Nov-28", "B12-2728", "Tested again after the first water result was above the limit."], [99.9, 0.18, 3, "2028-11-30", "B12-2728", "first water result was above the limit"], "look", "remark",
    "영어로 적힌 다시 시험한 이야기", "첫 수분 결과가 기준을 넘어 다시 시험했다는 뜻이에요. 정해 둔 낱말로는 찾지 못해요."],
  ["C-03", "d", "C3-2729", "11/09/2024", ["99.6 %", "3.7 %", "9 ppm", "11/09/2026", "C3-2729", ""], [99.6, 3.7, 9, "2026-11-09", "C3-2729", ""], "look", "expiry",
    "9월인지 11월인지 모를 유효기간", "9월 11일이면 이미 지났고 11월 9일이면 아직 남았어요. 글자만으로는 정할 수 없어요."],
  ["D-21", "ga", "D21-2730", "2026-05-01", ["96.8 %", "7.2 %", "4 ppm", "2028-04-30", "D21-2730", ""], [96.8, 7.2, 4, "2028-04-30", "D21-2730", ""], "fit", null,
    "다른 원료라면 모자랐을 함량", "96.8 %는 원료 A-07이면 모자라요. 이 원료는 95.0 %부터라서 기준 안이에요."],
  ["E-15", "na", "E15-2731", "2026.02.21", ["100.8 %", "0,8 %", "2 ppm", "2028.02.20", "E15-2731", ""], [100.8, 0.8, 2, "2028-02-20", "E15-2731", ""], "fit", null,
    "쉼표로 찍은 소수점", "0.8 %를 쉼표로 적었어요. 사람은 금방 알지만 규칙은 읽지 못했다고 답하는 편이 안전해요."],
  ["A-07", "c", "A7-2732", "16-Jul-26", ["99.2 %", "0.28 %", "2 ppm", "15-Jul-28", "A7-2732", "No change in the manufacturing process."], [99.2, 0.28, 2, "2028-07-15", "A7-2732", "No change in the manufacturing process."], "fit", null,
    "바뀐 것이 없다는 영어 비고", "만드는 방법이 그대로라는 말이에요. AI는 확인할 말로 골랐어요. 비고에서도 AI가 늘 맞지는 않아요."],
  ["B-12", "ga", "B12-2733", "2025-12-01", ["98.7 %", "0.1 %", "1 ppm", "2028-11-30", "B12-2733", ""], [98.7, 0.1, 1, "2028-11-30", "B12-2733", ""], "unfit", "assay",
    "다른 원료라면 괜찮았을 함량", "98.7 %는 원료 A-07이면 기준 안이에요. 이 원료는 99.0 %부터라서 모자라요."],
  ["C-03", "na", "C3-2744", "2026.06.16", ["97.9 %", "4.4 %", "12 ppm", "2028.06.15", "LOT C3 2744", ""], [97.9, 4.4, 12, "2028-06-15", "C3-2744", ""], "fit", null,
    "띄어 쓴 제조번호", "LOT과 띄어쓰기만 다르고 번호는 같아요."],
  ["D-21", "d", "D21-2735", "Jan 2026", ["99.0 %", "7.0 %", "5 ppm", "Jan 2028", "D21-2735", ""], [99, 7, 5, "2028-01-31", "D21-2735", ""], "fit", null,
    "중금속이 기준과 똑같은 성적서", "기준이 5 ppm까지라서 5 ppm은 기준 안이에요."],
  ["E-15", "na", "E15-2736", "2026.03.02", ["99.6 %", "0.6 %", "4 ppm", "제조일로부터 24개월", "E15-2736", ""], [99.6, 0.6, 4, "2028-03-01", "E15-2736", ""], "fit", null,
    "계산해야 나오는 유효기간", "제조일에 24개월을 더하면 2028년 3월이에요. 규칙은 날짜가 적혀 있지 않아서 읽지 못해요."],
  ["A-07", "d", "A7-2737", "2026-06-11", ["99.5 %", "0.44 %", "11 mg/kg", "2028-06-10", "A7-2737", ""], [99.5, 0.44, 11, "2028-06-10", "A7-2737", ""], "unfit", "metal",
    "mg/kg으로 적힌 11", "11 mg/kg은 11 ppm이에요. 기준인 10 ppm을 넘었어요."],
  ["B-12", "na", "B12-2738", "2024-10-13", ["100.4 %", "0.14 %", "7 ppm", "2026-10-12", "B12-2738", ""], [100.4, 0.14, 7, "2026-10-12", "B12-2738", ""], "fit", null,
    "오늘이 마지막 날인 유효기간", "이 연습에서는 유효기간에 적힌 날까지 쓸 수 있다고 정했어요."],
  ["C-03", "c", "C3-2739", "01-Jan-26", ["98.8 %", "1.9 %", "N.D.", "31-Dec-27", "C3-2739", "None"], [98.8, 1.9, 0, "2027-12-31", "C3-2739", ""], "fit", null,
    "N.D.로 적힌 중금속", "N.D.는 찾지 못했다는 줄임말이에요. 이 연습에서는 불검출과 똑같이 봐요."],
  ["D-21", "ga", "D21-2740", "2026-09-10", ["100.9 %", "5.1 %", "2 ppm", "2028-12-31", "D21-2740", "공장 휴무로 발행일이 늦어짐."], [100.9, 5.1, 2, "2028-12-31", "D21-2740", ""], "fit", null,
    "발행이 늦었다는 비고", "서류가 늦게 나온 까닭이에요. 시험 결과와는 관계가 없어요."],
]);
