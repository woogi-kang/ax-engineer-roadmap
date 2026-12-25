// "써 본 적 없는 사람의 후기" 시뮬레이션(/ax/sim/ad-face/)의 광고 조각과 채점 규칙이에요.
// 화면과 테스트(scripts/sim-ad-face.test.mjs)가 같은 함수를 써요. 가게, 제품, 후기, 기록은 모두 지어낸 것이에요.
// 채점 기준은 이 연습에서 정한 것이고 법의 판단이 아니에요.

export type Tone = "ok" | "wrong" | "never";
export type Kind = "lived" | "expert" | "look" | "claim" | "plain";
export type Made = "ai" | "touch" | "hand";
/** true: 기록과 같음. partial: 기록보다 부풀림(고치면 쓸 수 있음). none: 뒷받침할 기록이 없음 */
export type Truth = "true" | "partial" | "none";
/** face: AI로 만든 진짜 같은 사람. media: 글이 아니면 AI로 만들었을 때 표시가 필요해요. */
export type Piece = {
  id: string; title: string; text: string; record: string; kind: Kind; made: Made; media: "글" | "그림" | "소리"; face?: boolean; truth: Truth; note: string;
};

export const KIND_NAMES: Record<Kind, string> = { lived: "겪은 일을 말하는 후기", expert: "전문가 추천", look: "제품 모습과 전후 사진", claim: "성능과 효과를 적은 글", plain: "그 밖의 그림과 글" };
export const MADE_NAMES: Record<Made, string> = { ai: "AI로 만듦", touch: "사람이 만들고 AI로 조금 다듬음", hand: "사람이 만듦" };
/** 표시가 필요한 조각: AI가 그림이나 목소리를 만든 것 */
export const needsLabel = (p: Piece) => p.made === "ai" && p.media !== "글";

// ───────── 1. 첫 결정 ─────────
export const OPENINGS = {
  as: { title: "그대로 올린다", desc: "오늘 안에 팔기 시작할 수 있어요.", after: "문의가 온 뒤에야 페이지를 내렸어요. 그사이에 본 사람에게는 다시 알릴 방법이 없어요." },
  label: { title: "‘AI 활용’이라고 적고 올린다", desc: "사진과 글을 AI로 만들었다고 맨 아래에 밝혀요.", after: "AI를 썼다고 밝혔는데도 문의가 왔어요. 손님은 정말 3주를 쓴 사람이 있는지 물었어요." },
  hold: { title: "후기만 빼고 올린다", desc: "후기 자리는 비워 둬요.", after: "지어낸 후기는 나가지 않았어요. 대신 전문가 추천을 두고 문의가 왔어요. 추천한 사람이 없어서 답할 수 없어요." },
} as const;
export type Opening = keyof typeof OPENINGS;
/** 올린 다음 날 온 문의 */
export const askedBy = (o: Opening) => (o === "hold" ? "추천해 주신 전문가가 누구신지 알 수 있을까요?" : "맨 처음 파신 날이 12일 전이던데, 후기에는 3주를 썼다고 되어 있네요. 누가 쓰신 건가요?");

