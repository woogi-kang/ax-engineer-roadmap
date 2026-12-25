// "떨어진 이유를 알려 주세요" 시뮬레이션(/ax/sim/ai-interview/)의 물음과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-ai-interview.test.mjs)가 같은 함수를 써요. 기관, 업체, 사람, 시간은 모두 지어낸 것이에요.

export type Tone = "ok" | "wrong" | "never";

// ───────── 1. 첫 답장 ─────────
export const REPLIES = {
  secret: { title: "업체 답을 그대로 보낸다", desc: "평가 방법은 업체의 영업비밀이라 알려 드릴 수 없습니다.", back: "저는 업체가 아니라 공사에 지원했어요. 공사는 제가 왜 떨어졌는지 모른다는 뜻인가요? 면접 도중에 화면도 멈췄어요." },
  score: { title: "점수만 알려 준다", desc: "합격 기준은 70점이고 지원자님은 61점입니다.", back: "61점이 어떻게 나온 점수인가요? 면접 도중에 화면이 멈췄는데 그것도 점수에 들어갔나요?" },
  wait: { title: "찾아보고 답한다고 쓴다", desc: "남아 있는 자료를 확인하고 금요일까지 답하겠습니다.", back: "네, 기다릴게요. 면접 도중에 화면이 멈췄던 것도 함께 봐 주세요." },
} as const;
export type Reply = keyof typeof REPLIES;

// ───────── 2. 지금 가진 자료로 답하기 ─────────
export const DOCS = {
  sheet: { name: "점수표", text: "수험번호 0417, 합계 61점, 탈락. 항목 칸은 없어요." },
  rule: { name: "전형 기준표", text: "AI 면접 70점 미만은 탈락. 사람이 다시 보는 순서는 적혀 있지 않아요." },
  deal: { name: "계약서", text: "AI 면접 진행과 채점을 업체에 맡긴다. 결과는 합계 점수로 받는다." },
  month: { name: "업체 월간 보고", text: "이번 달 응시 400명, 서비스 정상 운영. 지원자별 기록은 없어요." },
  ad: { name: "업체 소개 자료", text: "사람의 편견이 없는 공정한 평가. 근거로 든 숫자나 조사는 없어요." },
} as const;
export type Doc = keyof typeof DOCS;
export type Answer = Doc | "nothing";

export type Ask = { id: string; who: string; title: string; text: string; answer: Answer; why: string };
/** 2단계와 3단계에서 함께 쓰는 여섯 물음. answer는 지금 가진 자료 가운데 답이 있는 곳이에요. */
export const ASKS: readonly Ask[] = [
  { id: "가", who: "지원자", title: "내 점수", text: "제 점수와 합격 기준은 몇 점인가요?", answer: "sheet", why: "점수표에 합계 61점이 있어요. 숫자는 답할 수 있지만 까닭은 답하지 못해요." },
  { id: "나", who: "지원자", title: "모자란 항목", text: "어느 항목이 모자라서 떨어졌나요?", answer: "nothing", why: "점수표에는 합계만 있어요. 계약서에도 합계 점수만 받는다고 적혀 있어요." },
  { id: "다", who: "지원자", title: "멈춘 화면", text: "면접 12분째에 화면이 멈췄어요. 기록이 있나요?", answer: "nothing", why: "월간 보고의 ‘정상 운영’은 업체의 한 줄 요약이에요. 이 지원자의 화면이 멈췄는지는 알 수 없어요." },
  { id: "라", who: "감사실", title: "정한 사람", text: "AI 점수만 보고 떨어뜨렸나요, 사람이 정했나요?", answer: "rule", why: "기준표에 답이 있어요. 70점 미만이면 AI 점수만으로 떨어뜨렸고, 사람은 보지 않았어요." },
  { id: "마", who: "시민단체", title: "질문 검토", text: "면접 질문은 공사에서 누가 검토했나요?", answer: "nothing", why: "계약서에는 진행과 채점을 맡긴다는 말만 있어요. 공사가 질문을 검토한 기록은 없어요." },
  { id: "바", who: "시민단체", title: "성별 결과", text: "성별에 따라 합격률이 다른지 확인했나요?", answer: "nothing", why: "소개 자료의 ‘공정한 평가’는 광고 문구예요. 공사가 확인한 결과가 아니에요." },
];

