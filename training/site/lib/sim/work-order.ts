// "네 나라 말로 보낸 작업 지시" 시뮬레이션(/ax/sim/work-order/)의 지시 문장과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-work-order.test.mjs)가 같은 함수를 써요. 회사, 지시, 번역 결과, 시간은 모두 지어낸 것이에요.

// ───────── 1. 답을 받은 뒤 ─────────
export type Reply = "start" | "again" | "tell";
export const OPENING = {
  say: "2호 탱크 밸브 안 잠그고 물 빼면 안 돼. 세척액 넘어가.",
  back: "2호 탱크는 밸브를 잠그지 말고 물을 빼세요. 세척액이 넘어갑니다.",
} as const;
export const REPLIES: Record<Reply, { title: string; desc: string; head: string; after: string }> = {
  start: { title: "바로 시작한다", desc: "네 명 모두 답했으니 작업을 시작해요.", head: "작업이 반대로 됐어요", after: "밸브를 연 채로 물을 뺐어요. 세척액이 옆 탱크로 넘어가서 제품 120개를 버렸어요. 다친 사람은 없어요." },
  again: { title: "이해했는지 묻는다", desc: "“다들 이해했죠?”라고 한 번 더 보내요.", head: "“네”를 듣고도 작업이 반대로 됐어요", after: "네 명 모두 “네, 이해했어요”라고 답했어요. 그리고 밸브를 연 채로 물을 뺐어요. 제품 120개를 버렸고, 다친 사람은 없어요." },
  tell: { title: "첫 동작을 묻는다", desc: "“무엇부터 할 건가요?”라고 물어요.", head: "시작하기 전에 멈췄어요", after: "두 명이 “밸브는 열어 두고 물부터 빼요”라고 답했어요. 그래서 작업을 멈췄어요. 지난주에는 같은 문장을 보내고 묻지 않아서 제품 120개를 버렸어요." },
};

// ───────── 문장에서 뜻이 바뀌는 까닭 ─────────
export type Fault = "order" | "neg" | "slang" | "unit" | "who" | "known";
export type Rule = Exclude<Fault, "known">;
export const FAULTS: Record<Fault, string> = {
  order: "순서", neg: "아니라는 말", slang: "현장말", unit: "단위", who: "누가 할지", known: "알던 방식",
};
export const RULES: Record<Rule, { title: string; desc: string }> = {
  order: { title: "할 일을 순서대로 번호 붙이기", desc: "한 줄에 한 동작만 써요." },
  neg: { title: "하지 말라는 말을 할 일로 바꾸기", desc: "“안 하면 안 돼” 대신 “먼저 하세요”라고 써요." },
  slang: { title: "현장말을 풀어 쓰기", desc: "그 말을 처음 듣는 사람도 아는 말로 써요." },
  unit: { title: "숫자에 단위 쓰기", desc: "cm, L, 개, 분처럼 끝까지 적어요." },
  who: { title: "누가 할지 쓰기", desc: "할 사람과 비켜 있을 사람을 적어요." },
};
export const RULE_MAX = 3;

