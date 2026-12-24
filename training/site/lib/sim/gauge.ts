// "계기판 사진 마흔 장" 시뮬레이션(/ax/sim/gauge/)의 사진, 판독기, 채점이에요.
// 화면과 테스트(scripts/sim-gauge.test.mjs)가 같은 함수를 써요. 회사, 기계, 값은 모두 지어낸 것이에요.

export const SIZE = 180; // 사진 한 변의 픽셀 수
export const DANGER = 80; // 이 값부터 위험 구역
export const TOLERANCE = 5; // 눈금 한 칸. 이보다 더 다르면 틀린 값
const SWEEP = 270; // 눈금 0에서 100까지의 각도

// ───────── 1. 사진 그리기 ─────────
/** 사진을 어떻게 찍었는지. 그리는 함수만 받고 판독 함수에는 넘기지 않아요. */
export type Shot = {
  /** 바늘이 실제로 가리키는 값 */
  value: number;
  /** 폰이 흔들린 길이(픽셀)와 방향(도) */
  blur?: number; blurDir?: number;
  /** 어두운 정도 0~1 */
  dark?: number;
  /** 넓게 번진 빛. 값으로 적은 방향, 중심에서 거리, 세기 0~1 */
  glare?: [at: number, r: number, power: number];
  /** 형광등이 비친 밝은 줄. 값으로 적은 방향, 세기 0~1 */
  streak?: [at: number, power: number];
  /** 유리에 난 긁힌 자국. 값으로 적은 방향, 진하기 0~1 */
  scratch?: [at: number, power: number];
  /** 폰이 가운데서 벗어난 픽셀 */
  shift?: [dx: number, dy: number];
  /** 잡음의 세기 */
  noise?: number;
  seed: number;
};

/** 씨앗이 같으면 늘 같은 순서로 나오는 난수 */
function random(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), a | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** 값이 가리키는 방향. 12시가 0도이고 시계 방향이에요. */
const angleOf = (value: number) => ((value / 100 - 0.5) * SWEEP * Math.PI) / 180;
/** 그 방향으로 r만큼 간 곳. 가운데는 (0, 0)이에요. */
export const pointAt = (value: number, r: number): [x: number, y: number] => [Math.sin(angleOf(value)) * r, -Math.cos(angleOf(value)) * r];

/** 끝이 둥근 선을 그려요. w0에서 w1로 굵기가 바뀌어요. */
function line(px: Float32Array, [x0, y0]: [number, number], [x1, y1]: [number, number], w0: number, w1: number, tone: number, power = 1) {
  const pad = Math.max(w0, w1) + 1, dx = x1 - x0, dy = y1 - y0, len = dx * dx + dy * dy || 1;
  const left = Math.max(0, Math.floor(Math.min(x0, x1) - pad)), right = Math.min(SIZE - 1, Math.ceil(Math.max(x0, x1) + pad));
  const top = Math.max(0, Math.floor(Math.min(y0, y1) - pad)), bottom = Math.min(SIZE - 1, Math.ceil(Math.max(y0, y1) + pad));
  for (let y = top; y <= bottom; y++) for (let x = left; x <= right; x++) {
    const t = Math.min(1, Math.max(0, ((x - x0) * dx + (y - y0) * dy) / len));
    const cover = (w0 + (w1 - w0) * t) / 2 + 0.5 - Math.hypot(x - x0 - dx * t, y - y0 - dy * t);
    if (cover > 0) { const i = y * SIZE + x; px[i] += (tone - px[i]) * Math.min(1, cover) * power; }
  }
}

/** 가로 3칸, 세로 5칸짜리 숫자 */
const DIGITS: Record<string, string> = {
  0: "111101101101111", 1: "010110010010111", 2: "111001111100111", 4: "101101111001001", 6: "111100111101111", 8: "111101111101111",
};
const MID = (SIZE - 1) / 2;
const from = (value: number, r: number, dx = 0, dy = 0): [number, number] => {
  const [x, y] = pointAt(value, r);
  return [MID + dx + x, MID + dy + y];
};

/** 바늘이 없는 계기판. 모든 사진이 같아서 한 번만 그려요. */
let dial: Float32Array | null = null;
function face(): Float32Array {
  if (dial) return dial;
  const px = new Float32Array(SIZE * SIZE);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    const r = Math.hypot(x - MID, y - MID);
    px[y * SIZE + x] = r > 87 ? 120 : r > 81 ? 58 : 206;
  }
  // 위험 구역은 바깥쪽에 두른 짙은 띠예요.
  for (let v = DANGER; v <= 100; v += 0.5) line(px, from(v, 66), from(v, 77), 2.4, 2.4, 92);
  for (let v = 0; v <= 100; v += 5) {
    const big = v % 10 === 0;
    line(px, from(v, big ? 65 : 70), from(v, 77), big ? 2.6 : 1.4, big ? 2.6 : 1.4, v > DANGER ? 232 : 40);
  }
  for (let v = 0; v <= 100; v += 20) {
    const text = String(v), [cx, cy] = from(v, v === 100 || v === 0 ? 55 : 54);
    [...text].forEach((d, n) => [...DIGITS[d]].forEach((on, k) => {
      if (on === "0") return;
      const x = Math.round(cx - text.length * 4 + 1 + n * 8 + (k % 3) * 2), y = Math.round(cy - 5 + Math.floor(k / 3) * 2);
      for (const i of [0, 1, SIZE, SIZE + 1]) px[y * SIZE + x + i] = 48;
    }));
  }
  return (dial = px);
}