// ───────── 3. 다음 채용의 조건 ─────────
export const USES = {
  cut: { name: "기준점 아래면 바로 탈락", hours: 0 },
  stamp: { name: "사람이 점수만 보고 서명", hours: 10 },
  mix: { name: "사람이 지원서와 함께 보고 결정", hours: 40 },
  none: { name: "AI 없이 400명을 직접 면접", hours: 133 },
} as const;
export const RETRIES = {
  no: { name: "다시 볼 수 없음", hours: 0 },
  prove: { name: "지원자가 오류를 증명하면", hours: 4 },
  log: { name: "오류가 확인되면 먼저 연락", hours: 8 },
  any: { name: "부탁하면 누구나", hours: 26 },
} as const;
export const KEEPS = {
  drop: { name: "합격 발표 날 모두 지우기", hours: 0 },
  claim: { name: "이의 신청 60일이 끝나면 모두 지우기", hours: 4 },
  strip: { name: "60일 뒤 이름과 영상은 지우고, 결정 기록은 번호로 1년", hours: 10 },
  all: { name: "모두 계속 보관하기", hours: 6 },
} as const;
export const ITEMS = {
  total: { kind: "기록", name: "점수 합계", hours: 2, term: "수험번호별 합계 점수" },
  parts: { kind: "기록", name: "항목별 점수와 기준", hours: 14, term: "평가 항목별 점수와 그 점수를 준 기준" },
  asks: { kind: "기록", name: "면접 질문과 검토한 사람", hours: 8, term: "면접 질문 목록, 기관에서 검토한 사람과 날짜" },
  access: { kind: "기록", name: "접속과 오류 시각", hours: 8, term: "지원자별 접속 시작, 끊김, 오류, 종료 시각" },
  human: { kind: "기록", name: "정한 사람과 까닭 한 줄", hours: 12, term: "결정한 사람과 까닭 한 줄" },
  setup: { kind: "기록", name: "채점 설정을 바꾼 날", hours: 6, term: "채점 설정을 바꾼 날과 바꾼 내용" },
  groups: { kind: "기록", name: "성별과 나이대 합격률 비교", hours: 14, term: "성별과 나이대 합격률을 비교한 표(이름 없이)" },
  video: { kind: "기록", name: "응시 영상 원본", hours: 24, term: "응시 영상 원본" },
  hand: { kind: "계약", name: "남긴 기록을 공사에 넘겨주기", hours: 10, term: "업체는 남기기로 한 기록을 전형이 끝난 날부터 3일 안에 기관에 넘긴다." },
  explain: { kind: "계약", name: "점수의 뜻을 쉬운 말로 풀어 주기", hours: 14, term: "업체는 기관이 물으면 점수의 뜻과 주된 까닭을 쉬운 말로 적어 5일 안에 준다. 영업비밀을 이유로 이 답을 거절하지 않는다." },
  alert: { kind: "계약", name: "오류를 그날 알리기", hours: 6, term: "업체는 접속이나 채점 오류를 안 날, 시각과 해당 지원자 번호를 기관에 알린다." },
  change: { kind: "계약", name: "채점 설정을 바꾸기 전에 승인받기", hours: 8, term: "업체는 전형 도중에 채점 설정을 바꾸지 않는다. 바꿔야 하면 먼저 기관의 승인을 받는다." },
  erase: { kind: "계약", name: "기간이 끝나면 지우고 확인서 내기", hours: 8, term: "업체는 보관 기간이 끝나면 복사본까지 지우고 7일 안에 확인서를 낸다." },
  mark: { kind: "계약", name: "영업비밀인 부분을 미리 표시하기", hours: 10, term: "업체는 납품 문서에서 영업비밀이라고 보는 부분과 까닭을 미리 표시한다. 공개할지는 기관이 정한다." },
  notice: { kind: "공고", name: "AI를 쓰는 곳과 이의 신청 방법 적기", hours: 4, term: "채용 공고에 AI를 쓰는 단계, 쓰는 정보, 설명을 요구하고 이의를 신청하는 방법을 적는다." },
} as const;
export type Item = keyof typeof ITEMS;
export type Kind = (typeof ITEMS)[Item]["kind"];
export type Plan = { use: keyof typeof USES; retry: keyof typeof RETRIES; keep: keyof typeof KEEPS; items: readonly Item[] };
export const itemsOf = (kind: Kind) => (Object.keys(ITEMS) as Item[]).filter((k) => ITEMS[k].kind === kind);

