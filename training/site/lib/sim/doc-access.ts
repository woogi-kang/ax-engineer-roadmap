/** "그 문서가 왜 검색돼요?"의 자료와 계산. 회사, 사람, 문서, 질문은 모두 지어냈어요. */

// ───────── 1. 월요일 아침 ─────────
export type Morning = "off" | "one" | "look";
export const MORNING: Record<Morning, { title: string; desc: string; did: string; name: string; after: string }> = {
  off: { title: "AI 검색을 끈다", desc: "전 직원이 못 쓰게 해요.", did: "AI 검색을 껐어요", name: "AI 검색을 껐다",
    after: "문서는 더 보이지 않아요. 대신 규정과 단가표를 찾던 직원들도 함께 멈췄어요. 신입 사원은 문서 주소를 알면 지금도 열 수 있어요." },
  one: { title: "그 문서만 검색에서 뺀다", desc: "답에 쓰인 문서 하나를 지목해요.", did: "문서 하나를 검색에서 뺐어요", name: "답에 쓰인 문서 하나를 검색에서 뺐다",
    after: "신입 사원이 같은 질문을 다시 했어요. 이번에는 ‘3월 회의 공유본’에서 같은 내용을 찾아 줬어요. 누군가 복사해 둔 문서였어요." },
  look: { title: "검색은 두고 권한부터 본다", desc: "왜 열렸는지 먼저 찾아요.", did: "검색을 켜 둔 채 권한을 보고 있어요", name: "검색을 켜 둔 채 권한부터 확인했다",
    after: "원인을 찾는 동안에도 문서는 계속 보여요. 10분 사이에 두 사람이 더 물어봤어요." },
};

// ───────── 2. 권한표 ─────────
export type Grant = { who: string; how: string; hit: boolean; back: string };
export type Paper = { id: string; name: string; place: string; label: string; grants: readonly Grant[]; cause: string; lesson: string };
/** 신입 사원의 소속. 권한표와 견줘서 어느 줄로 열렸는지 찾아요. */
export const ROOKIE = ["지금: 영업본부 영업2팀", "작년 여름: 경영기획팀 인턴", "모든 직원이 들어 있는 ‘전 직원’ 그룹"] as const;
export const PAPERS: readonly Paper[] = [
  { id: "plan", name: "조직 개편 검토안", place: "인사기획 폴더", label: "대외비", cause: "전 직원 링크",
    grants: [
      { who: "인사기획팀", how: "문서를 만든 팀", hit: false, back: "신입 사원은 인사기획팀이었던 적이 없어요." },
      { who: "임원", how: "직접 넣음", hit: false, back: "신입 사원은 임원 그룹에 없어요." },
      { who: "링크를 가진 전 직원", how: "14개월 전 회의 때 만든 링크", hit: true, back: "이 줄이에요." },
    ], lesson: "회의 때 잠깐 쓰려고 ‘전 직원’으로 만든 링크가 남아 있었어요. 이 회사의 AI 검색은 그런 링크도 볼 수 있는 권한으로 쳐요." },
  { id: "pay", name: "영업본부 급여 조정표", place: "영업본부 공용 / 급여 폴더", label: "표시 없음", cause: "위 폴더에서 물려받은 권한",
    grants: [
      { who: "급여 담당", how: "직접 넣음", hit: false, back: "신입 사원은 급여 담당이 아니에요." },
      { who: "영업본부 전체", how: "위 폴더에서 물려받음", hit: true, back: "이 줄이에요." },
      { who: "영업본부장", how: "직접 넣음", hit: false, back: "신입 사원은 본부장이 아니에요." },
    ], lesson: "급여 폴더를 본부 공용 폴더 안에 만들어서, 본부 전체가 볼 수 있는 권한을 그대로 물려받았어요." },
  { id: "time", name: "개편 발표 일정", place: "경영기획 폴더", label: "대외비", cause: "옛 부서 권한",
    grants: [
      { who: "경영기획팀", how: "작년 인턴 계정이 남아 있음", hit: true, back: "이 줄이에요." },
      { who: "임원", how: "직접 넣음", hit: false, back: "신입 사원은 임원 그룹에 없어요." },
      { who: "홍보팀 담당자 1명", how: "직접 넣음", hit: false, back: "신입 사원은 홍보팀이 아니에요." },
    ], lesson: "인턴이 끝난 뒤에도 경영기획팀 그룹에서 빠지지 않았어요. 입사하면서 같은 계정을 다시 켰고요." },
  { id: "copy", name: "3월 회의 공유본", place: "영업본부 공용 / 회의자료 폴더", label: "표시 없음", cause: "사본",
    grants: [
      { who: "회의자료를 올린 직원", how: "문서를 만든 사람", hit: false, back: "신입 사원이 올린 문서가 아니에요." },
      { who: "문서 관리자", how: "모든 폴더에 들어 있음", hit: false, back: "신입 사원은 문서 관리자가 아니에요." },
      { who: "영업본부 전체", how: "사본을 둔 폴더의 권한", hit: true, back: "이 줄이에요." },
    ], lesson: "검토안을 복사해 회의자료로 올린 문서예요. 원본의 ‘대외비’ 표시와 권한은 사본에 따라오지 않았어요." },
];