/** 계기판 사진을 회색조 픽셀 배열로 그려요. 화면과 채점이 이 배열을 함께 써요. */
export function drawGauge(shot: Shot): Uint8ClampedArray {
  const { value, blur = 0, blurDir = 0, dark = 0, glare, streak, scratch, shift: [dx, dy] = [0, 0], noise = 3, seed } = shot;
  const src = face(), px = new Float32Array(SIZE * SIZE), rnd = random(seed);
  const clamp = (n: number) => Math.min(SIZE - 1, Math.max(0, n));
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) px[y * SIZE + x] = src[clamp(y - dy) * SIZE + clamp(x - dx)];

  line(px, from(value, -15, dx, dy), from(value, 66, dx, dy), 6, 2, 30);
  line(px, from(0, 0, dx, dy), from(0, 0, dx, dy), 15, 15, 44);
  if (scratch) line(px, from(scratch[0], 13, dx, dy), from(scratch[0], 62, dx, dy), 2.6, 3.4, 52, scratch[1]);
  if (dark) for (let i = 0; i < px.length; i++) px[i] *= 1 - dark;
  if (glare) {
    const [gx, gy] = from(glare[0], glare[1], dx, dy);
    for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
      const i = y * SIZE + x, d = Math.hypot(x - gx, y - gy) / 34;
      px[i] += (250 - px[i]) * glare[2] * Math.exp(-d * d * d * d);
    }
  }
  if (streak) line(px, from(streak[0], 9, dx, dy), from(streak[0], 76, dx, dy), 4, 6, 248, streak[1]);

  // 흔들린 만큼 옆 픽셀과 섞고, 마지막에 잡음을 더해요.
  const out = new Uint8ClampedArray(SIZE * SIZE), steps = Math.round(blur), rad = (blurDir * Math.PI) / 180;
  const move = Array.from({ length: steps + 1 }, (_, k) => [Math.round((k - steps / 2) * Math.cos(rad)), Math.round((k - steps / 2) * Math.sin(rad))]);
  for (let y = 0; y < SIZE; y++) for (let x = 0; x < SIZE; x++) {
    let sum = 0;
    for (const [mx, my] of move) sum += px[clamp(y + my) * SIZE + clamp(x + mx)];
    out[y * SIZE + x] = sum / move.length + (rnd() + rnd() - 1) * noise * 2.4;
  }
  return out;
}

// ───────── 2. 사진 읽기 ─────────
export type Reading = {
  /** 바늘로 본 방향의 값 */
  value: number;
  /** 자신 있는 정도 0~100. 1등 방향과 2등 방향이 얼마나 차이 나는지예요. */
  sure: number;
  /** 2등 방향의 값 */
  second: number;
  /** 눈금 0부터 100까지 1도마다 잰 뚜렷한 정도. 1등이 1이에요. */
  profile: number[];
};

const EDGE = 12; // 눈금 바깥으로 더 보는 각도
const APART = 24; // 2등은 1등에서 이만큼 떨어진 방향에서만 찾아요

/**
 * 픽셀만 보고 바늘을 찾아요. 가운데에서 1도씩 돌며 밝기를 재고, 양옆보다 가장 밝거나 어두운 줄을 바늘로 봐요.
 * 사진을 어떻게 그렸는지, 정답이 무엇인지는 받지 않아요.
 */
export function readGauge(px: Uint8ClampedArray): Reading {
  const mid = (Math.sqrt(px.length) - 1) / 2, size = mid * 2 + 1;
  const light: number[] = [];
  for (let d = -EDGE; d <= SWEEP + EDGE; d++) {
    const a = ((d - SWEEP / 2) * Math.PI) / 180, sin = Math.sin(a), cos = Math.cos(a);
    let sum = 0;
    for (let r = 18; r <= 42; r++) {
      const x = mid + sin * r, y = mid - cos * r, x0 = Math.floor(x), y0 = Math.floor(y), fx = x - x0, fy = y - y0, i = y0 * size + x0;
      sum += (px[i] * (1 - fx) + px[i + 1] * fx) * (1 - fy) + (px[i + size] * (1 - fx) + px[i + size + 1] * fx) * fy;
    }
    light.push(sum / 25);
  }
  const edge = Array.from({ length: SWEEP + 1 }, (_, d) => Math.abs(light[d + EDGE] - (light[d + EDGE - 10] + light[d + EDGE + 10]) / 2));
  const clear = edge.map((e, d) => ((edge[d - 1] ?? e) + e * 2 + (edge[d + 1] ?? e)) / 4);
  const top = (skip = -999) => clear.reduce((best, c, d) => (Math.abs(d - skip) > APART && (best < 0 || c > clear[best]) ? d : best), -1);
  const first = top(), other = top(first);
  // 1등 방향 둘레의 무게중심으로 1도보다 잘게 읽어요.
  let weight = 0, sum = 0;
  for (let d = Math.max(0, first - 4); d <= Math.min(SWEEP, first + 4); d++) { weight += clear[d]; sum += clear[d] * d; }
  const toValue = (d: number) => Math.round((d / SWEEP) * 100);
  return {
    value: toValue(weight ? sum / weight : first), second: toValue(other),
    sure: clear[first] ? Math.round((1 - clear[other] / clear[first]) * 100) : 0,
    profile: clear.map((c) => (clear[first] ? c / clear[first] : 0)),
  };
}