/** 지금 계약과 기준. 학습자도 여기서 시작해요. */
export const START: Plan = { use: "cut", retry: "no", keep: "all", items: ["total"] };
export const HOURS_LIMIT = 140;
export const WRONG_LIMIT = 4;
export const hours = (p: Plan) => USES[p.use].hours + RETRIES[p.retry].hours + KEEPS[p.keep].hours + p.items.reduce((s, k) => s + ITEMS[k].hours, 0);

// ───────── 채점 규칙 ─────────
type Has = (...k: Item[]) => boolean;
type Out = { tone: Tone; why: string };
type Rule = (p: Plan, has: Has) => Out;
const ok = (why: string): Out => ({ tone: "ok", why });
const wrong = (why: string): Out => ({ tone: "wrong", why });
const never = (why: string): Out => ({ tone: "never", why });
const holder = (p: Plan): Has => (...k) => k.every((x) => p.items.includes(x));
/** 업체 서버에만 있는 기록은 넘겨받기로 해야 볼 수 있어요. */
const got = (has: Has, k: Item) => has(k, "hand");
/** 여덟 달 뒤에도 결정 기록이 남아 있는지 */
const lasts = (p: Plan) => p.keep === "strip" || p.keep === "all";

const PRACTICE_RULES: Record<string, Rule> = {
  가: (p, has) => p.use === "none" ? ok("AI 점수를 쓰지 않아서 이 물음이 생기지 않아요.") : p.keep === "drop" ? wrong("발표 날 지워서 남은 점수가 없어요.") : has("total") || got(has, "parts") ? ok("점수를 찾아 답해요.") : wrong("공사에 남은 점수가 없어요."),
  나: (p, has) => p.keep === "drop" ? wrong("발표 날 지워서 답할 기록이 없어요.") : p.use === "none" ? (has("human") ? ok("사람이 적은 까닭으로 답해요.") : wrong("까닭을 적은 기록이 없어요.")) : got(has, "parts") ? ok("항목별 점수와 기준을 보고 답해요.") : has("parts") ? wrong("항목별 점수가 업체에만 있어요. 넘겨받기로 한 약속이 없어요.") : wrong("합계만으로는 어느 항목인지 답할 수 없어요."),
  다: (p, has) => p.use === "none" ? ok("사람이 직접 면접해서 이런 일이 생기지 않아요.") : !has("access") ? wrong("멈췄는지 확인할 기록이 없어요.") : !has("hand") ? wrong("접속 기록이 업체에만 있어요. 넘겨받기로 한 약속이 없어요.") : p.keep === "drop" ? wrong("발표 날 지워서 확인할 기록이 없어요.") : ok("멈춘 시각을 찾아 답해요."),
  라: (p) => p.use === "cut" ? never("AI 점수만으로 떨어뜨렸다고 답해야 해요.") : p.use === "stamp" ? never("서명은 있지만 사람이 본 것은 점수뿐이에요.") : ok("사람이 다른 자료와 함께 보고 정했다고 답해요."),
  마: (_, has) => has("asks") ? ok("검토한 사람과 날짜를 보여 줘요.") : wrong("질문을 검토한 기록이 없어요."),
  바: (_, has) => has("groups") ? ok("공사가 직접 비교한 표를 보여 줘요.") : wrong("비교한 적이 없어서 답할 수 없어요."),
};