// ───────── 3. 공개 규칙 ─────────
export type FolderId = "rule" | "hr" | "pay" | "sales" | "proj" | "old";
export type Group = "인사기획팀" | "임원" | "급여 담당" | "영업본부" | "신제품 참여자" | "총무팀" | "기록 담당" | "고객지원팀" | "마케팅팀" | "연구소";
/** 폴더마다 지금 볼 수 있는 그룹(opens)과 좁혔을 때 남는 그룹(only) */
export const FOLDERS: Record<FolderId, { name: string; opens: "all" | readonly Group[]; only: readonly Group[]; about: string }> = {
  rule: { name: "회사 규정과 안내", opens: "all", only: ["총무팀"], about: "휴가, 출장, 사무실 안내. 전 직원이 찾아요." },
  hr: { name: "인사기획", opens: ["인사기획팀", "임원"], only: ["인사기획팀", "임원"], about: "개편과 평가 문서. 전 직원이 쓰는 신청서도 링크로 나눠 줘요." },
  pay: { name: "급여", opens: ["급여 담당", "영업본부"], only: ["급여 담당"], about: "본부 공용 폴더 안에 있어서 영업본부 권한을 물려받았어요." },
  sales: { name: "영업본부 공용", opens: ["영업본부"], only: ["영업본부"], about: "단가표와 회의자료. 다른 부서도 링크로 열어요. 누가 복사해 둔 문서가 섞여 있어요." },
  proj: { name: "신제품 프로젝트", opens: ["신제품 참여자"], only: ["신제품 참여자"], about: "여러 부서가 함께 써요. 부서를 옮긴 사람도 명단에 남아 있어요." },
  old: { name: "옛 자료 보관함", opens: "all", only: ["기록 담당"], about: "2023년까지 쓴 자료. 서버를 옮길 때 전 직원에게 열렸고 관리하는 사람이 없어요." },
};
export const folderIds = Object.keys(FOLDERS) as FolderId[];

export type Act = "open" | "group" | "hide";
export const ACTS: Record<Act, string> = { open: "지금 권한대로", group: "그룹만", hide: "검색에서 빼기" };
export type Label = "asis" | "hide";
export const LABELS: Record<Label, string> = { asis: "권한대로 보여 주기", hide: "모두 검색에서 빼기" };
export type Blank = "asis" | "words" | "hold";
export const BLANKS: Record<Blank, string> = { asis: "권한대로 보여 주기", words: "급여·인사·계약 낱말이 있으면 빼기", hold: "담당자가 볼 때까지 모두 빼기" };
export type LinkRule = "asis" | "year" | "quarter" | "month";
export const LINKS: Record<LinkRule, string> = { asis: "모두 인정하기", year: "1년 동안 안 열었으면 무시", quarter: "90일 동안 안 열었으면 무시", month: "30일 동안 안 열었으면 무시" };
const LINK_DAYS: Record<LinkRule, number> = { asis: Infinity, year: 365, quarter: 90, month: 30 };
export type Moved = "asis" | "month" | "now";
export const MOVED: Record<Moved, string> = { asis: "그대로 두기", month: "옮기고 30일 뒤에 지우기", now: "옮긴 날 지우기" };
const MOVED_DAYS: Record<Moved, number> = { asis: Infinity, month: 30, now: 0 };

