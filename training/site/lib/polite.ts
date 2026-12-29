// 로드맵 문서의 "~다" 문장을 화면 말투인 "~요"로 바꿔요. 뜻과 낱말은 그대로 두고 문장 끝만 바꿔요.
const BASE = 0xac00;
const JONG_N = 4; // ㄴ 받침
const JONG_L = 8; // ㄹ 받침
const split = (ch: string) => {
  const n = ch.charCodeAt(0) - BASE;
  return n >= 0 && n < 11172 ? { cho: Math.floor(n / 588), jung: Math.floor((n % 588) / 28), jong: n % 28 } : null;
};
const join = (cho: number, jung: number, jong = 0) => String.fromCharCode(BASE + cho * 588 + jung * 28 + jong);
/** ㅏ, ㅑ, ㅗ 뒤에는 "아", 나머지 뒤에는 "어" */
const bright = (jung: number) => jung === 0 || jung === 2 || jung === 8;

/** 규칙에서 벗어나는 말. 어간(다를 뺀 앞부분)의 끝과 견줘요 */
const IRREGULAR: [RegExp, string][] = [
  [/아니$/, "아니에요"], [/하$|한$/, "해요"], [/된$/, "돼요"], [/않는$/, "않아요"],
  [/(만|거|머|곁)?든$/, "$1들어요"], [/고른$/, "골라요"], [/다르$/, "달라요"], [/따른$/, "따라요"], [/부른$/, "불러요"], [/모은$/, "모아요"],
  [/(구조|문제|사례|업무|출처|그대로)$/, "$1예요"],
  [/묻는$/, "물어요"], [/건$/, "걸어요"], [/크$/, "커요"], [/쉽$/, "쉬워요"], [/어렵$/, "어려워요"],
];

function stem(s: string): string | null {
  for (const [re, to] of IRREGULAR) if (re.test(s)) return s.replace(re, to);
  const last = s.at(-1) ?? "";
  const c = split(last);
  if (!c) return null;
  const head = s.slice(0, -1);
  if (last === "는") { // 막는다, 적는다
    const p = split(head.at(-1) ?? "");
    return p?.jong ? head + (bright(p.jung) ? "아요" : "어요") : null;
  }
  if (last === "이") { // 원본이다
    return `${s}에요`;
  }
  if (c.jong === JONG_N) { // 남긴다, 바꾼다, 둔다, 본다, 쓴다
    const j = c.jung;
    if (j === 20) return head + join(c.cho, 6) + "요"; // ㅣ → ㅕ
    if (j === 13) return head + join(c.cho, 14) + "요"; // ㅜ → ㅝ
    if (j === 8) return head + join(c.cho, 9) + "요"; // ㅗ → ㅘ
    if (j === 18) return head + join(c.cho, 4) + "요"; // ㅡ → ㅓ
    return head + join(c.cho, j) + "요"; // 보낸다, 간다
  }
  if (c.jong && c.jong !== JONG_L) return s + (bright(c.jung) ? "아요" : "어요"); // 있다, 없다, 같다, 넓다
  return null;
}

export const polite = (text: string) => text.replace(/([가-힣]+)다(?=[.?!]|$)/g, (all, s: string) => (/[했됐겠었았]$/.test(s) ? `${s}어요` : stem(s) ?? all)).replace(/\.$/, "");