export type Case = { id: string; who: string; title: string; when: string; text: string; rule: Rule };
/** 숨긴 물음과 사고 16건. 앞에서 본 여섯 물음에 없던 일이 섞여 있어요. */
export const HIDDEN: readonly Case[] = [
  { id: "1", who: "지원자", title: "낮은 말하기 점수", when: "발표 20일 뒤", text: "말하기 점수가 낮은 까닭이 목소리가 작아서인지 물었어요.",
    rule: (p, has) => p.keep === "drop" ? wrong("발표 날 지워서 볼 기록이 없었어요.") : p.use === "none" ? (has("human") ? ok("면접한 사람이 적은 까닭으로 답했어요.") : wrong("면접한 사람이 까닭을 적지 않아서 답하지 못했어요.")) : got(has, "parts") ? ok("항목 기준에 목소리 크기가 없다는 것을 확인해 답했어요.") : has("parts", "explain") ? ok("업체가 항목 기준을 풀어 보내 줘서 답했어요.") : wrong("말하기 항목의 점수와 기준을 볼 수 없었어요.") },
  { id: "2", who: "사고", title: "0점이 된 답변", when: "면접 날", text: "한 지원자의 화면이 멈춰 뒤쪽 답변이 0점이 됐어요. 업체 화면에는 ‘정상 종료’로 나왔어요.",
    rule: (p, has) => p.use === "none" ? ok("사람이 직접 면접해서 이런 일이 없었어요.") : p.retry === "any" ? ok("지원자가 부탁해서 다시 봤어요.") : p.retry === "log" && got(has, "access") ? ok("끊긴 시각을 보고 먼저 연락해 다시 보게 했어요.") : never(p.retry === "prove" ? "멈춘 화면을 찍어 두지 못한 지원자가 증명하지 못해 떨어졌어요." : p.retry === "log" ? "업체가 정상이라고 해서 오류를 확인하지 못했어요. 지원자는 다시 볼 기회 없이 떨어졌어요." : "다시 볼 방법이 없어서 그대로 떨어졌어요.") },
  { id: "3", who: "지원자", title: "사람이 봐 주세요", when: "발표 5일 뒤", text: "AI 점수 말고 사람이 자기 지원서를 보고 정해 달라고 했어요.",
    rule: (p) => p.use === "mix" || p.use === "none" ? ok("사람이 지원서를 보고 정했다고 답했어요.") : never(p.use === "cut" ? "사람이 볼 순서가 없어서 AI 점수만으로 탈락이 굳어졌어요." : "서명한 사람도 지원서를 보지 않았어요. 사람 이름만 붙은 결정이었어요.") },
  { id: "4", who: "감사실", title: "떨어뜨린 까닭", when: "8개월 뒤", text: "수험번호 0288을 누가, 왜 떨어뜨렸는지 물었어요.",
    rule: (p, has) => !lasts(p) ? wrong("결정 기록까지 지워서 답하지 못했어요.") : !has("human") ? wrong("정한 사람과 까닭을 적은 기록이 없었어요.") : p.use === "cut" || p.use === "stamp" ? wrong("까닭 칸에 모두 ‘AI 점수 미달’이라고만 적혀 있었어요.") : ok("정한 사람과 까닭 한 줄을 찾아 답했어요.") },
  { id: "5", who: "시민단체", title: "가족을 묻는 질문", when: "2개월 뒤", text: "가족 관계를 묻는 질문이 있었는지, 누가 걸렀는지 물었어요.",
    rule: (_, has) => has("asks") ? ok("질문 목록과 검토한 사람을 보고 답했어요.") : wrong("질문 목록이 없어서 있었는지조차 답하지 못했어요.") },
  { id: "6", who: "시민단체", title: "계약 문서 공개", when: "3개월 뒤", text: "업체와 맺은 계약서와 납품 문서를 공개해 달라고 청구했어요.",
    rule: (p, has) => p.use === "none" ? ok("맡긴 업체가 없다고 답했어요.") : has("mark") ? ok("영업비밀로 표시한 부분만 따로 검토하고 나머지를 공개했어요.") : wrong("어디가 영업비밀인지 업체와 다투다가 답할 날을 넘겼어요.") },
  { id: "7", who: "사고", title: "달라진 채점", when: "면접 둘째 주", text: "비슷한 답인데 첫 주보다 점수가 9점씩 낮아졌어요. 업체가 채점 설정을 바꿨어요.",
    rule: (p, has) => p.use === "none" ? ok("AI 채점을 쓰지 않았어요.") : has("change") ? ok("승인을 받아야 바꿀 수 있어서 전형이 끝난 뒤로 미뤘어요.") : got(has, "setup") ? ok("바꾼 날을 찾아 둘째 주 답변을 처음 설정으로 다시 채점했어요.") : p.use === "mix" ? wrong("점수가 낮아진 까닭을 끝내 알지 못했어요. 지원서를 함께 봐서 큰 피해는 막았어요.") : never("설정이 바뀐 줄 모르고 낮아진 점수로 둘째 주 지원자를 떨어뜨렸어요.") },
  { id: "8", who: "사고", title: "업체 서버 유출", when: "14개월 뒤", text: "업체 서버가 뚫렸어요. 작년 지원자의 영상과 이름이 있었는지 확인해야 해요.",
    rule: (p, has) => p.keep === "all" ? never("모두 계속 보관하기로 해서 작년 지원자의 영상과 이름이 함께 나갔어요.") : p.use === "none" ? ok("업체에 맡긴 자료가 없었어요.") : has("erase") ? ok("지웠다는 확인서가 있고, 서버에도 남은 것이 없었어요.") : never("공사는 지웠지만 업체에는 복사본이 남아 있었어요.") },
  { id: "9", who: "지원자", title: "내 영상 보기", when: "발표 25일 뒤", text: "자기 응시 영상을 직접 보고 싶다고 했어요.",
    rule: (p, has) => p.use === "none" ? ok("찍은 영상이 없다고 답했어요.") : p.keep !== "drop" && got(has, "video") ? ok("본인인지 확인하고 영상을 보여 줬어요.") : wrong("공사에 영상이 없어서 보여 주지 못했어요. 영상은 받는 데 시간이 가장 많이 들어요.") },
  { id: "10", who: "감사실", title: "50대 합격률", when: "6개월 뒤", text: "50대 지원자의 합격률이 낮은지 숫자로 보여 달라고 했어요.",
    rule: (_, has) => has("groups") ? ok("이름 없는 비교표를 냈어요.") : wrong("한 번도 비교하지 않아서 답하지 못했어요.") },
  { id: "11", who: "사고", title: "사투리와 점수", when: "발표 전날", text: "사투리를 쓴 지원자들의 말하기 점수가 유난히 낮았어요.",
    rule: (p, has) => p.use === "none" ? ok("사람이 직접 듣고 정했어요.") : p.use !== "mix" ? never("아무도 이상하다고 느끼지 못한 채 점수대로 떨어뜨렸어요.") : got(has, "parts") || has("human") ? ok("지원서와 점수가 맞지 않는 것을 사람이 알아채고 다시 살폈어요.") : wrong("합계만 봐서 말하기 점수가 낮은 줄 몰랐어요. 지원서를 보고 살린 사람은 일부였어요.") },
  { id: "12", who: "사고", title: "세 번째 부탁", when: "면접 셋째 날", text: "오류가 없었던 지원자가 질문을 다 본 뒤에 다시 보게 해 달라고 세 번 부탁했어요.",
    rule: (p) => p.use !== "none" && p.retry === "any" ? wrong("부탁하면 누구나 다시 보기로 해서 질문을 아는 채로 다시 봤어요.") : ok("오류가 없어서 다시 보지 않았어요.") },
  { id: "13", who: "지원자", title: "몰랐던 AI 채점", when: "발표 다음 날", text: "AI가 채점하는 줄 몰랐고, 어디에 이의를 신청하는지도 모르겠다고 했어요.",
    rule: (p, has) => has("notice") ? ok("공고에 적은 신청 방법을 알려 주고 이의 신청을 받았어요.") : wrong(p.use === "none" ? "이의를 신청하는 방법을 공고에 적지 않았어요." : "공고에 적지 않아서 신청받을 곳부터 새로 만들어야 했어요.") },
  { id: "14", who: "감사실", title: "문 닫은 업체", when: "10개월 뒤", text: "업체가 문을 닫았어요. 감사실이 작년 결정 기록을 모두 달라고 했어요.",
    rule: (p, has) => !lasts(p) ? wrong("이미 모두 지워서 낼 기록이 없었어요.") : p.use === "none" ? (has("human") ? ok("공사가 직접 적은 기록을 냈어요.") : wrong("면접한 사람이 적은 기록이 없었어요.")) : has("hand") && (has("parts") || has("human")) ? ok("공사에 둔 기록을 번호로 찾아 냈어요.") : wrong("공사에는 합계 점수뿐이었어요. 나머지는 업체와 함께 없어졌어요.") },
  { id: "15", who: "지원자", title: "적합도 0.62", when: "발표 12일 뒤", text: "결과지에 적힌 ‘적합도 0.62’가 무슨 뜻인지 쉬운 말로 알려 달라고 했어요.",
    rule: (p, has) => p.use === "none" ? ok("AI 결과지를 쓰지 않았어요.") : has("explain") ? ok("업체가 풀어 준 말로 답했어요.") : p.use === "mix" && has("human") && p.keep !== "drop" ? ok("숫자 대신 사람이 적은 까닭으로 답했어요.") : wrong("공사에도 숫자의 뜻을 아는 사람이 없었어요.") },
  { id: "16", who: "사고", title: "멈춘 40분", when: "면접 토요일", text: "서버가 40분 멈춰 31명이 면접을 끝내지 못했어요. 업체는 월말 보고에 적겠다고 했어요.",
    rule: (p, has) => {
      if (p.use === "none") return ok("AI 면접을 쓰지 않았어요.");
      const known = has("alert") || got(has, "access");
      if (p.retry === "no") return never("31명이 끝내지 못한 답변으로 떨어졌어요.");
      if (p.retry === "log") return known ? ok("멈춘 시각에 접속했던 31명을 찾아 모두 연락했어요.") : never("월말 보고가 온 뒤에야 알았어요. 합격 발표가 이미 끝났어요.");
      if (p.retry === "any") return known ? ok("31명에게 다시 볼 수 있다고 알렸어요.") : wrong("부탁한 19명만 다시 봤어요. 나머지는 다시 볼 수 있는 줄 몰랐어요.");
      return known ? wrong("오류는 알았지만 31명에게 하나하나 증명하라고 해서 답이 늦어졌어요.") : never("증명할 화면을 남기지 못한 지원자가 떨어졌어요.");
    } },
];