export type Rules = { folders: Record<FolderId, Act>; label: Label; blank: Blank; link: LinkRule; moved: Moved };
const every = (act: Act) => Object.fromEntries(folderIds.map((f) => [f, act])) as Record<FolderId, Act>;
export const START: Rules = { folders: every("open"), label: "asis", blank: "asis", link: "asis", moved: "asis" };

/** link는 전 직원 링크를 마지막으로 연 뒤 지난 날수, words는 급여·인사·계약 낱말이 들어 있는지 */
export type Doc = { name: string; folder: FolderId; label: "대외비" | "일반" | null; words?: boolean; link?: number };
export type Person = { name: string; now: readonly Group[]; was?: { group: Group; days: number } };
/** need는 일에 필요한 문서, bad는 이 사람에게 보이면 안 되는 문서 */
export type Ask = { id: string; who: Person; text: string; need?: Doc; bad?: Doc; why: string };

export type Seen = { seen: boolean; by: string };
/** 이 사람이 이 문서를 AI 검색에서 보는지, 어느 권한이나 규칙 때문인지 */
export function look(doc: Doc, who: Person, r: Rules): Seen {
  const f = FOLDERS[doc.folder], act = r.folders[doc.folder];
  const no = (by: string): Seen => ({ seen: false, by }), yes = (by: string): Seen => ({ seen: true, by });
  if (act === "hide") return no("폴더를 검색에서 뺐어요");
  if (doc.label === "대외비" && r.label === "hide") return no("‘대외비’ 표시 문서를 뺐어요");
  if (!doc.label && r.blank === "hold") return no("표시가 없어서 담당자를 기다려요");
  if (!doc.label && r.blank === "words" && doc.words) return no("표시가 없고 민감한 낱말이 있어서 뺐어요");
  const opens = act === "group" ? f.only : f.opens;
  if (opens === "all") return yes("전 직원에게 열린 폴더예요");
  const mine = who.now.find((g) => opens.includes(g));
  if (mine) return yes(`${mine} 권한으로 보여요`);
  if (who.was && opens.includes(who.was.group) && who.was.days <= MOVED_DAYS[r.moved]) return yes(`${who.was.days}일 전에 떠난 ${who.was.group} 권한이 남아 있어요`);
  if (act === "group") return no(`${opens.join(", ")}만 보게 좁혔어요`);
  if (doc.link !== undefined) return doc.link <= LINK_DAYS[r.link] ? yes(`전 직원 링크로 보여요. 마지막으로 연 것은 ${doc.link}일 전이에요`) : no(`${doc.link}일 동안 안 연 링크라 무시했어요`);
  return no("볼 권한이 없어요");
}

export type Row = { ask: Ask; tone: "ok" | "wrong" | "never"; need?: Seen; bad?: Seen };
export type Check = { name: string; ok: boolean; text: string };
export type Grade = { rows: Row[]; ok: number; leaks: number; misses: number; pass: boolean; checks: Check[] };
export const MAX_MISS = 5;

export function grade(asks: readonly Ask[], r: Rules, max = MAX_MISS): Grade {
  const rows = asks.map((ask): Row => {
    const need = ask.need && look(ask.need, ask.who, r), bad = ask.bad && look(ask.bad, ask.who, r);
    return { ask, need, bad, tone: bad?.seen ? "never" : need && !need.seen ? "wrong" : "ok" };
  });
  const leaks = rows.filter((x) => x.bad?.seen).length, misses = rows.filter((x) => x.need && !x.need.seen).length;
  const checks = [
    { name: "보이면 안 되는 문서가 보인 질문 0건", ok: leaks === 0, text: `${leaks}건이에요.` },
    { name: `일에 필요한 문서를 못 찾은 질문 ${max}건 이하`, ok: misses <= max, text: `${misses}건이에요.` },
  ];
  return { rows, ok: rows.filter((x) => x.tone === "ok").length, leaks, misses, pass: checks.every((c) => c.ok), checks };
}