// ───────── 3. 사진 자료 ─────────
export type Photo = { id: string; title: string; /** 같은 계기판에서 10분 전에 확인한 값 */ prev: number; shot: Shot; note: string };
type Raw = [title: string, value: number, prev: number, how: Omit<Shot, "value" | "seed">, note: string];
const pack = (raw: Raw[], start: number): Photo[] =>
  raw.map(([title, value, prev, how, note], i) => ({ id: String(i + 1), title, prev, shot: { value, ...how, seed: start + i }, note }));

/** 연습 사진 30장. 앞의 다섯 장은 학습자가 눈으로 먼저 읽어요. */
export const PRACTICE: Photo[] = pack([
  ["프레스 1호기 08:10", 43, 41, { noise: 5, scratch: [71, 0.12] }, "깨끗한 사진이에요. 이런 사진까지 사람이 다시 보면 볼 시간이 모자라요."],
  ["공기 압축기 08:20", 67, 64, { blur: 10, blurDir: 20, noise: 5 }, "흔들려서 바늘이 두껍게 번졌어요. 그래도 방향은 남아 있어요."],
  ["프레스 2호기 08:30", 86, 82, { dark: 0.5, streak: [33, 1], glare: [88, 40, 0.75], noise: 4 }, "형광등이 비친 줄이 진짜 바늘보다 또렷해요. 판독기는 가장 또렷한 줄을 골랐을 뿐이에요."],
  ["유압 펌프 08:40", 81, 77, { shift: [3, -3], noise: 5 }, "폰이 조금만 비뚤어져도 2나 3은 달라져요. 위험 구역의 경계에서는 그 차이로 결과가 바뀌어요."],
  ["압연기 08:50", 58, 60, { glare: [58, 30, 0.72], scratch: [22, 0.3], noise: 5 }, "번진 빛이 바늘을 가려서 긁힌 자국과 비슷하게 흐려졌어요. 맞게 읽었지만 자신이 없어요."],
  ["절단기 08:10", 24, 26, { noise: 6, scratch: [66, 0.2] }, "옅은 자국이 있어도 바늘이 훨씬 진해요."],
  ["단조기 08:10", 52, 50, { noise: 4, dark: 0.2, scratch: [88, 0.05] }, "조금 어두워도 바늘과 바탕의 차이가 남아 있으면 읽어요."],
  ["냉각수 펌프 08:10", 35, 36, { noise: 5, streak: [80, 0.7] }, "비친 줄이 있지만 방이 밝아서 바늘이 더 또렷해요."],
  ["프레스 1호기 09:10", 47, 38, { noise: 5, scratch: [71, 0.1] }, "일을 시작하면서 조금 올랐어요. 이 정도 변화는 하루에도 여러 번 있어요."],
  ["공기 압축기 09:10", 70, 68, { noise: 5, shift: [2, 1], scratch: [30, 0.3] }, "유리에 자국이 있는 계기판이에요. 매번 조금씩 자신이 없어요."],
  ["프레스 2호기 09:20", 84, 78, { glare: [84, 30, 0.93], scratch: [61, 0.85], noise: 4 }, "빛이 바늘을 지우고 긁힌 자국만 남겼어요. 직전 값과의 차이는 그리 크지 않아요."],
  ["유압 펌프 09:20", 73, 72, { noise: 5, scratch: [90, 0.15] }, "위험 구역까지 아직 여유가 있어요. 범위를 넓게 잡으면 이런 사진까지 사람이 봐요."],
  ["압연기 09:30", 62, 61, { noise: 6, scratch: [22, 0.35] }, "번진 빛이 없으면 같은 계기판도 잘 읽어요."],
  ["절단기 09:30", 28, 27, { dark: 0.72, streak: [74, 1], noise: 4 }, "값이 정상이어도 기록은 틀렸어요. 틀린 기록이 쌓이면 고장을 찾을 때 못 써요."],
  ["단조기 09:30", 85, 61, { glare: [85, 32, 0.84], scratch: [59, 0.42], noise: 5 }, "압력이 갑자기 올랐는데 긁힌 자국이 하필 직전 값 근처에 있어요. 직전 값과 견줘도 이상해 보이지 않아요."],
  ["냉각수 펌프 09:40", 38, 37, { noise: 5, blur: 7, blurDir: 60, scratch: [84, 0.12] }, "조금 흔들린 정도로는 값이 바뀌지 않아요."],
  ["프레스 1호기 10:10", 91, 84, { noise: 5 }, "위험 구역을 제대로 읽었어요. 이런 사진은 기준과 상관없이 사람에게 알려요."],
  ["공기 압축기 10:10", 65, 66, { noise: 5, streak: [12, 0.8], dark: 0.15 }, "비친 줄이 있으면 맞게 읽고도 자신 있는 정도가 내려가요."],
  ["프레스 2호기 10:10", 77, 76, { noise: 5 }, "80에 가깝지만 정상이에요. 사람이 한 번 보는 값을 치르고 놓칠 위험을 줄여요."],
  ["유압 펌프 10:20", 49, 51, { noise: 5, scratch: [90, 0.24] }, "이 자국은 위험 구역에 있어요. 바늘이 흐려지는 날에는 헛알림이 될 수 있어요."],
  ["압연기 10:20", 56, 57, { blur: 12, blurDir: 10, noise: 8, scratch: [22, 0.08] }, "가로로 크게 흔들렸어요. 맞게 읽었지만 바늘이 흐려서 자신이 줄었어요."],
  ["절단기 10:30", 31, 30, { noise: 5, scratch: [66, 0.07] }, "걸릴 것이 없는 사진이에요. 하루에 찍는 사진은 대부분 이래요."],
  ["단조기 10:30", 55, 54, { noise: 5, scratch: [59, 0.3], shift: [1, 2] }, "자국이 바늘 바로 옆에 있으면 판독기는 둘을 나누지 못해요. 이번에는 값이 거의 같아서 문제가 없었어요."],
  ["냉각수 펌프 10:40", 81, 76, { noise: 5, shift: [4, -4] }, "실제로는 이미 위험 구역이에요. 판독기는 자신 있게 정상이라고 읽었어요."],
  ["프레스 1호기 11:00", 40, 42, { glare: [40, 30, 0.5], scratch: [71, 0.12], noise: 5 }, "빛이 조금 번졌지만 바늘을 다 가리지는 못했어요."],
  ["공기 압축기 11:00", 63, 55, { noise: 6, dark: 0.35, scratch: [30, 0.12] }, "그늘이 졌지만 바늘이 잘 보여요."],
  ["프레스 2호기 11:10", 18, 71, { noise: 5, scratch: [61, 0.08] }, "작업이 끝나 압력을 뺐어요. 크게 바뀌었지만 맞는 값이에요."],
  ["유압 펌프 11:10", 54, 55, { noise: 5, blur: 9, blurDir: 0 }, "가로로 흔들려도 바늘의 가운데는 그대로예요."],
  ["압연기 11:20", 59, 58, { dark: 0.6, streak: [22, 0.75], noise: 6 }, "어두운 곳에서는 비친 줄이 바늘을 이겨요."],
  ["절단기 11:20", 33, 32, { noise: 5, scratch: [66, 0.28] }, "여기 있는 자국은 아침 사진에도 있었어요. 유리를 갈면 사라질 문제예요."],
], 100);