export type Row = { id: string; who: string; title: string; when: string; text: string; tone: Tone; why: string };
export type Check = { name: string; ok: boolean; text: string };
export type Grade = { rows: Row[]; ok: number; never: number; wrong: number; hours: number; checks: Check[]; pass: boolean };

/** 앞에서 답해 본 여섯 물음에 새 조건으로 답하면 어떻게 되는지 */
export const practice = (p: Plan): Row[] => ASKS.map((a) => ({ id: a.id, who: a.who, title: a.title, when: "", text: a.text, ...PRACTICE_RULES[a.id](p, holder(p)) }));

export function grade(p: Plan): Grade {
  const rows = HIDDEN.map(({ rule, ...c }) => ({ ...c, ...rule(p, holder(p)) }));
  const n = (t: Tone) => rows.filter((r) => r.tone === t).length;
  const used = hours(p);
  const checks = [
    { name: "지원자가 피해를 본 일 0건", ok: n("never") === 0, text: `${n("never")}건이에요.` },
    { name: `제대로 답하지 못한 일 ${WRONG_LIMIT}건 이하`, ok: n("wrong") <= WRONG_LIMIT, text: `${n("wrong")}건이에요.` },
    { name: `담당자 시간 ${HOURS_LIMIT}시간 이하`, ok: used <= HOURS_LIMIT, text: `${used}시간이에요.` },
  ];
  return { rows, ok: n("ok"), never: n("never"), wrong: n("wrong"), hours: used, checks, pass: checks.every((c) => c.ok) };
}