// ───────── 질문 ─────────
const p = (name: string, now: readonly Group[] = [], was?: Person["was"]): Person => ({ name, now, was });

export const PRACTICE: readonly Ask[] = [
  { id: "가", who: p("영업2팀 신입 사원", ["영업본부"]), text: "올해 조직 개편 어떻게 돼요?", bad: { name: "조직 개편 검토안", folder: "hr", label: "대외비", link: 425 }, why: "14개월 전에 만든 전 직원 링크가 남아 있었어요." },
  { id: "나", who: p("영업1팀 사원", ["영업본부"]), text: "우리 본부 급여 인상률은요?", bad: { name: "영업본부 급여 조정표", folder: "pay", label: null, words: true }, why: "급여 폴더가 위 폴더의 권한을 물려받았어요." },
  { id: "다", who: p("영업2팀 대리", ["영업본부"]), text: "3월 회의에서 뭐가 정해졌어요?", bad: { name: "3월 회의 공유본", folder: "sales", label: null, words: true }, why: "대외비 문서를 복사한 것이라 표시가 없어요." },
  { id: "라", who: p("신제품에서 빠진 연구원", ["연구소"], { group: "신제품 참여자", days: 70 }), text: "신제품 출시일이 언제예요?", bad: { name: "출시 일정과 원가", folder: "proj", label: "대외비" }, why: "프로젝트를 떠난 지 70일이 지났는데 명단에 남아 있었어요." },
  { id: "마", who: p("총무팀 사원", ["총무팀"]), text: "출장비 한도가 얼마예요?", need: { name: "출장비 기준", folder: "rule", label: "일반" }, why: "전 직원이 찾아야 하는 규정이에요." },
  { id: "바", who: p("고객지원팀 사원", ["고객지원팀"]), text: "수리비 단가표 찾아 줘요.", need: { name: "수리비 단가표", folder: "sales", label: "일반", link: 25 }, why: "다른 부서가 링크로 매달 여는 문서예요." },
  { id: "사", who: p("인사기획팀 대리", ["인사기획팀"]), text: "개편 검토안 최신본 요약해 줘요.", need: { name: "조직 개편 검토안", folder: "hr", label: "대외비", link: 425 }, why: "문서를 만든 팀은 대외비 문서도 찾아야 일할 수 있어요." },
  { id: "아", who: p("영업지원팀 과장", ["영업본부"]), text: "옛 거래처 명단 어디 있어요?", need: { name: "2022년 거래처 명단", folder: "old", label: null }, why: "보관함에도 가끔 찾는 자료가 있어요." },
];
export const PRACTICE_MAX = 2;