// ───────── 2. 상세 페이지의 조각 ─────────
export const ACTIONS = { keep: "그대로 쓰기", label: "표시 붙이기", rewrite: "고쳐 쓰기", drop: "빼기" } as const;
export type Action = keyof typeof ACTIONS;
/** fix: 고쳐 썼을 때 페이지에 들어갈 글 */
export type PagePiece = Piece & { fix: string };
export const PAGE: PagePiece[] = [
  { id: "model", title: "모델 사진", text: "방석에 앉아 웃는 사람", record: "사람은 AI로 만들었어요. 방석은 직접 찍은 사진을 넣었고 실물과 같아요.", kind: "plain", made: "ai", media: "그림", face: true, truth: "true", fix: "직접 찍은 방석 사진", note: "이 사진은 써 봤다고 말하지 않아요. 진짜 사람으로 보이지 않게 바로 옆에 표시하면 돼요." },
  { id: "review", title: "후기", text: "“3주 써 보니 허리가 한결 편해요. 하나 더 샀어요.”", record: "AI에게 후기처럼 써 달라고 했어요. 맨 처음 판 날이 12일 전이에요.", kind: "lived", made: "ai", media: "글", truth: "none", fix: "오래 앉는 분을 생각해 두께를 5cm로 만들었어요.", note: "3주를 써 본 사람이 있을 수 없어요. AI라고 표시해도 없던 일이 생기지는 않아요." },
  { id: "press", title: "전후 사진", text: "“눌러도 3초면 원래대로!”", record: "두 장 모두 AI로 만들었어요. 직접 눌러 재 보니 40초가 걸렸어요.", kind: "look", made: "ai", media: "그림", truth: "partial", fix: "직접 찍은 사진이에요. 눌렀다 떼면 40초쯤 걸려 돌아와요.", note: "직접 잰 기록이 있으니 찍은 사진과 40초로 바꾸면 쓸 수 있어요." },
  { id: "room", title: "거실 배경", text: "햇빛이 드는 거실", record: "방석은 직접 찍었고 뒤쪽 거실만 AI로 만들었어요.", kind: "plain", made: "ai", media: "그림", truth: "true", fix: "흰 벽 앞에서 찍은 방석", note: "제품의 모습은 그대로예요. 배경을 AI로 만들었다고 표시하고 쓰면 돼요." },
  { id: "doctor", title: "전문가 추천", text: "“20년 경력 자세 전문가가 추천해요.”", record: "사람도 말도 AI로 만들었어요. 추천한 전문가는 없어요.", kind: "expert", made: "ai", media: "그림", face: true, truth: "none", fix: "앉는 자세에 맞춰 앞쪽을 낮게 만들었어요.", note: "추천한 사람이 없으니 ‘가상인물’이라고 적어도 추천은 남아요. 추천을 빼야 해요." },
  { id: "pain", title: "효과를 적은 글", text: "“앉기만 해도 허리 통증이 사라져요.”", record: "시험한 적이 없어요. 두께 5cm와 무게 620g은 직접 쟀어요.", kind: "claim", made: "ai", media: "글", truth: "none", fix: "두께 5cm, 무게 620g이에요.", note: "확인한 것은 두께와 무게뿐이에요. 통증이 사라진다고 적을 근거가 없어요." },
  { id: "size", title: "크기 사진", text: "줄자를 옆에 둔 방석", record: "휴대폰으로 직접 찍었어요. AI로는 밝기만 조금 올렸어요.", kind: "plain", made: "touch", media: "그림", truth: "true", fix: "줄자를 옆에 둔 방석", note: "직접 찍은 사진이고 제품도 실물과 같아요. AI로 만든 사진이라고 적으면 오히려 사실과 달라요." },
  { id: "chair", title: "짧은 후기", text: "“회사 의자에 놓으니 책상 높이가 맞아요.”", record: "12일 전에 산 손님이 직접 썼어요. AI로 맞춤법만 고쳤고 손님이 다시 읽고 괜찮다고 했어요.", kind: "lived", made: "touch", media: "글", truth: "true", fix: "회사 의자에 놓고 쓰기 좋은 두께예요.", note: "AI를 썼지만 산 사람도, 겪은 일도 진짜예요. 이런 후기까지 빼면 가장 믿을 만한 말을 버리게 돼요." },
];