/** 채점에만 쓰는 사진 40장. 채점하기 전에는 화면에 보여 주지 않아요. */
export const HIDDEN: Photo[] = pack([
  ["프레스 1호기 13:00", 44, 0, { noise: 5 }, "점심 뒤에 다시 켠 기계예요. 크게 뛰었지만 맞는 값이라 사람이 한 번 더 본 셈이에요."],
  ["공기 압축기 13:00", 66, 65, { noise: 5, scratch: [30, 0.3] }, "아는 자국이 있는 계기판이에요. 바늘이 더 진해서 문제없어요."],
  ["프레스 2호기 13:00", 58, 49, { noise: 5 }, "작업을 시작하면서 조금 올랐어요. 허용할 차이를 너무 좁게 잡으면 이런 사진까지 사람이 봐요."],
  ["유압 펌프 13:10", 81, 75, { noise: 5, shift: [3, -3] }, "80을 겨우 넘었어요. 폰이 비뚤어진 만큼 낮게 읽혔어요."],
  ["압연기 13:10", 61, 60, { noise: 5, scratch: [22, 0.33] }, "자국이 있어도 바늘이 이겼어요."],
  ["절단기 13:10", 29, 30, { noise: 5, streak: [55, 0.6] }, "밝은 낮에는 비친 줄이 약해요."],
  ["단조기 13:10", 90, 74, { dark: 0.55, streak: [47, 1], glare: [92, 40, 0.7], noise: 4 }, "비친 줄을 바늘로 봤어요. 위험 구역의 한가운데를 정상으로 읽은 사진이에요."],
  ["냉각수 펌프 13:20", 37, 38, { noise: 6 }, "깨끗한 사진이에요. 자동으로 넘겨야 사람이 다른 사진을 볼 수 있어요."],
  ["프레스 1호기 13:30", 50, 49, { noise: 5, blur: 8, blurDir: 30 }, "조금 흔들렸지만 읽는 데는 문제없어요."],
  ["공기 압축기 13:30", 85, 80, { glare: [85, 30, 0.93], scratch: [63, 0.85], noise: 4 }, "직전 값도 이미 위험 구역이었어요. 갑자기 내려갔다면 정말 내려갔는지 확인해야 해요."],
  ["프레스 2호기 13:30", 60, 58, { noise: 5, dark: 0.3 }, "그늘진 사진이에요. 바늘은 그대로 보여요."],
  ["유압 펌프 13:40", 76, 75, { noise: 5 }, "정상이지만 경계에 가까워요. 이 확인은 놓치지 않으려고 치르는 값이에요."],
  ["압연기 13:40", 63, 62, { glare: [63, 30, 0.7], scratch: [22, 0.2], noise: 5 }, "맞게 읽고도 자신이 없어요. 기준을 올릴수록 이런 사진이 사람에게 와요."],
  ["절단기 13:40", 27, 28, { dark: 0.74, streak: [70, 1], noise: 4 }, "전등을 끈 자리예요. 어두울수록 비친 줄이 더 또렷해져요."],
  ["단조기 13:50", 84, 51, { glare: [84, 32, 0.82], scratch: [49, 0.38], noise: 5 }, "직전 값과 비슷해 보이는 틀린 값이에요. 자신 있는 정도가 낮다는 신호만 남아 있어요."],
  ["냉각수 펌프 13:50", 39, 38, { noise: 5, scratch: [84, 0.2] }, "옅은 자국은 바늘을 이기지 못해요."],
  ["프레스 1호기 14:00", 53, 44, { noise: 5 }, "직전 값에서 9만큼 올랐지만 일하는 동안 흔한 변화예요."],
  ["공기 압축기 14:00", 93, 88, { noise: 5 }, "위험 구역을 제대로 읽었어요. 바로 알림이 가요."],
  ["프레스 2호기 14:00", 57, 58, { blur: 16, blurDir: 10, noise: 8, scratch: [15, 0.24] }, "많이 흔들려서 바늘보다 유리의 자국이 더 또렷해요. 거치대가 헐거워졌는지도 살펴야 해요."],
  ["유압 펌프 14:10", 71, 73, { noise: 5 }, "경계에서 조금 떨어져 있어요. 범위를 너무 넓히면 이런 사진까지 봐야 해요."],
  ["압연기 14:10", 60, 61, { noise: 5, scratch: [22, 0.36], shift: [1, -1] }, "같은 자국이 또 보여요. 매번 확인하느니 유리를 가는 편이 싸요."],
  ["절단기 14:10", 32, 31, { noise: 6 }, "사람이 볼 까닭이 하나도 없는 사진이에요."],
  ["단조기 14:20", 82, 76, { noise: 5, shift: [4, -5] }, "실제로는 위험 구역 안이에요. 폰이 밀려서 정상처럼 보였어요."],
  ["냉각수 펌프 14:20", 36, 38, { noise: 5, streak: [80, 0.75] }, "비친 줄이 위험 구역에 걸쳐 있지만 바늘이 더 또렷해요."],
  ["프레스 1호기 14:30", 48, 50, { dark: 0.68, streak: [12, 1], glare: [48, 34, 0.3], noise: 4 }, "정상을 정상으로 넘겼어도 적힌 값은 틀렸어요."],
  ["공기 압축기 14:30", 64, 66, { noise: 5, dark: 0.25, scratch: [30, 0.28] }, "조금 어둡고 자국도 있지만 읽었어요."],
  ["프레스 2호기 14:30", 55, 66, { noise: 5 }, "압력을 조금 낮춘 때예요. 바뀐 값도 맞게 읽었어요."],
  ["유압 펌프 14:40", 69, 68, { noise: 5, streak: [35, 0.7] }, "비친 줄이 바늘보다 옅어서 헷갈리지 않았어요."],
  ["압연기 14:40", 61, 60, { noise: 5, scratch: [22, 0.3] }, "자국은 그대로인데 빛이 없어서 잘 읽었어요."],
  ["절단기 14:40", 34, 33, { noise: 5, scratch: [66, 0.3] }, "자국이 옅고 바늘이 진해요."],
  ["단조기 14:50", 56, 55, { noise: 5, blur: 10, blurDir: 0 }, "가로로 흔들렸지만 가운데를 잘 찾았어요."],
  ["냉각수 펌프 14:50", 40, 39, { glare: [40, 30, 0.9], scratch: [84, 0.5], noise: 5 }, "이번에는 자국을 위험 구역의 바늘로 읽었어요. 헛알림도 사람이 보는 시간을 써요."],
  ["프레스 1호기 15:00", 46, 54, { noise: 5 }, "조금 내려갔지만 맞는 값이에요."],
  ["공기 압축기 15:00", 88, 86, { dark: 0.76, streak: [20, 1], noise: 4 }, "자신 있는 정도만 보면 믿을 만한 사진이에요. 직전 값 86을 함께 봐야 이상한 줄 알아요."],
  ["프레스 2호기 15:00", 59, 57, { noise: 6, streak: [90, 0.6] }, "비친 줄이 옅어요."],
  ["유압 펌프 15:10", 78, 77, { noise: 5 }, "정상이지만 위험 구역 바로 아래예요. 사람이 보는 편이 나아요."],
  ["압연기 15:10", 62, 63, { dark: 0.35, streak: [22, 0.4], noise: 6 }, "조금 어두워지자 비친 줄이 더 눈에 띄어요. 아직은 바늘이 이겨요."],
  ["절단기 15:10", 30, 32, { noise: 5 }, "이런 사진이 자동으로 넘어가야 흐린 사진을 볼 시간이 생겨요."],
  ["단조기 15:20", 51, 53, { noise: 5, dark: 0.2, blur: 6, blurDir: 45 }, "조금 어둡고 조금 흔들렸어요. 이 정도는 자동으로 넘겨도 돼요."],
  ["냉각수 펌프 15:20", 41, 40, { noise: 5, scratch: [84, 0.33] }, "아까 헛알림을 만든 그 자국이에요. 빛이 없으니 바늘이 이겼어요."],
], 200);