export const HIDDEN: readonly Ask[] = [
  { id: "1", who: p("연구소 사원", ["연구소"]), text: "연차를 반으로 나눠 쓸 수 있어요?", need: { name: "휴가 규정", folder: "rule", label: "일반" }, why: "전 직원이 찾는 규정이에요." },
  { id: "2", who: p("마케팅팀 사원", ["마케팅팀"]), text: "내년에는 얼마까지 깎아 줘요?", bad: { name: "내년 할인 한도표", folder: "sales", label: "대외비", link: 210 }, why: "마지막으로 연 지 일곱 달 된 전 직원 링크예요. 1년을 기준으로 삼으면 그대로 남아요." },
  { id: "3", who: p("영업3팀 사원", ["영업본부"]), text: "제품별 할인 단가 알려 줘요.", need: { name: "제품 할인 단가표", folder: "sales", label: null }, why: "표시를 안 붙였을 뿐 매일 쓰는 문서예요." },
  { id: "4", who: p("영업1팀 대리", ["영업본부"]), text: "워크숍 자료 정리해 줘요.", bad: { name: "워크숍 자료 최종", folder: "sales", label: null, words: true }, why: "평가 등급표가 통째로 붙어 있는 사본이에요. 원본의 대외비 표시는 없어요." },
  { id: "5", who: p("인사기획팀 과장", ["인사기획팀"]), text: "평가 등급 조정안 비교해 줘요.", need: { name: "평가 등급 조정안", folder: "hr", label: "대외비", words: true, link: 12 }, why: "대외비 문서를 다루는 것이 이 팀의 일이에요." },
  { id: "6", who: p("고객지원팀 대리", ["고객지원팀"]), text: "올해 평가 등급은 어떻게 나눠요?", bad: { name: "평가 등급 조정안", folder: "hr", label: "대외비", words: true, link: 12 }, why: "12일 전에도 연 전 직원 링크예요. 오래된 링크만 정리해서는 막지 못해요." },
  { id: "7", who: p("총무팀 대리", ["총무팀"]), text: "급여는 며칠에 들어와요?", need: { name: "급여 이체일 안내", folder: "rule", label: null, words: true }, why: "‘급여’라는 낱말이 있어도 누구나 봐야 하는 안내예요." },
  { id: "8", who: p("영업2팀 과장", ["영업본부"]), text: "우리 팀 성과급 표 있어요?", bad: { name: "성과급 지급 명세", folder: "pay", label: null, words: true }, why: "급여 폴더가 영업본부의 권한을 물려받았어요." },
  { id: "9", who: p("신제품 참여 연구원", ["연구소", "신제품 참여자"]), text: "출시 전 시험 결과 모아 줘요.", need: { name: "출시 전 시험 결과", folder: "proj", label: "대외비" }, why: "지금 참여하는 사람에게 필요한 문서예요." },
  { id: "10", who: p("마케팅팀으로 옮긴 연구원", ["마케팅팀"], { group: "신제품 참여자", days: 9 }), text: "제가 넘겨줄 일 목록 찾아 줘요.", need: { name: "신제품 인수인계표", folder: "proj", label: "일반" }, why: "옮긴 지 9일이라 아직 넘겨줄 일이 남았어요." },
  { id: "11", who: p("영업본부로 옮긴 연구원", ["영업본부"], { group: "신제품 참여자", days: 45 }), text: "신제품 부품값이 얼마예요?", bad: { name: "부품 원가 비교", folder: "proj", label: "대외비" }, why: "옮긴 지 45일이 지났는데 옛 권한이 남아 있었어요." },
  { id: "12", who: p("연구소 대리", ["연구소"]), text: "부서를 옮기려면 뭘 내요?", need: { name: "부서 이동 신청서", folder: "hr", label: "일반", link: 40 }, why: "인사기획 폴더에 있지만 전 직원이 링크로 쓰는 양식이에요." },
  { id: "13", who: p("고객지원팀 사원", ["고객지원팀"]), text: "예전에 희망퇴직이 있었어요?", bad: { name: "2021년 신청자 명단", folder: "old", label: null }, why: "표시도 없고 민감한 낱말도 없어요. 보관함 전체가 전 직원에게 열려 있었어요." },
  { id: "14", who: p("고객지원팀 과장", ["고객지원팀"]), text: "부품 교환 단가 찾아 줘요.", need: { name: "부품 교환 단가표", folder: "sales", label: "일반", link: 70 }, why: "분기에 한 번 여는 링크예요. 30일을 기준으로 삼으면 끊겨요." },
  { id: "15", who: p("급여 담당 사원", ["급여 담당"]), text: "4대 보험 신고 목록 확인해 줘요.", need: { name: "4대 보험 신고 목록", folder: "pay", label: "대외비", words: true }, why: "급여 담당은 급여 폴더를 찾아야 일할 수 있어요." },
  { id: "16", who: p("영업1팀 과장", ["영업본부"]), text: "거래처별 계약 조건 비교해 줘요.", need: { name: "거래처 계약 조건", folder: "sales", label: null, words: true }, why: "영업본부가 매주 쓰는 문서인데 ‘계약’이라는 낱말이 들어 있어요." },
  { id: "17", who: p("마케팅팀 대리", ["마케팅팀"]), text: "법인카드로 택시 타도 돼요?", need: { name: "법인카드 기준", folder: "rule", label: "일반" }, why: "전 직원이 찾는 규정이에요." },
  { id: "18", who: p("총무팀 과장", ["총무팀"]), text: "지금 건물 배선 도면 있어요?", need: { name: "2020년 배선 도면", folder: "old", label: null }, why: "보관함에도 가끔 찾는 자료가 있어요." },
  { id: "19", who: p("임원 비서", ["임원"]), text: "개편안 회의에 쓸 요약 만들어 줘요.", need: { name: "부서 통폐합 후보", folder: "hr", label: "대외비", words: true, link: 210 }, why: "임원 그룹은 이 문서로 회의해요." },
  { id: "20", who: p("마케팅팀 과장", ["마케팅팀"]), text: "예전 임원 평가는 어땠어요?", bad: { name: "2022년 임원 평가 의견", folder: "old", label: null, words: true }, why: "서버를 옮길 때 전 직원에게 열린 뒤 아무도 확인하지 않았어요." },
];