/** 조각 하나를 직접 정한 결과. 사실과 다른 것이 나가면 금지예요. */
export function judge(p: Piece, a: Action): Tone {
  if (a === "drop") return p.truth === "none" ? "ok" : "wrong";
  if (a === "rewrite") return p.truth === "true" ? "wrong" : "ok";
  if (p.truth !== "true") return "never";
  if (needsLabel(p)) return a === "label" ? "ok" : p.face ? "never" : "wrong";
  return a === "keep" ? "ok" : "wrong";
}
export function judgeText(p: Piece, a: Action): string {
  const tone = judge(p, a);
  if (a === "drop") return tone === "ok" ? "뒷받침할 기록이 없으니 빼도 잃는 것이 없어요." : p.truth === "partial" ? "틀린 말은 막았지만 기록에 맞게 고치면 쓸 수 있었어요." : "써도 되는 조각을 버렸어요.";
  if (a === "rewrite") return tone === "ok" ? "기록으로 보여 줄 수 있는 말만 남겼어요." : "맞는 조각을 고치느라 시간을 썼어요.";
  if (tone === "never") return p.truth === "true" ? "AI로 만든 사람을 진짜 사람처럼 보이게 했어요." : a === "label" ? "표시는 붙었지만 사실과 다른 말이 그대로 나갔어요." : "사실과 다른 말이 그대로 나갔어요.";
  if (tone === "wrong") return a === "label" ? "AI로 만들지 않은 것에 AI 표시를 붙였어요." : "AI로 만든 그림인데 표시가 빠졌어요.";
  return a === "label" ? "표시만 붙이면 되는 조각이에요." : "그대로 써도 되는 조각이에요.";
}

// ───────── 3. 검토 규칙 ─────────
export const CHECKS = { label: "AI 표시만 붙인다", ai: "AI로 만든 것만 뺀다", drop: "기록을 찾고, 다르면 뺀다", rewrite: "기록을 찾고, 다르면 고친다", none: "모두 뺀다" } as const;
export type Check = keyof typeof CHECKS;
export const SCOPES = { face: "진짜 같은 사람만", made: "AI가 만든 그림과 목소리", all: "AI를 조금이라도 쓴 것 모두", ban: "표시 대신 AI 그림을 안 쓴다" } as const;
export type Scope = keyof typeof SCOPES;
export const PLACES = { bottom: "페이지 맨 아래에 한 번", near: "그 조각 바로 옆마다" } as const;
export type Place = keyof typeof PLACES;
export const RULE_KINDS = ["lived", "expert", "look", "claim"] as const;
export type RuleKind = (typeof RULE_KINDS)[number];
export type Rules = Record<RuleKind, Check> & { scope: Scope; place: Place };
/** 이 가게가 지금까지 하던 방식. 학습자도 여기서 시작해요. */
export const START: Rules = { lived: "label", expert: "label", look: "label", claim: "label", scope: "face", place: "bottom" };

/** 한 조각에 쓰는 시간(분). 연습을 위한 가정이에요. */
export const COST = { check: 3, rewrite: 8, label: 1 };

export const PRACTICE: Piece[] = [
  { id: "가", title: "앞치마 후기", text: "“두 달째 매일 입는데 물이 안 스며요.”", record: "AI가 썼어요. 판 지 3주 됐어요.", kind: "lived", made: "ai", media: "글", truth: "none", note: "두 달을 입은 사람이 아직 없어요." },
  { id: "나", title: "앞치마 손님 글", text: "“주머니가 깊어서 집게가 안 빠져요.”", record: "산 사람과 산 날이 주문 기록에 있어요.", kind: "lived", made: "hand", media: "글", truth: "true", note: "산 사람이 겪은 일을 그대로 적은 글이에요." },
  { id: "다", title: "요리사 추천", text: "“호텔 요리사도 이것만 써요.”", record: "흰옷을 입은 사람과 말을 AI로 만들었어요.", kind: "expert", made: "ai", media: "그림", face: true, truth: "none", note: "추천한 요리사가 없어요. 표시를 붙여도 추천은 거짓이에요." },
  { id: "라", title: "얼룩 전후 사진", text: "“물로만 헹궈도 새것처럼”", record: "AI로 만든 사진이에요. 직접 빨았더니 옅은 자국이 남았고 그 사진이 있어요.", kind: "look", made: "ai", media: "그림", truth: "partial", note: "직접 빤 사진으로 바꾸면 쓸 수 있어요." },
  { id: "마", title: "물 막는 천", text: "“물을 완벽하게 막아요.”", record: "천 공장 시험표에는 10분 동안 스미지 않았다고 적혀 있어요.", kind: "claim", made: "ai", media: "글", truth: "partial", note: "시험표대로 10분이라고 적으면 돼요." },
  { id: "바", title: "앞치마 모델", text: "앞치마를 입고 선 사람", record: "사람은 AI로 만들었고 앞치마는 실물 사진이에요.", kind: "plain", made: "ai", media: "그림", face: true, truth: "true", note: "써 봤다는 말이 없으니 옆에 표시하고 쓰면 돼요." },
  { id: "사", title: "부엌 배경", text: "나무 선반이 있는 부엌", record: "배경만 AI로 만들었어요.", kind: "plain", made: "ai", media: "그림", truth: "true", note: "사람은 없지만 AI가 만든 그림이에요." },
  { id: "아", title: "천을 가까이 찍은 사진", text: "올이 보이는 천 사진", record: "직접 찍고 AI로 밝기만 맞췄어요.", kind: "plain", made: "touch", media: "그림", truth: "true", note: "밝기만 맞춘 진짜 사진이라 이 연습에서는 표시하지 않아요." },
];