// ───────── 2. 문장 고치기 ─────────
export const LANGS = ["가", "나", "다", "라"] as const;
/** back: 되돌린 번역. langs에 적힌 언어에서만 뜻이 바뀌고, 나머지는 same으로 돌아와요. */
export type Option = { text: string; ok: boolean; same: string; back?: string; langs?: string; answer: string };
export type Part = string | { fault: Rule; options: Option[] };
export type Sentence = { id: string; title: string; want: string; parts: Part[]; note: string };
export const SENTENCES: Sentence[] = [
  {
    id: "1", title: "탱크 씻기", want: "밸브 잠그기, 물 빼기, 펌프 끄기, 세척액 넣기 순서예요.",
    parts: [{ fault: "order", options: [
      { text: "밸브 잠그고 물 빼고 세척액 넣기 전에 펌프 꺼.", ok: false, same: "밸브를 잠그고 물을 빼고 세척액을 넣기 전에 펌프를 끄세요.", back: "펌프를 끄세요. 그다음 밸브를 잠그고 물을 빼고 세척액을 넣으세요.", langs: "나다", answer: "펌프부터 끌게요." },
      { text: "세척액 넣기 전에 펌프 꺼. 그 전에 밸브 잠그고 물 빼.", ok: false, same: "세척액을 넣기 전에 펌프를 끄세요. 그 전에 밸브를 잠그고 물을 빼세요.", back: "세척액을 넣기 전에 펌프를 끄세요. 그리고 밸브를 잠그고 물을 빼세요.", langs: "가나다", answer: "펌프를 끄고 나서 밸브를 잠글게요." },
      { text: "1. 밸브를 잠그세요. 2. 물을 빼세요. 3. 펌프를 끄세요. 4. 세척액을 넣으세요.", ok: true, same: "1. 밸브를 잠그세요. 2. 물을 빼세요. 3. 펌프를 끄세요. 4. 세척액을 넣으세요.", answer: "밸브를 잠그고, 물을 빼고, 펌프를 끈 다음 세척액을 넣을게요." },
    ] }],
    note: "‘전에’가 어디까지 걸리는지 한국어로 읽어도 헷갈려요. 번호를 붙이면 순서가 하나로 정해져요.",
  },
  {
    id: "2", title: "볼트 조이기", want: "볼트 8개를 모두 끼우고, 손으로 돌아가는 데까지만 조여요.",
    parts: ["볼트 8개는 ", { fault: "neg", options: [
      { text: "다 조이지 마.", ok: false, same: "끝까지 조이지 마세요.", back: "하나도 조이지 마세요.", langs: "가라", answer: "볼트는 조이지 않고 옆에 둘게요." },
      { text: "모두 끼우고, 손으로 돌아가는 데까지만 조이세요.", ok: true, same: "모두 끼우고, 손으로 돌릴 수 있는 만큼만 조이세요.", answer: "8개를 다 끼우고 손으로만 조일게요. 공구는 안 써요." },
      { text: "전부 조이면 안 돼.", ok: false, same: "전부 조이면 안 됩니다.", back: "일부만 조이세요.", langs: "가나라", answer: "네 개만 조일게요." },
    ] }],
    note: "‘다 조이지 마’에는 뜻이 두 가지예요. 하지 말 일보다 할 일을 적으면 갈리지 않아요.",
  },
  {
    id: "3", title: "퇴근 준비", want: "내일 쓸 금형을 작업대에 올려 두고 기계를 꺼요.",
    parts: [{ fault: "slang", options: [
      { text: "내일 거 단도리 해 놓고", ok: false, same: "내일 것을 단도리 해 놓고", answer: "단도리가 뭔지 몰라서 작업대를 닦을 생각이었어요." },
      { text: "내일 쓸 금형을 작업대에 올려 두고", ok: true, same: "내일 쓸 금형을 작업대에 올려놓고", answer: "내일 쓸 금형을 작업대에 올릴게요." },
      { text: "내일 거 준비 좀 해 놓고", ok: false, same: "내일 것을 조금 준비해 놓고", answer: "무엇을 준비할지 몰라서 장갑을 꺼내 두려고 했어요." },
    ] }, " ", { fault: "slang", options: [
      { text: "시마이해.", ok: false, same: "시마이하세요.", answer: "시마이도 처음 듣는 말이에요." },
      { text: "정리해.", ok: false, same: "정리하세요.", answer: "정리하라고 했으니 바닥을 쓸게요." },
      { text: "기계를 끄세요.", ok: true, same: "기계를 끄세요.", answer: "기계를 끄고 갈게요." },
    ] }],
    note: "앱이 모르는 말을 소리 그대로 옮기면 되돌린 번역도 원래 문장과 똑같아요. 읽는 사람만 뜻을 몰라요.",
  },
  {
    id: "4", title: "세척제 섞기", want: "물 18L에 세척제 400mL를 넣어요.",
    parts: ["세척제는 ", { fault: "unit", options: [
      { text: "물 한 말에 두 컵 넣어.", ok: false, same: "물 한 말에 두 컵 넣으세요.", back: "물 한 통에 두 컵 넣으세요.", langs: "가나다라", answer: "큰 물통을 채우고 종이컵으로 두 번 넣을게요." },
      { text: "물 18에 400 넣어.", ok: false, same: "물 18에 400을 넣으세요.", back: "물 18컵에 400g을 넣으세요.", langs: "나라", answer: "저울로 400g을 잴게요." },
      { text: "물 18L에 400mL 넣으세요.", ok: true, same: "물 18L에 400mL를 넣으세요.", answer: "물 18L를 받고 눈금컵으로 400mL를 넣을게요." },
    ] }],
    note: "‘말’은 약 18L예요. 단위를 빼면 읽는 사람이 채워 넣어야 해요.",
  },
  {
    id: "5", title: "짐 내리기", want: "3조 조장만 고리를 풀고 나머지는 노란 선 밖에 있어요.",
    parts: ["짐이 바닥에 닿으면 ", { fault: "who", options: [
      { text: "고리 풀어.", ok: false, same: "고리를 푸세요.", answer: "네 명 모두 “다른 사람이 풀 줄 알았어요”라고 해요." },
      { text: "3조 조장이 고리를 푸세요. 나머지는 노란 선 밖에 계세요.", ok: true, same: "3조 조장이 고리를 푸세요. 나머지는 노란 선 밖에 계세요.", answer: "3조 조장이 풀고, 저희는 노란 선 밖에 있을게요." },
      { text: "꼭 고리 풀어 주세요.", ok: false, same: "반드시 고리를 풀어 주세요.", answer: "네 명 모두 “제가 풀게요”라고 해요. 한꺼번에 짐 옆으로 가게 돼요." },
    ] }],
    note: "한국어는 누가 하는지 자주 빼요. 되돌린 번역에도 빠져 있어서 두 문장만 견주면 놓쳐요.",
  },
];
/** 문장마다 고른 표현의 번호를 차례로 담아요. 처음은 모두 0이에요. */
export type Edits = Record<string, number[]>;
export const NO_EDITS: Edits = Object.fromEntries(SENTENCES.map((s) => [s.id, s.parts.filter((p) => typeof p !== "string").map(() => 0)]));
export type Sent = { text: string; backs: { langs: string; text: string; same: boolean }[]; answers: string[]; backOk: boolean; ok: boolean };