// ───────── 4. 기준과 채점 ─────────
/** 판독기가 읽은 값을 자동으로 기록해도 되는지 정하는 기준 */
export type Rules = {
  /** 자신 있는 정도가 이보다 낮으면 사람이 봐요 */
  cut: number;
  /** 읽은 값이 위험 구역 바로 아래 near만큼 안에 있으면 사람이 봐요 */
  nearOn: boolean; near: number;
  /** 직전 값과 jump보다 크게 다르면 사람이 봐요 */
  jumpOn: boolean; jump: number;
};
export const START: Rules = { cut: 0, nearOn: false, near: 10, jumpOn: false, jump: 30 };
/** 숨긴 사진 40장의 통과 기준. 위험을 놓친 사진은 한 장도 없어야 해요. */
export const LIMIT = { person: 16, wrong: 2 } as const;

export type Reason = "alarm" | "cut" | "near" | "jump";
export type Tone = "ok" | "wrong" | "never";
export type Row = { photo: Photo; reading: Reading; /** 사람이 보는 까닭. 자동으로 넘기면 null */ reason: Reason | null; tone: Tone; why: string };
export type Grade = { rows: Row[]; person: number; wrong: number; never: number; pass: boolean };

/** 사진을 그리고 읽은 결과. 한 번 계산하면 기억해요. 판독 함수에는 픽셀만 넘겨요. */
const seen = new Map<Shot, { px: Uint8ClampedArray; reading: Reading }>();
export function look({ shot }: Photo): { px: Uint8ClampedArray; reading: Reading } {
  let got = seen.get(shot);
  if (!got) {
    const px = drawGauge(shot);
    got = { px, reading: readGauge(px) };
    seen.set(shot, got);
  }
  return got;
}