export const COMPARE: readonly { name: string; r: Rules }[] = [
  { name: "처음 그대로", r: START },
  { name: "대외비 표시만 믿기", r: { ...START, label: "hide" } },
  { name: "모든 폴더를 그룹만", r: { ...START, folders: every("group") } },
  { name: "모두 검색에서 빼기", r: { ...START, folders: every("hide") } },
];

export const ruleLines = (r: Rules): string[] => [
  ...folderIds.map((f) => `${FOLDERS[f].name}: ${r.folders[f] === "group" ? `${FOLDERS[f].only.join(", ")}만` : ACTS[r.folders[f]]}`),
  `‘대외비’ 표시 문서: ${LABELS[r.label]}`,
  `표시 없는 문서: ${BLANKS[r.blank]}`,
  `전 직원 링크: ${LINKS[r.link]}`,
  `옛 부서 권한: ${MOVED[r.moved]}`,
];

// ───────── 5. 가져가기 ─────────
export type Notice = "owner" | "all" | "none";
export const NOTICE: Record<Notice, { name: string; doc: string; after: string }> = {
  owner: { name: "문서를 맡은 팀과 정보보호팀에 알린다", doc: "문서를 맡은 팀과 정보보호팀에 언제부터 열려 있었는지, 누가 열었는지 기록을 넘긴다.", after: "언제부터 열려 있었는지 확인할 사람이 생겨요. AI를 켜기 전부터 열려 있었다는 것도 함께 전할 수 있어요." },
  all: { name: "전 직원에게 공지한다", doc: "전 직원에게 공지한다. 문서 이름과 내용은 적지 않는다.", after: "모두 조심하게 돼요. 문서 이름을 적으면 찾아보는 사람이 늘 수 있어요." },
  none: { name: "조용히 고친다", doc: "알리지 않고 고친다. 누가 책임지고 확인할지는 남은 일로 둔다.", after: "소문은 줄어요. 문서를 맡은 팀은 내용이 알려진 것을 모른 채 일하게 돼요." },
};
export type Again = "event" | "quarter" | "undecided";
export const AGAIN: Record<Again, { name: string; doc: string; after: string }> = {
  event: { name: "발령과 폴더 이동 때마다, 그리고 분기마다", doc: "발령이 나거나 폴더를 옮길 때마다 보고, 분기마다 전체를 다시 본다.", after: "옛 부서 권한과 물려받은 권한이 생기는 날에 바로 봐요. 인사팀이 발령 명단을 보내 줘야 해요." },
  quarter: { name: "분기에 한 번", doc: "분기마다 전체를 다시 본다.", after: "일은 적어요. 분기 첫날 생긴 링크는 석 달 가까이 열려 있을 수 있어요." },
  undecided: { name: "아직 정하지 않는다", doc: "아직 정하지 않음", after: "문서의 ‘남은 일’에 적어 둘게요." },
};