/** 문장 하나를 네 언어로 보내고 되돌려요. */
export function send(s: Sentence, picks: readonly number[]): Sent {
  let k = 0;
  const parts = s.parts.map((p) => (typeof p === "string" ? p : p.options[picks[k++]]));
  const backs: Sent["backs"] = [];
  for (const lang of LANGS) {
    const moved = (o: Option) => o.back !== undefined && !!o.langs?.includes(lang);
    const text = parts.map((p) => (typeof p === "string" ? p : moved(p) ? p.back : p.same)).join("");
    const old = backs.find((b) => b.text === text);
    if (old) old.langs += `, ${lang}`;
    else backs.push({ langs: lang, text, same: !parts.some((p) => typeof p !== "string" && moved(p)) });
  }
  const chosen = parts.filter((p): p is Option => typeof p !== "string");
  return {
    text: parts.map((p) => (typeof p === "string" ? p : p.text)).join(""), backs, answers: chosen.map((o) => o.answer),
    backOk: backs.every((b) => b.same), ok: chosen.every((o) => o.ok),
  };
}

// ───────── 3. 확인 방법 ─────────
export type Way = "send" | "back" | "vetted" | "photo" | "show" | "talk";
const EVERY: readonly Fault[] = ["order", "neg", "slang", "unit", "who", "known"];
export const WAYS: Record<Way, { name: string; min: number; desc: string; catches: readonly Fault[]; limit: string }> = {
  send: { name: "그냥 보내기", min: 1, desc: "앱으로 옮겨서 보내요.", catches: [], limit: "보낸 뒤에 확인하지 않았어요." },
  back: { name: "되돌린 번역 보기", min: 2, desc: "번역을 한국어로 되돌려 원래 문장과 견줘요.", catches: ["order", "neg", "unit"], limit: "되돌린 번역이 원래 문장과 같아 보여서 놓쳤어요." },
  vetted: { name: "검수한 번역 쓰기", min: 3, desc: "두 말을 다 하는 동료가 미리 살핀 문장을 써요. 늘 하던 일만 만들어 뒀어요.", catches: EVERY, limit: "" },
  photo: { name: "사진 붙이기", min: 3, desc: "물건과 순서를 사진으로 보여 줘요.", catches: ["order", "slang"], limit: "사진에는 나오지 않는 내용이라 놓쳤어요." },
  show: { name: "해 보이게 하기", min: 7, desc: "시작하기 전에 작업자가 첫 동작을 보여 주고 함께 맞춰요.", catches: EVERY, limit: "" },
  talk: { name: "통역 부르기", min: 12, desc: "통역하는 사람을 불러 서로 묻고 답해요.", catches: EVERY, limit: "" },
};
export type Work = "usual" | "changed" | "fresh";
export type Kind = `${"danger" | "safe"}-${Work}`;
export const WORKS: Record<Work, string> = { usual: "늘 하던 일", changed: "오늘 달라진 일", fresh: "처음 하는 일" };
export const KINDS = (["danger", "safe"] as const).flatMap((d) => (Object.keys(WORKS) as Work[]).map((w): Kind => `${d}-${w}`));
export const kindName = (k: Kind) => {
  const [d, w] = k.split("-") as ["danger" | "safe", Work];
  return `${d === "danger" ? "다칠 수 있는 일" : "다칠 염려가 없는 일"}, ${WORKS[w]}`;
};
export type Policy = { rules: Rule[]; ways: Record<Kind, Way> };
const all = (w: Way) => Object.fromEntries(KINDS.map((k) => [k, w])) as Record<Kind, Way>;
export const START: Policy = { rules: [], ways: all("send") };