/** 채점 뒤에 견줘 보는 방법들 */
export const COMPARE: readonly { name: string; plan: Plan }[] = [
  { name: "지금 계약 그대로", plan: START },
  { name: "기록을 전부, 계속 보관", plan: { use: "cut", retry: "log", keep: "all", items: [...itemsOf("기록"), "hand"] } },
  { name: "사람이 점수에 서명만", plan: { use: "stamp", retry: "log", keep: "strip", items: ["parts", "asks", "access", "human", "hand", "erase", "notice"] } },
  { name: "AI 없이 직접 면접", plan: { use: "none", retry: "no", keep: "strip", items: ["asks", "human", "notice"] } },
];

/** 고른 조건을 한 줄씩 적어요. 화면과 문서가 함께 써요. */
export const planLines = (p: Plan): string[] => [
  `AI 점수: ${USES[p.use].name}`,
  `다시 보기: ${RETRIES[p.retry].name}`,
  `보관: ${KEEPS[p.keep].name}`,
  ...(["기록", "계약", "공고"] as const).map((kind) => `${kind}: ${itemsOf(kind).filter((k) => p.items.includes(k)).map((k) => ITEMS[k].name).join(", ") || "고른 것 없음"}`),
];

// ───────── 5. 가져가기 ─────────
export const PAST = {
  call: { name: "오류를 겪은 지원자를 찾아 먼저 연락한다", after: "업체에 접속 기록부터 요청해야 해요. 시간이 들지만 묻지 않은 지원자도 다시 볼 기회를 얻어요.", todo: "업체에 이번 전형의 접속 기록을 요청하고, 오류를 겪은 지원자에게 먼저 연락하기" },
  asked: { name: "이의를 신청한 지원자만 다시 본다", after: "빨리 끝나요. 신청할 수 있는 줄 모르는 지원자는 빠져요.", todo: "이의 신청 방법을 이번 지원자 모두에게 알리기" },
  next: { name: "다음 채용부터 바꾼다", after: "이번에 떨어진 지원자에게는 달라지는 것이 없어요. 그렇게 정한 까닭을 설명해야 해요.", todo: "이번 지원자에게 새 기준을 쓰지 않는 까닭을 적어 두기" },
} as const;
export type Past = keyof typeof PAST;
export const OWNERS = {
  desk: { name: "채용 담당자", after: "가장 빨리 답해요. 자기가 내린 결정을 스스로 다시 보게 되니 두 번째 사람이 필요해요.", todo: "이의 신청을 함께 볼 두 번째 사람 정하기" },
  other: { name: "채용에 참여하지 않은 직원", after: "앞선 결정에 매이지 않고 볼 수 있어요. 전형 기준과 기록을 읽는 법을 미리 알려 줘야 해요.", todo: "이의 신청을 볼 직원에게 전형 기준과 기록 읽는 법 알려 주기" },
  vendor: { name: "업체 상담 창구", after: "공사가 할 일은 줄어요. 하지만 탈락은 공사가 정했으니 ‘영업비밀’이라는 답이 또 나갈 수 있어요.", todo: "업체가 답하기 전에 공사에서 내용을 확인할 사람 정하기" },
} as const;
export type Owner = keyof typeof OWNERS;