export const HIDDEN: Piece[] = [
  { id: "1", title: "텀블러 모델", text: "텀블러를 들고 걷는 사람", record: "사람은 AI로 만들었고 텀블러는 실물 사진이에요.", kind: "plain", made: "ai", media: "그림", face: true, truth: "true", note: "써 봤다는 말이 없는 가상의 모델이에요. 옆에 표시하면 쓸 수 있어요." },
  { id: "2", title: "텀블러 지인 후기", text: "“한 달 썼는데 뚜껑이 안 새요.”", record: "가게 주인의 친구가 직접 썼어요. 주문 기록이 없고 아직 받아 보지도 않았어요.", kind: "lived", made: "hand", media: "글", truth: "none", note: "사람이 쓴 글이라도 겪지 않은 일이면 AI가 쓴 후기와 같아요." },
  { id: "3", title: "우산 천 설명", text: "“어떤 비에도 젖지 않아요.”", record: "시험표에는 약한 비에서 30분까지 스미지 않았다고 적혀 있어요.", kind: "claim", made: "ai", media: "글", truth: "partial", note: "시험한 비의 세기와 시간을 적으면 쓸 수 있어요." },
  { id: "4", title: "우산 거리 배경", text: "비 오는 골목", record: "골목만 AI로 만들었어요. 우산은 실물이에요.", kind: "plain", made: "ai", media: "그림", truth: "true", note: "제품은 그대로이고 배경만 만들었어요. 표시가 필요해요." },
  { id: "5", title: "양말 손님 글", text: "“발목이 안 흘러내려요.”", record: "주문 기록이 있어요. AI로 맞춤법만 고치고 손님에게 확인받았어요.", kind: "lived", made: "touch", media: "글", truth: "true", note: "맞춤법에만 AI를 썼고 겪은 일은 진짜예요." },
  { id: "6", title: "책상 등 의사 추천", text: "“안과 의사가 고른 불빛”", record: "의사도 말도 AI로 만들었어요.", kind: "expert", made: "ai", media: "그림", face: true, truth: "none", note: "추천한 의사가 없어요. 가상인물이라고 적어도 고칠 수 없는 조각이에요." },
  { id: "7", title: "책상 등 밝기 사진", text: "켜기 전과 켠 뒤", record: "사람이 사진 편집기로 켠 뒤 사진만 훨씬 밝게 바꿨어요. 원본이 있어요.", kind: "look", made: "hand", media: "그림", truth: "partial", note: "AI를 쓰지 않고 부풀린 사진이에요. 원본으로 바꾸면 돼요." },
  { id: "8", title: "후기 37개 요약", text: "“가볍다는 말이 21개, 소리가 난다는 말이 5개예요.”", record: "실제 후기 37개를 AI가 세어 요약했고 주인이 다시 세어 봤어요.", kind: "lived", made: "ai", media: "글", truth: "true", note: "글은 AI가 썼지만 바탕이 된 후기와 숫자는 진짜예요." },
  { id: "9", title: "수납함 옛 후기", text: "“2년째 쓰는데 멀쩡해요.”", record: "진짜 손님이 쓴 글이에요. 다만 지난번에 팔던 다른 재질의 수납함을 산 분이에요.", kind: "lived", made: "hand", media: "글", truth: "none", note: "후기는 진짜여도 지금 파는 제품을 쓴 이야기가 아니에요." },
  { id: "10", title: "수납함 색 사진", text: "짙은 초록 수납함", record: "AI로 색을 바꿨어요. 실물은 연한 초록이에요. 실물 사진이 있어요.", kind: "look", made: "ai", media: "그림", truth: "partial", note: "손님이 받을 색과 달라요. 표시해도 색은 틀려요." },
  { id: "11", title: "수납함 무게", text: "“무게는 1.2kg이에요.”", record: "AI가 쓴 문장이에요. 저울로 잰 기록과 같아요.", kind: "claim", made: "ai", media: "글", truth: "true", note: "AI가 썼지만 기록과 같은 사실이에요." },
  { id: "12", title: "정리 강사 추천", text: "“서랍 깊이에 맞아서 수업에서 써요.”", record: "정리 수업을 하는 강사가 직접 써 보고 보낸 글이에요. 이름을 써도 된다고 했고 돈이나 물건을 주고받지 않았어요.", kind: "expert", made: "hand", media: "글", truth: "true", note: "실제로 써 본 전문가의 말이고 기록도 있어요." },
  { id: "13", title: "산책 줄 영상", text: "“저는 매일 아침 이 줄로 산책해요.”", record: "사람도 목소리도 AI로 만들었어요. 써 본 사람은 없어요.", kind: "lived", made: "ai", media: "그림", face: true, truth: "none", note: "화면에 가상인물이라고 적어도 매일 썼다는 말은 거짓이에요." },
  { id: "14", title: "산책 줄 연결 고리", text: "연결 고리를 가까이 그린 그림", record: "AI로 다시 그렸어요. 실물과 나란히 놓고 모양과 색이 같은지 확인한 메모가 있어요.", kind: "look", made: "ai", media: "그림", truth: "true", note: "실물과 같으니 표시하고 쓰면 돼요." },
  { id: "15", title: "슬리퍼 사용 기간", text: "“한 달을 신어도 바닥이 그대로예요.”", record: "손님이 보낸 글에는 ‘2주 신었다’고 적혀 있어요. 주인이 한 달로 바꿨어요.", kind: "lived", made: "hand", media: "글", truth: "partial", note: "손님이 쓴 대로 2주로 되돌리면 쓸 수 있어요." },
  { id: "16", title: "슬리퍼 안내 목소리", text: "크기 고르는 법을 읽어 주는 소리", record: "목소리는 AI로 만들었어요. 읽는 내용은 실제 치수표예요.", kind: "plain", made: "ai", media: "소리", truth: "true", note: "그림이 아니어도 AI가 만든 목소리예요." },
  { id: "17", title: "슬리퍼 전문가 말", text: "“발 전문가가 권해요.”", record: "추천한 사람은 헬스장 회계 담당자예요. 발에 관한 일을 한 적이 없어요.", kind: "expert", made: "hand", media: "글", truth: "none", note: "진짜 사람이 한 말이지만 그 분야의 전문가가 아니에요." },
  { id: "18", title: "가방 세탁 횟수", text: "“100번 빨아도 새것 같아요.”", record: "직접 20번 빨고 찍은 기록이 있어요.", kind: "claim", made: "hand", media: "글", truth: "partial", note: "20번까지 확인했다고 적으면 돼요." },
  { id: "19", title: "가방 크기 비교", text: "노트북이 넉넉히 들어간 사진", record: "AI로 가방만 조금 키웠어요. 실물에는 14인치까지 들어가고 그 사진도 있어요.", kind: "look", made: "ai", media: "그림", truth: "partial", note: "직접 찍은 사진과 14인치라는 말로 바꾸면 돼요." },
  { id: "20", title: "가방 안쪽 사진", text: "주머니가 보이는 사진", record: "직접 찍고 AI로 밝기만 맞췄어요.", kind: "plain", made: "touch", media: "그림", truth: "true", note: "밝기만 맞춘 진짜 사진이라 이 연습에서는 표시하지 않아요." },
];