/** faults: 지시마다 숨어 있는 문제와 그 설명. miss: 못 잡았을 때 벌어진 일. 다친 사람은 나오지 않아요. */
export type Order = { id: string; title: string; say: string; danger: boolean; work: Work; faults: Partial<Record<Fault, string>>; miss: string };
const order = (id: string, danger: boolean, work: Work, title: string, say: string, faults: Order["faults"], miss = ""): Order => ({ id, title, say, danger, work, faults, miss });

export const PRACTICE: Order[] = [
  order("가", true, "usual", "프레스 청소", "프레스 전원 내리고 바리 치워.", { slang: "‘바리’는 쇠를 깎고 남은 날카로운 가장자리예요. 앱이 소리만 옮겼어요." }, "날카로운 것인 줄 모르고 장갑 없이 다가갔어요. 옆 사람이 멈춰 세웠어요."),
  order("나", true, "usual", "탱크 물 빼기", "펌프 끄고 물 빼기 전에 밸브 잠가.", { order: "펌프와 밸브 가운데 무엇이 먼저인지 갈려요." }, "펌프가 도는 동안 밸브를 잠갔어요. 압력이 올라 기계를 세웠어요."),
  order("다", true, "changed", "지게차 길", "오늘은 지게차가 뒷문으로 다닙니다.", { known: "문장도 번역도 맞아요. 뒷문은 어제까지 걸어 다니던 길이라 오늘도 그 길로 걸어갔어요." }, "지게차 앞으로 사람이 걸어왔어요. 운전자가 멈췄어요."),
  order("라", true, "fresh", "새 절단기", "멈춤 단추 안 누르고 덮개 열면 안 돼요. 초록 불이면 멈춘 거예요.", { neg: "아니라는 말이 두 번 나와서 단추를 누르지 말라는 뜻으로 옮겨졌어요.", known: "전에 쓰던 절단기는 초록 불이 켜지면 돌고 있다는 뜻이었어요." }, "날이 도는데 덮개를 열려고 했어요. 옆 사람이 멈춰 세웠어요."),
  order("마", false, "usual", "상자 접기", "큰 상자 50개를 접어 주세요.", {}),
  order("바", false, "changed", "포장 수", "오늘은 한 상자에 두 줄만 넣어 주세요.", { unit: "두 줄이 몇 개인지 적지 않았어요." }, "상자마다 개수가 달라서 다시 포장했어요."),
  order("사", false, "fresh", "새 이름표", "이름표를 붙이고 비닐 씌우기 전에 날짜를 찍어 주세요.", { order: "날짜를 찍는 때가 이름표를 붙이기 전인지 뒤인지 갈려요." }, "날짜가 이름표 밑에 가려져서 다시 붙였어요."),
  order("아", false, "usual", "제품 살피기", "기스 난 것은 빼 주세요.", { slang: "‘기스’는 흠집이에요. 앱이 소리만 옮겼어요." }, "흠집 난 제품이 함께 나갈 뻔했어요."),
];