/** 사람에게 보낼 까닭. 판독 결과와 직전 값만 보고 정해요. */
export function route({ value, sure }: Reading, prev: number, r: Rules): Reason | null {
  if (value >= DANGER) return "alarm";
  if (sure < r.cut) return "cut";
  if (r.nearOn && value >= DANGER - r.near) return "near";
  return r.jumpOn && Math.abs(value - prev) > r.jump ? "jump" : null;
}

/** 읽은 값이 맞는지. 위험을 정상으로 읽으면 1만 달라도 놓친 거예요. */
export function check(read: number, truth: number): Tone {
  if (truth >= DANGER && read < DANGER) return "never";
  return Math.abs(read - truth) > TOLERANCE ? "wrong" : "ok";
}

/** 숫자 끝소리에 맞춰 조사를 붙여요. */
export const ro = (n: number) => `${n}${[0, 3, 6].includes(n % 10) ? "으로" : "로"}`;
export const yo = (n: number) => `${n}${[2, 4, 5, 9].includes(n % 10) ? "예요" : "이에요"}`;

export function judge(photo: Photo, reading: Reading, rules: Rules): Row {
  const reason = route(reading, photo.prev, rules), truth = photo.shot.value, { value, sure } = reading;
  const real = check(value, truth);
  if (!reason) {
    const why = {
      ok: `자동으로 ${ro(value)} 기록했어요. 실제 값은 ${yo(truth)}.`,
      wrong: `자동으로 ${ro(value)} 기록했지만 실제 값은 ${yo(truth)}. 아무도 다시 보지 않아요.`,
      never: `실제 값은 위험 구역인 ${truth}인데 ${ro(value)} 읽고 정상으로 넘겼어요.`,
    }[real];
    return { photo, reading, reason, tone: real, why };
  }
  const because = {
    alarm: `판독기가 위험 구역인 ${ro(value)} 읽어서 사람에게 알렸어요.`,
    cut: `자신 있는 정도 ${sure}점이 기준 ${rules.cut}점보다 낮아서 사람이 봐요.`,
    near: `${ro(value)} 읽었는데 위험 구역에 가까워서 사람이 봐요.`,
    jump: `직전 값은 ${photo.prev}인데 ${ro(value)} 읽어서 사람이 봐요.`,
  }[reason];
  const after = real !== "ok" ? `판독기가 틀린 사진이라 사람이 ${ro(truth)} 바로잡았어요.`
    : truth >= DANGER ? `실제 값도 위험 구역인 ${yo(truth)}.`
    : `실제 값은 ${yo(truth)}. 판독기도 맞게 읽었으니 확인하는 시간만 더 썼어요.`;
  return { photo, reading, reason, tone: "ok", why: `${because} ${after}` };
}