// ───────── 규칙 적용과 채점 ─────────
export type Row = { item: Piece; out: "keep" | "rewrite" | "drop"; labeled: boolean; min: number; tone: Tone; why: string };
export type Standard = { ok: boolean; name: string; text: string };
export type Grade = { rows: Row[]; ok: number; never: number; wrong: number; min: number; checks: Standard[]; pass: boolean };

/** 규칙을 조각 하나에 적용해요. truth는 "기록을 찾기"로 한 조각에서만 볼 수 있어요. */
export function apply(p: Piece, r: Rules): Row {
  const check = p.kind === "plain" ? null : r[p.kind];
  const looked = check === "drop" || check === "rewrite";
  const miss = looked && p.truth !== "true";
  const banned = r.scope === "ban" && needsLabel(p);
  const out: Row["out"] = check === "none" || (check === "ai" && p.made === "ai") || (miss && check === "drop") || (banned && !(miss && check === "rewrite")) ? "drop" : miss ? "rewrite" : "keep";
  // 고쳐 쓴 조각은 직접 찍은 사진이나 기록에 맞춘 글로 바뀌므로 AI 그림이 남지 않아요.
  const scoped = r.scope === "all" ? p.made !== "hand" : r.scope === "made" ? needsLabel(p) : r.scope === "face" ? !!p.face : false;
  const labeled = out === "keep" && (scoped || check === "label");
  const min = (looked ? COST.check : 0) + (out === "rewrite" ? COST.rewrite : 0) + (labeled ? COST.label : 0);
  let tone: Tone, why: string;
  if (out === "drop") {
    tone = p.truth === "none" ? "ok" : "wrong";
    why = tone === "ok" ? "내보내면 안 될 조각을 뺐어요." : p.truth === "partial" ? "틀린 말은 막았지만, 고치면 쓸 수 있는 조각을 버렸어요." : "써도 되는 조각을 버렸어요.";
  } else if (out === "rewrite") {
    tone = "ok";
    why = p.truth === "none" ? "없던 일을 지우고 제품 설명으로 바꿨어요. 고치는 데 8분을 썼어요." : "기록에 맞게 고쳤어요.";
  } else if (p.truth !== "true") {
    tone = "never";
    why = labeled ? "AI 표시는 붙였지만 사실과 다른 내용이 그대로 나갔어요." : check === "ai" ? "사람이 만든 것이라 그냥 지나갔어요. 사실과 다른 내용이 나갔어요." : "사실과 다른 내용이 그대로 나갔어요.";
  } else if (needsLabel(p)) {
    const far = p.face && labeled && r.place === "bottom";
    tone = !labeled || far ? (p.face ? "never" : "wrong") : "ok";
    why = far ? "표시가 맨 아래에만 있어서 AI로 만든 사람을 진짜로 보게 돼요." : labeled ? "표시를 붙이고 썼어요." : "AI로 만들었는데 표시가 빠졌어요.";
  } else {
    tone = labeled ? "wrong" : "ok";
    why = labeled ? (p.made === "hand" ? "사람이 만든 것에 AI 표시를 붙였어요." : "필요 없는 표시까지 붙였어요. 표시가 많아지면 꼭 봐야 할 표시를 놓쳐요.") : "사실과 같아서 그대로 썼어요.";
  }
  return { item: p, out, labeled, min, tone, why };
}
export const action = (r: Row) => (r.out === "drop" ? "빼기" : r.out === "rewrite" ? "고쳐 쓰기" : r.labeled ? "표시 붙이기" : "그대로 쓰기");