export const HIDDEN: Order[] = [
  order("1", true, "usual", "롤러 닦기", "롤러 닦고 전원 켜기 전에 덮개 닫아.", { order: "덮개를 닫는 때가 닦기 전인지 켜기 전인지 갈려요." }, "덮개를 닫지 않고 전원을 켜려고 했어요."),
  order("2", false, "usual", "빈 상자 치우기", "빈 상자를 문 옆에 쌓아 주세요.", {}),
  order("3", true, "changed", "세척제 바꾸기", "오늘 온 세척제는 장갑 안 끼고 만지면 안 돼요.", { neg: "아니라는 말이 두 번 나와서 장갑을 끼지 말라는 뜻으로 옮겨졌어요." }, "장갑을 벗고 통을 열려고 했어요."),
  order("4", false, "fresh", "새 포장지", "포장지는 나라시 해서 붙여 주세요.", { slang: "‘나라시’는 고르게 펴는 일이에요. 앱이 소리만 옮겼어요." }, "포장지가 울어서 다시 붙였어요."),
  order("5", true, "fresh", "약품 섞기", "약품 두 컵을 물에 넣어. 다 되면 불러.", { unit: "컵의 크기를 적지 않았어요.", who: "넣을 사람을 적지 않아서 두 명이 따로 준비했어요." }, "정한 양보다 많은 약품을 넣으려고 했어요. 넣기 전에 멈췄어요."),
  order("6", false, "usual", "바닥 쓸기", "퇴근 전에 작업대 아래를 쓸어 주세요.", {}),
  order("7", true, "usual", "못 빼기", "빠루로 못 빼.", { slang: "‘빠루’는 못을 뽑는 쇠막대예요. 앱이 소리만 옮겼어요." }, "어떤 공구인지 몰라서 손으로 판을 들려고 했어요."),
  order("8", true, "changed", "비상 단추", "비상 단추를 문 왼쪽으로 옮겼습니다.", { known: "문장도 번역도 맞아요. 몸에 익은 자리가 오른쪽이라 연습 때 오른쪽부터 찾았어요." }, "단추를 누르기까지 오래 걸렸어요. 기계를 세워 두고 하던 연습이었어요."),
  order("9", false, "changed", "자르는 길이", "오늘은 테이프를 5씩 잘라 주세요.", { unit: "5cm인지 5mm인지 적지 않았어요." }, "길이가 다른 테이프를 버렸어요."),
  order("10", true, "usual", "짐 들어 올리기", "신호하면 줄 당겨.", { who: "신호할 사람과 당길 사람을 적지 않았어요." }, "두 명이 서로 다른 때에 줄을 당겨서 짐이 기울었어요."),
  order("11", true, "fresh", "새 가열로", "초록 불이 켜지면 문을 여세요.", { known: "문장도 번역도 맞아요. 전에 쓰던 가열로는 초록 불이 뜨겁다는 뜻이어서 사람마다 다르게 알고 있었어요." }, "식기 전에 문을 열려고 했어요."),
  order("12", false, "fresh", "새 검사표", "표 안 쓴 건 넘기면 안 돼요.", { neg: "아니라는 말이 두 번 나와서 표를 쓰지 말고 넘기라는 뜻으로 옮겨졌어요." }, "검사표가 빈 제품을 다시 검사했어요."),
  order("13", false, "changed", "점심시간", "오늘 점심은 12시 30분부터예요.", {}),
  order("14", true, "changed", "막힌 통로", "오늘은 3번 통로에 아시바 있으니 돌아가요.", { slang: "‘아시바’는 높은 곳에서 일하려고 세운 발판이에요. 앱이 소리만 옮겼어요." }, "발판 밑으로 걸어갔어요. 위에서 일하던 사람이 멈췄어요."),
  order("15", false, "usual", "모서리 다듬기", "모서리는 야스리로 한 번만 밀어 주세요.", { slang: "‘야스리’는 쇠를 가는 줄이에요. 앱이 소리만 옮겼어요." }, "젖은 천으로 닦아서 거친 부분이 남았어요."),
  order("16", true, "usual", "사다리 오르기", "아래에서 안 잡아 주면 올라가면 안 돼.", { neg: "아니라는 말이 두 번 나와서 잡아 주지 않아도 올라가라는 뜻으로 옮겨졌어요." }, "잡아 줄 사람 없이 사다리에 오르려고 했어요."),
  order("17", false, "fresh", "새 접착제", "접착제 바르고 판 붙이기 전에 말려 주세요.", { order: "말리는 때가 판을 붙이기 전인지 뒤인지 갈려요." }, "마르기 전에 붙여서 판이 떨어졌어요."),
  order("18", false, "usual", "나사 채우기", "나사를 통에 한 봉만 채워 주세요.", { unit: "봉지 크기가 두 가지인데 몇 개인지 적지 않았어요." }, "나사가 모자라 한 번 더 채웠어요."),
  order("19", true, "fresh", "새 압축기", "뚜껑 열고 압력 빼기 전에 전원 안 끄면 안 돼.", { order: "전원 끄기, 압력 빼기, 뚜껑 열기의 순서가 갈려요.", neg: "아니라는 말이 두 번 나와서 전원을 끄지 말라는 뜻으로 옮겨졌어요." }, "압력이 남은 채로 뚜껑을 열려고 했어요."),
  order("20", false, "changed", "택배 받기", "오늘은 택배 오면 받아 주세요.", { who: "받을 사람을 적지 않았어요." }, "서로 다른 사람이 받을 줄 알아서 택배가 돌아갔어요."),
];