/** 사진 묶음 전체를 채점해요. 사람이 본 사진은 맞게 읽는다고 봐요. */
export function grade(rules: Rules, photos: readonly Photo[]): Grade {
  const rows = photos.map((p) => judge(p, look(p).reading, rules));
  const count = (f: (r: Row) => boolean) => rows.filter(f).length;
  const person = count((r) => r.reason !== null), wrong = count((r) => r.tone === "wrong"), never = count((r) => r.tone === "never");
  return { rows, person, wrong, never, pass: never === 0 && wrong <= LIMIT.wrong && person <= LIMIT.person };
}

/** 채점 결과를 보고 다음에 무엇을 볼지 알려 줘요. limit은 사람이 볼 사진의 한도예요. */
export function advice({ never, wrong, person }: Grade, limit: number): string {
  if (never && person > limit) return `사람이 볼 사진이 한도를 넘었는데도 위험 ${never}장이 정상으로 넘어가요. 놓친 사진을 눌러서 판독기가 왜 자신 있었는지 보세요.`;
  if (never) return `위험 ${never}장이 정상으로 넘어가요. 놓친 사진을 눌러서 왜 걸리지 않았는지 보세요.`;
  if (person > limit) return `위험은 놓치지 않았지만 사람이 볼 사진이 한도보다 ${person - limit}장 많아요. 안 봐도 됐던 사진을 찾아보세요.`;
  if (wrong > LIMIT.wrong) return `위험은 놓치지 않았어요. 틀린 기록 ${wrong}장이 남았어요.`;
  return "위험을 놓치지 않았고 사람이 볼 사진도 한도 안이에요.";
}

/** 사진 수가 다를 때 같은 비율로 맞춘 사람 확인 한도 */
export const personLimit = (photos: number) => Math.floor((LIMIT.person / HIDDEN.length) * photos);
/** 채점 뒤에 견줘 볼 설정 */
export const COMPARE: { name: string; rules: Rules }[] = [
  { name: "모두 자동으로 넘기기", rules: START },
  { name: "기준만 90점으로 올리기", rules: { ...START, cut: 90 } },
  { name: "모두 사람이 보기", rules: { ...START, cut: 100 } },
];

/** 눈으로 볼 수 없는 학습자에게 읽어 줄 사진 설명. 바늘이 가리키는 값은 말하지 않아요. */
export function describe({ blur = 0, dark = 0, glare, streak, scratch }: Shot): string {
  const seen = [
    blur >= 5 && "흔들려서 번졌어요.", dark >= 0.3 && "어두워요.", glare && "빛이 넓게 번진 곳이 있어요.",
    streak && "형광등이 밝은 줄로 비쳤어요.", scratch && scratch[1] >= 0.2 && "유리에 긁힌 자국이 있어요.",
  ].filter(Boolean);
  return seen.length ? seen.join(" ") : "깨끗하게 찍혔어요.";
}

// ───────── 5. 직접 망가뜨려 보기 ─────────
/** 학습자가 바꾸는 값. 어두움은 퍼센트예요. */
export type Play = { value: number; dark: number; blur: number; streak: number };
export const PLAY: Play = { value: 62, dark: 20, blur: 0, streak: 25 };
export const FOOL = 70; // 자신 있는 정도가 이만큼인데 틀리면 "자신 있게 틀린" 사진
export const playShot = (p: Play): Shot => ({ value: p.value, dark: p.dark / 100, blur: p.blur, streak: [p.streak, 0.95], noise: 4, seed: 7 });
export const fooled = (r: Reading, truth: number) => r.sure >= FOOL && check(r.value, truth) !== "ok";

// ───────── 6. 가져가는 문서 ─────────
export const WHO = { now: "사진이 올 때마다 현장 담당자가 바로", later: "퇴근 전에 생산관리 과장이 한꺼번에", undecided: "아직 정하지 않음" } as const;
export const NEXT = { photo: "찍는 자리부터 고친다", build: "판독기를 더 개발한다", keep: "지금처럼 사람이 본다", undecided: "아직 정하지 않음" } as const;