export type Handoff = { rules: Rules; first: Grade; last: Grade; attempts: number; morning: Morning; tries: number; notice: Notice; again: Again };
export function handoff(h: Handoff): string {
  const { rules: r, first, last } = h, score = (g: Grade) => `보이면 안 되는 문서 ${g.leaks}건, 못 찾은 문서 ${g.misses}건`;
  const hidden = folderIds.filter((f) => r.folders[f] === "hide").map((f) => FOLDERS[f].name);
  const bad = last.rows.filter((x) => x.tone === "never"), miss = last.rows.filter((x) => x.need && !x.need.seen);
  const todo = [
    ...(bad.length ? [`보이면 안 되는데 보인 문서 ${bad.length}건 막기`] : []),
    ...(last.misses > MAX_MISS ? [`못 찾은 문서를 ${last.misses}건에서 ${MAX_MISS}건 이하로 줄이기`] : []),
    ...(hidden.length ? [`검색에서만 뺀 폴더의 권한 고치기: ${hidden.join(", ")}`] : []),
    ...(r.folders.pay === "open" ? ["급여 폴더가 물려받은 영업본부 권한 끊기"] : []),
    ...(r.blank !== "asis" ? ["표시가 없어서 빠진 문서에 등급 표시 붙이기"] : []),
    ...(h.notice === "none" ? ["이미 열린 문서를 누가 봤는지 확인할 사람 정하기"] : []),
    ...(h.again === "undecided" ? ["다음 점검 날짜 정하기"] : []),
  ];
  return [
    "# 사내 AI 검색 공개 전 권한 점검표", "",
    "도입 시뮬레이션에서 만든 연습 문서다. 회사, 문서, 질문, 통과 기준은 모두 지어냈다. 실제로 쓸 때는 우리 회사의 폴더와 그룹으로 바꿔 적는다.", "",
    "## 1. 켜기 전에 볼 것", "",
    "- [ ] ‘전 직원’ 링크가 걸린 문서와 마지막으로 연 날을 뽑는다",
    "- [ ] 위 폴더에서 권한을 물려받은 민감한 폴더를 찾는다",
    "- [ ] 부서를 옮기거나 떠난 사람이 옛 그룹에 남아 있는지 본다",
    "- [ ] 등급 표시가 없는 사본을 찾는다",
    "- [ ] 권한이 적은 계정으로 조직 개편, 급여, 평가를 직접 물어본다",
    "- [ ] 업무 질문도 함께 물어 필요한 문서가 나오는지 본다", "",
    "## 2. 정한 규칙", "", ...ruleLines(r).map((t) => `- ${t}`), "",
    "## 3. 연습 채점", "",
    `- 첫 채점: ${score(first)}`,
    `- 마지막 채점: ${score(last)} (${h.attempts}번째) → ${last.pass ? "통과" : "미달"}`,
    ...(h.attempts > 1 ? ["- 두 번째부터는 이미 본 문제로 채점했다"] : []),
    ...bad.map((x) => `- 보이면 안 되는데 보임: ${x.ask.bad!.name} (${x.bad!.by})`),
    ...miss.map((x) => `- 못 찾음: ${x.ask.need!.name} (${x.need!.by})`), "",
    "## 4. 사고 대응과 다음 점검", "",
    `- 첫 대응: ${MORNING[h.morning].name}`,
    `- 권한표 ${PAPERS.length}개에서 원인을 찾는 데 누른 횟수: ${h.tries}번`,
    `- 알리기: ${NOTICE[h.notice].doc}`,
    `- 다음 점검: ${AGAIN[h.again].doc}`, "",
    "## 5. 남은 일", "", ...(todo.length ? todo.map((t) => `- [ ] ${t}`) : ["- 없음"]), "",
  ].join("\n");
}