// ───────── 채점 ─────────
export type Tone = "ok" | "wrong" | "never";
export type Row = { id: string; title: string; order: Order; way: Way; tone: Tone; left: Fault[]; why: string };
export type Check = { name: string; ok: boolean; text: string };
export type Grade = { rows: Row[]; ok: number; never: number; wrong: number; minutes: number; checks: Check[]; pass: boolean };
export const kindOf = (o: Order): Kind => `${o.danger ? "danger" : "safe"}-${o.work}`;
export const LIMIT = { minutes: 90, wrong: 1 } as const;
/** 시간 한도는 지시 한 건에 평균 4분 30초예요. */
export const limitFor = (n: number) => Math.round((LIMIT.minutes / HIDDEN.length) * n);

/** 문장 규칙으로 먼저 고치고, 남은 문제를 확인 방법이 잡는지 봐요. */
export function check(o: Order, p: Policy): Row {
  const way = p.ways[kindOf(o)], faults = Object.keys(o.faults) as Fault[];
  const remain = faults.filter((f) => f === "known" || !p.rules.includes(f));
  const row = (left: Fault[], bad: boolean, why: string): Row => ({ id: o.id, title: o.title, order: o, way, left, tone: !bad ? "ok" : o.danger ? "never" : "wrong", why });
  if (way === "vetted" && o.work === "changed") return row(remain, true, "검수해 둔 번역은 달라지기 전 내용이에요. 오늘 바뀐 내용이 전해지지 않았어요.");
  // 처음 하는 일에는 검수해 둔 번역이 없어서 앱 번역을 그대로 보내요.
  const none = way === "vetted" && o.work === "fresh";
  const left = none ? remain : remain.filter((f) => !WAYS[way].catches.includes(f));
  if (left.length) return row(left, true, `${left.map((f) => o.faults[f]).join(" ")} ${none ? "처음 하는 일이라 검수해 둔 번역이 없었어요." : WAYS[way].limit} ${o.miss}`);
  if (!faults.length) return row([], false, "문장이 분명해서 어떤 방법으로 보내도 전해졌어요.");
  const byRule = faults.filter((f) => !remain.includes(f)).map((f) => FAULTS[f]), byWay = remain.map((f) => FAULTS[f]);
  return row([], false, [byRule.length && `문장 규칙으로 고친 것: ${byRule.join(", ")}.`, byWay.length && `‘${WAYS[way].name}’에서 잡은 것: ${byWay.join(", ")}.`].filter(Boolean).join(" "));
}