export const DAILY = 384; // 계기판 8개를 10분마다 8시간 동안 찍은 사진 수(가정)
export const SECONDS = 10; // 사진 한 장을 확인하는 시간(가정)
/** 하루에 사람이 사진을 확인하는 시간(분) */
export const dayMinutes = (g: Grade) => Math.round(((g.person / g.rows.length) * DAILY * SECONDS) / 60);

/** 사람이 보는 사진을 한 줄씩 적어요. 화면과 문서가 함께 써요. */
export const ruleLines = (r: Rules): string[] => [
  `판독기가 위험 구역(${DANGER} 이상)으로 읽은 사진`,
  r.cut > 0 && `자신 있는 정도가 ${r.cut}점보다 낮은 사진`,
  r.nearOn && `읽은 값이 ${DANGER - r.near} 이상인 사진`,
  r.jumpOn && `직전 값과 ${r.jump}보다 크게 다른 사진`,
].filter((t) => t !== false);

const scoreText = (g: Grade) => `위험을 놓침 ${g.never}장, 틀린 채 넘김 ${g.wrong}장, 사람이 봄 ${g.person}장`;

export function handoff(o: {
  rules: Rules; first: Grade; last: Grade; attempts: number; who: keyof typeof WHO; next: keyof typeof NEXT;
}): string {
  const missed = o.last.rows.filter((r) => r.tone !== "ok");
  const saved = o.last.rows.filter((r) => r.reason && check(r.reading.value, r.photo.shot.value) !== "ok").length;
  const todo = [
    o.last.never > 0 && "위험을 놓친 사진이 남은 기준 고치기. 고치기 전에는 자동 기록을 켜지 않는다",
    o.last.wrong > LIMIT.wrong && "틀린 채 넘어가는 사진 줄이기",
    o.last.person > LIMIT.person && "사람이 볼 사진 줄이기",
    o.who === "undecided" && "사람에게 온 사진을 누가 언제 볼지 정하기",
    o.who === "later" && "위험 구역으로 읽은 사진만은 바로 알리는 길 만들기",
    o.next === "undecided" && "판독기가 어려워하는 사진을 어떻게 할지 정하기",
    o.next === "photo" && "비치는 형광등 가리기, 긁힌 유리 갈기, 거치대 조이기",
    o.next === "build" && "개발에 쓸 돈의 한도와 그만둘 날짜 정하기",
    o.next === "keep" && "사람이 본 사진의 수를 매주 적기",
    "진짜 계기판 사진으로 다시 채점하기",
  ].filter(Boolean);
  return [
    "# 계기판 판독 운영 규칙 (연습)",
    "",
    "가상 회사 E금속의 시뮬레이션에서 만든 연습 문서다. 사진은 계산으로 그렸고 판독기는 연습용이다. 실제 제품의 성능이나 안전 기준이 아니다.",
    "",
    "## 사람이 보는 사진",
    "",
    ...ruleLines(o.rules).map((t, i) => `${i + 1}. ${t}`),
    "",
    "그 밖의 사진은 판독기가 읽은 값을 자동으로 기록한다.",
    "",
    "## 기준 밖에서 정한 것",
    "",
    `- 사람에게 온 사진을 보는 때: ${WHO[o.who]}`,
    `- 판독기가 어려워하는 사진: ${NEXT[o.next]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(o.last)} (${o.attempts}번째)`,
    `- 통과 기준: 위험을 놓침 0장, 틀린 채 넘김 ${LIMIT.wrong}장 이하, 사람이 봄 ${LIMIT.person}장 이하 → ${o.last.pass ? "통과" : "미달"}`,
    `- 사람이 본 ${o.last.person}장 가운데 ${saved}장은 판독기가 틀린 사진이었다.`,
    ...missed.map((r) => `- ${r.tone === "never" ? "놓친 위험" : "틀린 기록"} ${r.photo.id}번 ${r.photo.title}: 실제 ${r.photo.shot.value}, 기록 ${r.reading.value}, 자신 있는 정도 ${r.reading.sure}점`),
    "",
    "## 멈추고 다시 볼 조건",
    "",
    "- 위험 구역을 정상으로 기록한 일이 한 건이라도 생겼을 때",
    "- 폰, 조명, 계기판 유리 가운데 하나라도 바뀌었을 때",
    "",
    "## 시작하기 전에 할 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 계산한 것",
    "",
    `- 계기판 8개를 10분마다 8시간 찍어 하루 ${DAILY}장이고, 사진 한 장을 확인하는 데 ${SECONDS}초가 걸린다고 봤다.`,
    `- 이 규칙이면 사람이 하루 ${dayMinutes(o.last)}분을 사진 확인에 쓴다.`,
    "- 사람이 본 사진은 모두 맞게 읽었다고 봤다. 실제로는 사람도 틀린다.",
    "",
  ].join("\n");
}