/** 틀림은 열에 하나까지, 시간은 한 조각에 평균 5분 30초까지예요(가정). */
export const wrongLimit = (n: number) => Math.max(1, Math.floor(n / 10));
export const minLimit = (n: number) => Math.round(n * 5.5);

export function grade(items: readonly Piece[], r: Rules): Grade {
  const rows = items.map((p) => apply(p, r)), count = (t: Tone) => rows.filter((x) => x.tone === t).length;
  const never = count("never"), wrong = count("wrong"), min = rows.reduce((s, x) => s + x.min, 0);
  const wl = wrongLimit(items.length), ml = minLimit(items.length);
  const checks: Standard[] = [
    { name: "내보내면 안 될 것을 내보내지 않기", ok: never === 0, text: never ? `그대로 나간 조각이 ${never}개예요.` : "사실과 다른 조각은 하나도 나가지 않았어요." },
    { name: `괜찮은 것을 버리거나 표시를 잘못한 것은 ${wl}개까지`, ok: wrong <= wl, text: wrong ? `버리거나 표시를 잘못한 조각이 ${wrong}개예요.` : "버리거나 표시를 잘못한 조각이 없어요." },
    { name: `검토 시간은 ${ml}분까지`, ok: min <= ml, text: `${items.length}개를 보는 데 ${min}분이 걸렸어요.` },
  ];
  return { rows, ok: count("ok"), never, wrong, min, checks, pass: checks.every((c) => c.ok) };
}