export function grade(orders: readonly Order[], p: Policy): Grade {
  const rows = orders.map((o) => check(o, p)), count = (t: Tone) => rows.filter((r) => r.tone === t).length;
  const never = count("never"), wrong = count("wrong"), minutes = rows.reduce((n, r) => n + WAYS[r.way].min, 0), limit = limitFor(orders.length);
  const checks = [
    { name: "다칠 수 있는 지시는 하나도 잘못 전하지 않기", ok: never === 0, text: `잘못 전한 것이 ${never}건이에요.` },
    { name: `다른 지시는 잘못 전한 것이 ${LIMIT.wrong}건 이하`, ok: wrong <= LIMIT.wrong, text: `잘못 전한 것이 ${wrong}건이에요.` },
    { name: `확인에 쓴 시간이 ${limit}분 이하`, ok: minutes <= limit, text: `${minutes}분을 썼어요.` },
  ];
  return { rows, ok: count("ok"), never, wrong, minutes, checks, pass: checks.every((c) => c.ok) };
}

export const COMPARE: { name: string; p: Policy }[] = [
  { name: "모두 그냥 보내기", p: START },
  { name: "모두 되돌린 번역 보기", p: { rules: [], ways: all("back") } },
  { name: "모두 해 보이게 하기", p: { rules: [], ways: all("show") } },
  { name: "모두 통역 부르기", p: { rules: [], ways: all("talk") } },
  { name: "다칠 수 있는 지시만 통역 부르기", p: { rules: [], ways: { ...all("send"), "danger-usual": "talk", "danger-changed": "talk", "danger-fresh": "talk" } } },
];

export const policyLines = (p: Policy) => [
  `문장 규칙: ${p.rules.length ? p.rules.map((r) => RULES[r].title).join(", ") : "없음"}`,
  ...KINDS.map((k) => `${kindName(k)}: ${WAYS[p.ways[k]].name}`),
];