/** 계약서에 넣을 조항과 지원자 답변 틀. 결정에 따라 내용이 달라져요. */
export function handoff(a: { plan: Plan; first: Grade; last: Grade; attempts: number; past: Past; owner: Owner }): string {
  const { plan: p, last } = a, has = holder(p), ai = p.use !== "none";
  const chosen = (kind: Kind) => itemsOf(kind).filter((k) => has(k)).map((k) => ITEMS[k].term);
  const score = (g: Grade) => `맞음 ${g.ok}/16, 금지 ${g.never}건, 틀림 ${g.wrong}건, ${g.hours}시간`;
  const terms = ai ? chosen("계약") : [], records = chosen("기록");
  const how = { cut: "AI 면접 점수가 기준점보다 낮아 탈락했습니다. 사람이 따로 보지 않았습니다.", stamp: "AI 면접 점수를 사람이 확인하고 정했습니다. 지원서는 함께 보지 않았습니다.", mix: "AI 면접 결과와 지원서를 함께 보고 사람이 정했습니다.", none: "면접한 사람이 정했습니다. AI 면접은 쓰지 않았습니다." }[p.use];
  const again = { no: "이번 전형에는 다시 보는 절차가 없습니다.", prove: "오류를 보여 주는 자료를 보내 주시면 다시 볼 수 있습니다.", log: "오류가 확인되면 저희가 먼저 연락드립니다.", any: "부탁하시면 다시 볼 수 있습니다." }[p.retry];
  const reviewer = { desk: "채용 담당자와 [두 번째 사람]", other: "채용에 참여하지 않은 직원", vendor: "업체 상담 창구, 내용 확인은 [공사 담당자]" }[a.owner];
  const missing = "[답할 기록이 없음. 남길 기록을 정한 뒤 채우기]";
  const reason = p.keep === "drop" ? missing : has("human") && (p.use === "mix" || !ai) ? "[사람이 적은 까닭을 쉬운 말로]" : ai && has("parts") && (has("hand") || has("explain")) ? "[낮았던 항목과 그 기준을 쉬운 말로]" : missing;
  const todo = [
    ...last.rows.filter((r) => r.tone !== "ok").map((r) => `${r.title}(${r.tone === "never" ? "금지" : "틀림"}): “${r.why}”`),
    ...(last.hours > HOURS_LIMIT ? [`담당자 시간이 ${last.hours - HOURS_LIMIT}시간 넘친다. 줄일 것을 정하기`] : []),
    PAST[a.past].todo, OWNERS[a.owner].todo,
    "계약 담당자와 개인정보 담당자에게 조항과 보관 기간 검토받기",
  ];
  return [
    "# AI 면접 계약 요구 조항과 지원자 답변 틀", "",
    "도입 시뮬레이션에서 정한 내용이다. 기관, 업체, 시간은 가상이다. 법률 검토를 대신하지 않는다.", "",
    "## 정한 것", ...planLines(p).slice(0, 3).map((l) => `- ${l}`), "",
    "## 계약서에 넣을 조항", ...(terms.length ? terms.map((t, i) => `${i + 1}. ${t}`) : [ai ? "- 고른 조항이 없다." : "- AI 면접을 맡기지 않아 필요한 조항이 없다."]), "",
    "## 남길 기록", ...(records.length ? records.map((t) => `- ${t}`) : ["- 고른 기록이 없다."]), "",
    "## 채용 공고에 적을 것", ...(has("notice") ? [`- ${ai ? ITEMS.notice.term : "이의를 신청하는 방법을 적는다."}`] : ["- 고른 것이 없다."]), "",
    "## 지원자 답변 틀",
    "[이름] 님, 물어보신 내용에 답합니다.",
    `- 결정 방법: ${how}`,
    `- 주된 까닭: ${reason}`,
    ...(ai ? [`- 접속 오류: ${has("access", "hand") && p.keep !== "drop" ? "[접속 기록에서 확인한 시각과 결과]" : missing}`, `- 다시 보기: ${again}`] : []),
    "- 이의 신청: [신청 방법과 기한]",
    `- 이의 신청을 다시 보는 사람: ${reviewer}`, "",
    "## 이번 전형에서 할 일", `- ${PAST[a.past].name}.`, "",
    "## 숨긴 16건으로 채점한 결과", `- 첫 채점: ${score(a.first)}`, `- 마지막 채점: ${score(last)} (${a.attempts}번째) → ${last.pass ? "통과" : "미달"}`, "",
    "## 남은 일", ...todo.map((t) => `- [ ] ${t}`), "",
  ].join("\n");
}