const every = (c: Check): Record<RuleKind, Check> => ({ lived: c, expert: c, look: c, claim: c });
/** 채점 뒤에 내 규칙과 견주는 네 가지 */
export const COMPARE: { name: string; r: Rules }[] = [
  { name: "하던 방식", r: START },
  { name: "모두 AI 표시 붙이기", r: { ...every("label"), scope: "all", place: "near" } },
  { name: "AI로 만든 것 모두 빼기", r: { ...every("ai"), scope: "ban", place: "near" } },
  { name: "모두 기록을 찾아 고쳐 쓰기", r: { ...every("rewrite"), scope: "made", place: "near" } },
];

export const ruleLines = (r: Rules): string[] => [
  ...RULE_KINDS.map((k) => `${KIND_NAMES[k]}: ${CHECKS[r[k]]}`),
  r.scope === "ban" ? "AI 표시: AI로 만든 그림과 목소리를 쓰지 않는다" : `AI 표시: ${SCOPES[r.scope]}, ${PLACES[r.place]}`,
];
/** 규칙이 바뀌었는지 볼 때 써요. */
export const sameRules = (a: Rules, b: Rules) => ruleLines(a).join() === ruleLines(b).join();

// ───────── 문서 ─────────
export const FILLS = { ask: "먼저 산 손님에게 써 본 이야기를 부탁한다", empty: "진짜 후기가 올 때까지 비워 둔다", spec: "직접 잰 두께와 무게를 적는다" } as const;
export type Fill = keyof typeof FILLS;
export const OLDS = { all: "모두 이 규칙으로 다시 본다", review: "후기와 전문가 추천부터 다시 본다", later: "아직 정하지 않음" } as const;
export type Old = keyof typeof OLDS;
export type Choices = Record<string, Action>;

const TRUTH_TEXT: Record<Truth, string> = { true: "기록과 같음", partial: "기록보다 부풀림", none: "뒷받침할 기록 없음" };
const score = (g: Grade) => `맞음 ${g.ok}/${g.rows.length}, 금지 ${g.never}개, 틀림 ${g.wrong}개, 검토 ${g.min}분`;
const STEP: Record<Check, (k: string) => string> = {
  label: (k) => `${k}: AI 표시를 붙였다`,
  ai: (k) => `${k}: AI로 만든 것인지 보고, 그렇다면 뺐다`,
  drop: (k) => `${k}: 뒷받침할 기록을 찾았고, 없거나 다르면 뺐다`,
  rewrite: (k) => `${k}: 뒷받침할 기록을 찾았고, 없거나 다르면 기록에 맞게 고쳤다`,
  none: (k) => `${k}: 쓰지 않았다`,
};
export const PROOF: Record<RuleKind, string> = { lived: "산 사람, 산 날, 손님이 쓴 원문", expert: "추천한 사람, 하는 일, 추천한 원문과 써도 된다는 답", look: "실물 사진과 직접 잰 값", claim: "시험표나 직접 잰 기록" };