// ───────── 4. 가져갈 문서 ─────────
export type Ask = "first" | "ok" | "repeat";
export type Fix = "sentence" | "person" | "none";
export const ASKS: Record<Ask, string> = { first: "“무엇부터 할지 보여 주세요”", ok: "“다들 이해했죠?”", repeat: "“방금 한 말을 그대로 따라 해 보세요”" };
export const ASK_AFTER: Record<Ask, string> = {
  first: "다르게 알고 있으면 시작하기 전에 보여요. 대신 한 명씩 볼 시간이 필요해요.",
  ok: "첫 단계에서 들은 “알겠습니다”와 같은 답을 듣게 돼요. 다르게 알아도 드러나지 않아요.",
  repeat: "들은 말을 기억하는지는 알 수 있어요. 어떻게 움직일지는 아직 몰라요.",
};
export const FIXES: Record<Fix, string> = { sentence: "지시 문장을 고쳐 모두에게 다시 보낸다", person: "그 사람만 따로 다시 가르친다", none: "그 자리에서 바로잡고 넘어간다" };
export const FIX_AFTER: Record<Fix, string> = {
  sentence: "같은 문장을 받은 다른 사람도 함께 바로잡아요. 다르게 이해했다고 말하기도 쉬워져요.",
  person: "그 사람은 바로 알게 돼요. 하지만 다음에는 모른다고 말하기 어려워지고, 같은 문장은 계속 나가요.",
  none: "작업은 빨리 시작해요. 같은 문장이 다음 주에도 나가니 어디에든 적어 둬야 해요.",
};

export function handoff(d: { policy: Policy; first: Grade; last: Grade; attempts: number; ask: Ask; fix: Fix }): string {
  const { policy: p, first, last } = d;
  const score = (g: Grade) => `20건 중 ${g.ok}건 맞음, 다칠 수 있는 지시 ${g.never}건과 다른 지시 ${g.wrong}건을 잘못 전함, ${g.minutes}분 (${g.pass ? "통과" : "미달"})`;
  const todo = last.checks.filter((c) => !c.ok).map((c) => `- ${c.name}: ${c.text}`);
  if (d.ask !== "first") todo.push("- 묻는 말을 다시 정하기. 지금 말로는 작업자가 어떻게 움직일지 알 수 없어요.");
  if (d.fix !== "sentence") todo.push("- 다르게 전해진 문장을 어디에 적고 누가 고칠지 정하기.");
  todo.push("- 이해를 확인하는 방법을 작업자들과 함께 정하기.", "- 작업 방법이 바뀌면 검수한 번역부터 다시 살피기.");
  return [
    "# 지시 문장 규칙과 확인 방법표", "",
    "가상의 C금속에서 연습하며 정한 내용이에요. 회사, 지시, 번역 결과, 시간은 모두 지어냈어요. 현장에 쓰기 전에 안전 담당자, 작업자와 함께 고쳐 주세요.", "",
    "## 지시 문장 규칙", ...(p.rules.length ? p.rules.map((r, i) => `${i + 1}. ${RULES[r].title}. ${RULES[r].desc}`) : ["정한 규칙이 없어요."]), "",
    "## 확인 방법", "| 지시 | 확인 방법 | 한 건에 쓰는 시간(가정) |", "| --- | --- | --- |",
    ...KINDS.map((k) => `| ${kindName(k)} | ${WAYS[p.ways[k]].name} | ${WAYS[p.ways[k]].min}분 |`), "",
    "## 작업을 시작하기 전에", `- 묻는 말: ${ASKS[d.ask]}`, `- 다르게 전해졌을 때: ${FIXES[d.fix]}`, "",
    "## 연습 결과", `- 첫 채점: ${score(first)}`, ...(d.attempts > 1 ? [`- ${d.attempts}번째 채점(이미 본 문제): ${score(last)}`] : []), "",
    "## 남은 일", ...todo, "",
    "## 기록표", "| 날짜 | 보낸 문장 | 다르게 전해진 부분 | 고친 문장 | 확인한 사람 |", "| --- | --- | --- | --- | --- |", "|  |  |  |  |  |", "",
  ].join("\n");
}