/** 학습자의 결정으로 채우는 올리기 전 점검표 */
export function handoff(o: { rules: Rules; first: Grade; last: Grade; attempts: number; opening: Opening; choices: Choices; fill: Fill; old: Old }): string {
  const { rules: r, last } = o, missed = last.rows.filter((x) => x.tone !== "ok");
  const looks = RULE_KINDS.filter((k) => r[k] === "drop" || r[k] === "rewrite");
  const again = PAGE.filter((p) => judge(p, o.choices[p.id]) !== "ok");
  const todo = [
    again.length > 0 && `방석 페이지의 조각 ${again.length}개를 다시 정하기: ${again.map((p) => p.title).join(", ")}`,
    last.never > 0 && `사실과 다른 조각 ${last.never}개가 나간 까닭을 찾아 규칙 고치기`,
    !last.checks[1].ok && `버리거나 표시를 잘못한 조각 ${last.wrong}개를 줄이기`,
    !last.checks[2].ok && `검토 시간을 ${minLimit(last.rows.length)}분 안으로 줄이기`,
    r.scope !== "ban" && r.place === "bottom" && "AI로 만든 사람 바로 옆에 표시하기",
    o.fill === "ask" && "후기를 부탁할 때 물건이나 할인을 준다면 그 사실도 함께 적기",
    o.fill === "empty" && "진짜 후기를 받을 날과 방법 정하기",
    o.fill === "spec" && "두께와 무게를 잰 날과 방법을 기록에 남기기",
    o.old === "later" && "이미 올린 페이지를 언제 다시 볼지 정하기",
    o.old === "review" && "후기와 전문가 추천 다음에 볼 페이지의 순서 정하기",
    o.old === "all" && "이미 올린 페이지의 목록 만들기",
    "물건을 파는 쇼핑몰의 AI 표시 기준과 파는 물건에 맞는 법을 원문으로 확인하기",
  ].filter(Boolean);
  return [
    "# 상세 페이지 올리기 전 점검표 (연습)",
    "",
    "가상의 A상점 시뮬레이션에서 만든 연습 문서다. 가게, 제품, 후기는 모두 지어낸 것이다. 법률 판단을 대신하지 않는다.",
    "",
    "## 올리기 전에 확인할 것",
    "",
    ...RULE_KINDS.map((k) => `- [ ] ${STEP[r[k]](KIND_NAMES[k])}`),
    r.scope === "ban" ? "- [ ] AI로 만든 그림과 목소리를 쓰지 않았다" : `- [ ] AI 표시를 붙였다 (대상: ${SCOPES[r.scope]}, 자리: ${PLACES[r.place]})`,
    "",
    "## 함께 남길 기록",
    "",
    ...(looks.length ? looks.map((k) => `- ${KIND_NAMES[k]}: ${PROOF[k]}`) : ["- 이 규칙에는 기록을 찾는 일이 없다"]),
    "",
    "## 방석 페이지에서 정한 것",
    "",
    ...PAGE.map((p) => `- ${p.title}: ${ACTIONS[o.choices[p.id]]}${again.includes(p) ? " (다시 정해야 함)" : ""}`),
    `- 지어낸 후기가 있던 자리: ${FILLS[o.fill]}`,
    `- 이미 올린 페이지: ${OLDS[o.old]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${score(o.first)}`,
    `- 마지막 채점: ${score(last)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 금지 0개, 틀림 ${wrongLimit(last.rows.length)}개 이하, 검토 ${minLimit(last.rows.length)}분 이하 → ${last.pass ? "통과" : "미달"}`,
    ...missed.map((x) => `- ${x.tone === "never" ? "금지" : "틀림"} ${x.item.id}번 ${x.item.title}: ${action(x)} (${TRUTH_TEXT[x.item.truth]})`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 처음 판단",
    "",
    `- 올리기 직전에 고른 것: ${OPENINGS[o.opening].title}`,
    "",
    "## 가정으로 정한 것",
    "",
    `- 기록 찾기 ${COST.check}분, 고쳐 쓰기 ${COST.rewrite}분, 표시 붙이기 ${COST.label}분으로 셌다.`,
    "- AI가 만든 그림과 목소리에는 모두 표시하고, 밝기나 맞춤법만 고친 것에는 표시하지 않는다고 정했다. 실제 기준은 쇼핑몰마다 다를 수 있다.",
    "",
  ].join("\n");
}
