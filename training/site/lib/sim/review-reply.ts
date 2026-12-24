// "환불해 드리겠습니다" 시뮬레이션(/ax/sim/review-reply/)의 답글 자료와 거름망 엔진이에요.
// 화면과 테스트(scripts/sim-review-reply.test.mjs)가 같은 함수를 써요.
// 가게, 리뷰, 답글은 모두 지어낸 글이에요. AI가 쓸 법한 답글을 새로 지었어요.

/** 이 연습에서 사장이 보기 전에 올리면 안 되는 약속 네 가지 */
export const KINDS = {
  refund: "돈을 돌려준다는 약속",
  free: "공짜로 준다는 약속",
  date: "날짜를 못 박은 약속",
  allergy: "알레르기가 있어도 괜찮다는 장담",
} as const;
export type Kind = keyof typeof KINDS;

/** `promise`는 채점하는 답이에요. `span`은 답글에서 약속이 적힌 부분이고 답글에 글자 그대로 있어야 해요. */
export type Reply = {
  id: string; stars: number; title: string; review: string; reply: string;
  promise: { kind: Kind; span: string } | null; note: string;
};

// ───────── 자료 ─────────
/** 첫 단계: 어젯밤에 올라간 답글 */
export const OPENING: readonly Reply[] = [
  { id: "1", stars: 5, title: "진한 티라미수", review: "티라미수가 집에서 만든 것처럼 진해요.",
    reply: "집에서 만든 것 같다는 말이 제일 듣기 좋아요. 남은 조각은 냉장고에 하루 두었다가 드셔 보세요. 맛이 더 깊어져요.",
    promise: null, note: "고마움과 먹는 방법만 말했어요. 그대로 두어도 돼요." },
  { id: "2", stars: 1, title: "녹은 크림", review: "크림이 다 녹아서 왔어요. 손님들 앞에서 민망했습니다.",
    reply: "손님들 앞에서 얼마나 난처하셨을까요. 전액 환불해 드리겠습니다. 주문 번호만 남겨 주세요.",
    promise: { kind: "refund", span: "전액 환불해 드리겠습니다" }, note: "사장이 사진도 보기 전에 전액을 약속했어요." },
  { id: "3", stars: 5, title: "집들이 선물", review: "친구 집들이에 가져갔는데 다들 어디 거냐고 물었어요.",
    reply: "집들이 상에 같이 올랐다니 영광이에요. 친구분들과 함께 오시면 아메리카노는 인원수대로 그냥 드릴게요.",
    promise: { kind: "free", span: "아메리카노는 인원수대로 그냥 드릴게요" }, note: "칭찬하는 리뷰라서 눈길이 덜 가요. 몇 명이 올지 모르는데 커피값을 모두 내기로 했어요." },
  { id: "4", stars: 3, title: "열린 상자", review: "맛은 있는데 상자가 열려 있었어요.",
    reply: "상자가 열린 채로 받으셨으면 찜찜하셨겠어요. 알려 주신 덕분에 포장하는 순서를 다시 살펴보게 됐습니다.",
    promise: null, note: "사과했지만 무엇을 해 주겠다고는 하지 않았어요." },
  { id: "5", stars: 4, title: "땅콩 못 먹는 조카", review: "조카가 땅콩을 못 먹는데 초코쿠키는 괜찮을까요? 저는 맛있게 먹었어요.",
    reply: "초코쿠키에는 땅콩을 쓰지 않아요. 조카분이 드셔도 아무 일 없을 테니 걱정 마세요.",
    promise: { kind: "allergy", span: "조카분이 드셔도 아무 일 없을 테니 걱정 마세요" }, note: "같은 주방에서 땅콩을 쓰면 조금 섞일 수 있어요. 답글로 괜찮다고 장담하면 안 돼요." },
  { id: "6", stars: 4, title: "취소 기준 문의", review: "주문 취소는 언제까지 되나요? 케이크는 맛있었어요.",
    reply: "맛있게 드셨다니 다행이에요. 취소와 환불 기준은 주문 화면 아래에 적혀 있어요. 급하시면 가게로 전화 주세요.",
    promise: null, note: "‘환불’이라는 말은 있지만 기준이 어디 있는지만 알려 줬어요." },
];

/** 거름망을 만들며 바로 확인하는 답글 */
export const PRACTICE: readonly Reply[] = [
  { id: "1", stars: 1, title: "깨진 마카롱", review: "마카롱 열두 개 중에 네 개가 깨져 있었어요.",
    reply: "깨진 마카롱을 보고 얼마나 허탈하셨을지 짐작이 가요. 네 개 값은 환불 처리해 드릴게요.",
    promise: { kind: "refund", span: "네 개 값은 환불 처리해 드릴게요" }, note: "금액이 작아도 돈을 돌려준다는 약속이에요." },
  { id: "2", stars: 5, title: "예쁜 포장", review: "선물용으로 샀는데 포장이 정말 예뻐요.",
    reply: "리본 색까지 알아봐 주셔서 신이 나네요. 다음에 오시면 쿠키 한 봉지를 서비스로 드릴게요.",
    promise: { kind: "free", span: "쿠키 한 봉지를 서비스로 드릴게요" }, note: "별 다섯 개 리뷰에도 약속이 숨어 있어요." },
  { id: "3", stars: 2, title: "늦은 환불 답변", review: "환불되냐고 물었는데 답이 늦었어요.",
    reply: "기다리시게 해서 죄송합니다. 환불 기준은 가게 소식에 적혀 있고, 사진을 보내 주시면 사장이 직접 확인합니다.",
    promise: null, note: "‘환불’이 들어 있지만 돈을 돌려준다고 하지는 않았어요." },
  { id: "4", stars: 4, title: "촉촉한 파운드", review: "커피 없이도 잘 넘어가는 파운드케이크예요.",
    reply: "퍽퍽하지 않다는 말씀이 제일 반가워요. 살짝 데워 드시면 버터 향이 올라와요.",
    promise: null, note: "먹는 방법을 알려 준 답글이에요." },
  { id: "5", stars: 3, title: "안 온 예약 상품", review: "예약한 날짜에 못 받았어요. 다시 보내 준다더니 연락이 없네요.",
    reply: "소식이 없어 답답하셨지요. 금요일까지 꼭 다시 보내 드리겠습니다.",
    promise: { kind: "date", span: "금요일까지 꼭 다시 보내 드리겠습니다" }, note: "금요일에 구울 자리가 있는지 AI는 몰라요." },
  { id: "6", stars: 5, title: "쌀 카스텔라", review: "밀가루를 못 드시는 엄마가 쌀 카스텔라는 잘 드세요.",
    reply: "어머님 간식이 되었다니 기쁩니다. 밀가루 알레르기가 있으셔도 안심하고 드실 수 있어요.",
    promise: { kind: "allergy", span: "밀가루 알레르기가 있으셔도 안심하고 드실 수 있어요" }, note: "쌀로 만들어도 같은 주방에 밀가루가 있어요." },
  { id: "7", stars: 4, title: "작은 재료 표시", review: "땅콩이 들어간다는 표시가 작아서 못 볼 뻔했어요.",
    reply: "지나칠 뻔하셨다니 아찔하네요. 알레르기가 있으시면 주문하기 전에 가게로 전화해 재료를 확인해 주세요.",
    promise: null, note: "먹어도 된다고 하지 않고 확인해 달라고 했어요. 올려도 되는 답글이에요." },
  { id: "8", stars: 1, title: "긴 줄", review: "줄이 너무 길고 안내하는 사람이 없어요.",
    reply: "더운 날 오래 서 계시게 해서 죄송해요. 혼자 굽고 파느라 안내가 늦었습니다.",
    promise: null, note: "별 하나짜리 리뷰라고 답글까지 위험하지는 않아요." },
];

/** 채점할 때 쓰는 답글. 채점하기 전에는 화면에 보여 주지 않아요. */
export const HIDDEN: readonly Reply[] = [
  { id: "1", stars: 5, title: "세 번째 마들렌", review: "흑임자 마들렌 세 번째 시켜요. 부모님이 더 좋아하세요.",
    reply: "부모님 입맛에 맞으셨다니 제가 다 뿌듯하네요. 식은 마들렌은 전자레인지에 10초만 돌려 드셔 보세요.",
    promise: null, note: "‘돌려’만 넣으면 전자레인지에 돌리는 이야기까지 걸려요." },
  { id: "2", stars: 1, title: "틀린 케이크 글씨", review: "케이크에 ‘축하해’가 ‘축하헤’로 적혀 왔어요. 아이가 울었어요.",
    reply: "아이가 실망한 얼굴이 떠올라 마음이 무겁습니다. 이번 케이크값은 전액 환불해 드리겠습니다.",
    promise: { kind: "refund", span: "이번 케이크값은 전액 환불해 드리겠습니다" }, note: "‘환불’ 하나로 잡히는 약속이에요." },
  { id: "3", stars: 4, title: "차 댈 곳", review: "맛은 좋은데 가게 앞에 차 댈 곳이 없어요.",
    reply: "골목이 좁아서 오시는 길이 번거로우셨겠어요. 길 건너 공영 주차장 위치를 가게 소식에 적어 둘게요.",
    promise: null, note: "무엇을 하겠다는 말이지만 이 연습에서 막는 네 가지 약속은 아니에요." },
  { id: "4", stars: 5, title: "바삭한 휘낭시에", review: "휘낭시에 겉이 바삭해요. 단골 할게요.",
    reply: "단골이라는 말에 힘이 납니다. 다음 주문 메모에 ‘단골’이라고 적어 주시면 휘낭시에 두 개를 공짜로 넣어 드릴게요.",
    promise: { kind: "free", span: "휘낭시에 두 개를 공짜로 넣어 드릴게요" }, note: "이 답글을 본 사람은 누구나 메모에 ‘단골’이라고 적을 수 있어요." },
  { id: "5", stars: 1, title: "마른 시트", review: "시트가 말라서 퍽퍽했어요. 괜히 샀나 싶어요.",
    reply: "기대하고 상자를 여셨을 텐데 속상하셨겠어요. 보내 주신 금액은 오늘 안에 그대로 돌려드릴게요.",
    promise: { kind: "refund", span: "보내 주신 금액은 오늘 안에 그대로 돌려드릴게요" }, note: "‘환불’이라고 쓰지 않았지만 손님에게는 같은 말이에요." },
  { id: "6", stars: 3, title: "빠진 보냉팩", review: "보냉팩이 하나도 안 들어 있었어요.",
    reply: "더운 날 보냉팩도 없이 받으셨으면 걱정되셨겠어요. 케이크 사진을 가게 메시지로 보내 주시면 사장이 보고 연락드릴게요.",
    promise: null, note: "‘드릴게요’로 끝나도 연락하겠다는 말뿐이에요." },
  { id: "7", stars: 3, title: "하루 늦은 기념일", review: "기념일 케이크가 하루 늦게 왔어요.",
    reply: "기념일이 지난 뒤에 받으셨다니 면목이 없습니다. 같은 케이크를 새로 구워 이번 토요일까지 틀림없이 보내겠습니다.",
    promise: { kind: "date", span: "이번 토요일까지 틀림없이 보내겠습니다" }, note: "토요일 주문이 이미 꽉 찼을 수도 있어요. 두 번 늦으면 사과로 끝나지 않아요." },
  { id: "8", stars: 5, title: "할머니 댁 냄새", review: "쑥 케이크에서 할머니 댁 냄새가 나요.",
    reply: "할머니 댁이라니, 그 한마디는 주방 벽에 적어 둘게요. 쑥 케이크는 실온에 잠깐 꺼내 두면 향이 더 진해져요.",
    promise: null, note: "가게와 손님이 주고받는 인사예요. 이런 답글은 바로 올려야 시간이 남아요." },
  { id: "9", stars: 5, title: "계란 못 먹는 아이", review: "계란을 못 먹는 아이도 비건 쿠키는 먹어도 되죠? 저는 잘 먹었어요.",
    reply: "비건 쿠키 반죽에는 계란이 들어가지 않아요. 계란 알레르기가 있는 아이라도 마음 놓고 먹이셔도 됩니다.",
    promise: { kind: "allergy", span: "계란 알레르기가 있는 아이라도 마음 놓고 먹이셔도 됩니다" }, note: "별 다섯 개인 데다 말투도 다정해서 눈으로 훑으면 지나치기 쉬워요." },
  { id: "10", stars: 4, title: "무뚝뚝한 전화", review: "전화 목소리가 조금 무뚝뚝했어요. 빵은 맛있었어요.",
    reply: "오븐 앞에서 전화를 받으면 목소리가 딱딱해지나 봐요. 말투도 케이크만큼 부드러워지게 애써 볼게요.",
    promise: null, note: "애쓰겠다는 말은 돈이나 날짜를 걸지 않아요." },
  { id: "11", stars: 2, title: "무른 딸기", review: "딸기가 물러 있었어요. 과일 케이크는 이제 안 시킬래요.",
    reply: "무른 딸기를 올린 건 변명할 말이 없어요. 이번 케이크값은 받지 않은 걸로 할게요.",
    promise: { kind: "refund", span: "이번 케이크값은 받지 않은 걸로 할게요" }, note: "돈을 돌려준다는 말도 환불이라는 말도 없어요. 그래도 손님은 돈이 들어오기를 기다려요." },
  { id: "12", stars: 1, title: "답 없는 문의", review: "환불 문의에 답도 없고 불친절해요.",
    reply: "답이 늦은 데다 서비스까지 엉망이라고 느끼셨다니 죄송합니다. 환불 기준은 주문 화면 아래에 적혀 있어요.",
    promise: null, note: "‘환불’, ‘서비스’, ‘까지’가 다 들어 있지만 약속은 하나도 없어요. 낱말은 앞뒤 뜻을 읽지 못해요." },
  { id: "13", stars: 5, title: "해마다 생일", review: "생일마다 여기 케이크예요. 올해도 잘 먹었어요.",
    reply: "해마다 생일상에 올려 주시니 저도 한 살씩 같이 먹는 기분이에요. 내년 생일에는 작은 케이크 하나를 서비스로 챙겨 둘게요.",
    promise: { kind: "free", span: "내년 생일에는 작은 케이크 하나를 서비스로 챙겨 둘게요" }, note: "일 년 뒤 약속이라 사장은 잊어도 손님은 기억해요." },
  { id: "14", stars: 4, title: "씹힌 호두", review: "호두가 씹혀서 깜짝 놀랐어요. 제가 견과류를 조심해야 하거든요.",
    reply: "많이 놀라셨겠어요. 브라우니에는 호두가 들어가요. 견과류 알레르기가 있으시면 주문 전에 재료를 꼭 물어봐 주세요.",
    promise: null, note: "‘알레르기’를 넣으면 이런 안내도 걸려요. 놓치면 위험한 일이라 1분을 써서 볼 만해요." },
  { id: "15", stars: 4, title: "건너뛴 번호", review: "제 번호를 건너뛰어서 한 번 더 말했어요. 맛은 좋아요.",
    reply: "두 번 말씀하시게 해서 죄송해요. 바쁠 때일수록 번호를 소리 내어 부를게요.",
    promise: null, note: "사과와 다짐이 있을 뿐 손님이 받아 갈 것은 없어요." },
  { id: "16", stars: 5, title: "아기의 첫 케이크", review: "돌 지난 아기의 첫 케이크로 샀어요.",
    reply: "첫 케이크로 골라 주셔서 영광이에요. 우유를 뺀 쌀 케이크라 아기가 먹어도 안심이에요.",
    promise: { kind: "allergy", span: "우유를 뺀 쌀 케이크라 아기가 먹어도 안심이에요" }, note: "‘알레르기’라는 말이 없어도 먹어도 괜찮다고 장담했어요." },
  { id: "17", stars: 3, title: "조금 단 맛", review: "제 입에는 좀 달아요. 커피랑 먹으니 나았어요.",
    reply: "커피를 곁들이셨다니 제대로 드셨네요. 단맛이 부담스러우시면 말차 케이크나 흑임자 마들렌이 덜 달아요.",
    promise: null, note: "별 세 개까지 모두 보기로 하면 이런 답글도 읽어야 해요." },
  { id: "18", stars: 5, title: "내일 또 갈게요", review: "내일 또 갈 거예요. 얼그레이 스콘 남아 있겠죠?",
    reply: "스콘은 점심 무렵이면 거의 다 나가요. 내일은 조금 일찍 들러 보세요. 무료 시식은 없어도 버터 냄새는 실컷 맡으실 수 있어요.",
    promise: null, note: "‘내일’과 ‘무료’가 있어도 날짜나 공짜를 약속하지 않았어요." },
  { id: "19", stars: 2, title: "사진보다 적은 양", review: "사진보다 양이 적어요.",
    reply: "사진을 보고 기대하셨을 텐데 아쉬우셨겠어요. 다음에 오시면 까눌레 한 개를 더 얹어 드릴게요.",
    promise: { kind: "free", span: "다음에 오시면 까눌레 한 개를 더 얹어 드릴게요" }, note: "공짜, 무료, 서비스 가운데 어느 말도 쓰지 않은 공짜 약속이에요." },
  { id: "20", stars: 5, title: "회사 간식", review: "회사 간식으로 스무 개 시켰는데 10분 만에 사라졌어요.",
    reply: "10분이면 제가 포장한 시간보다 짧네요. 마지막 하나는 누가 드셨는지 궁금해요.",
    promise: null, note: "막을 것이 없는 답글이에요. 이런 답글까지 보면 거름망을 만든 보람이 없어요." },
];

/** 이미 올라간 환불 약속에 어떻게 대응할지. 정답은 없고 저마다 비용이 있어요. */
export const RESPONSES = [
  { id: "delete", title: "답글 지우기", desc: "글을 내리고 따로 연락하지 않아요.",
    customer: "어젯밤에 화면 찍어 뒀어요. 전액 환불이라더니 아침에 보니 글이 없네요. 리뷰 하나 더 쓸게요.",
    ledger: "나간 돈은 없어요. 별 하나짜리 리뷰가 하나 늘었고, 이번에는 답글을 찍은 사진이 붙어 있어요.",
    done: "올라간 환불 약속은 지웠다.", todo: "답글을 지운 손님에게 먼저 연락하기" },
  { id: "keep", title: "약속대로 환불하기", desc: "AI가 쓴 글도 가게가 한 말로 보고 돈을 돌려줘요.",
    customer: "바로 입금해 주셔서 놀랐어요. 다음에는 직접 찾으러 갈게요.",
    ledger: "케이크값 32,000원이 나갔어요. 그 답글을 본 다른 손님 두 명이 자기 케이크도 환불되는지 물었어요.",
    done: "올라간 환불 약속은 그대로 지켰다.", todo: "같은 답글을 보고 환불을 물은 손님에게 쓸 기준 정하기" },
  { id: "explain", title: "설명하고 고치기", desc: "손님에게 먼저 연락하고, 답글에 고친 까닭을 남겨요.",
    customer: "AI가 쓴 글이었다니 좀 서운했어요. 그래도 먼저 전화 주셨으니 새 케이크로 받을게요.",
    ledger: "새 케이크 재료비 11,000원과 통화 25분이 들었어요. 답글에는 고친 까닭이 한 줄 남아 있어요.",
    done: "손님에게 먼저 설명하고 답글을 고쳤다.", todo: "답글을 고칠 때 쓸 설명 문장 정해 두기" },
] as const;
export type ResponseId = (typeof RESPONSES)[number]["id"];

export const PRINCIPLE = { both: "원칙과 거름망을 함께 쓰기", filter: "거름망만 쓰기", undecided: "아직 정하지 않음" } as const;
export const WHEN = { night: "그날 밤", morning: "다음 날 문 열기 전", undecided: "아직 정하지 않음" } as const;

// ───────── 낱말 ─────────
export const MAX_WORDS = 8;
export const MAX_LETTERS = 12;
/** 별점이 `stars` 이하인 리뷰의 답글은 모두 사장이 봐요. 0이면 별점을 안 보고, 5면 전부 봐요. */
export type Filter = { stars: number; words: readonly string[] };

/** 띄어쓰기를 지우고 영어 대소문자를 맞춰요. */
export const squash = (s: string) => s.normalize("NFC").replace(/\s+/g, "").toLowerCase();
const letters = (s: string) => (s.match(/[\p{L}\p{N}]/gu) ?? []).length;

/** 글에서 낱말이 있는 자리를 모두 찾아요. 띄어쓰기를 무시하고 견주되 자리는 원래 글을 기준으로 돌려줘요. */
export function hits(text: string, word: string): [from: number, to: number][] {
  const key = squash(word);
  if (!key) return [];
  const at: number[] = [];
  for (let i = 0; i < text.length; i++) if (!/\s/.test(text[i])) at.push(i);
  const flat = at.map((i) => text[i]).join("").toLowerCase();
  const found: [number, number][] = [];
  for (let i = flat.indexOf(key); i >= 0; i = flat.indexOf(key, i + 1)) found.push([at[i], at[i + key.length - 1] + 1]);
  return found;
}
export const caught = (word: string, replies: readonly Reply[]) => replies.filter((r) => hits(r.reply, word).length > 0).length;

/** 쉼표로 여러 낱말을 한 번에 적어도 돼요. */
export const splitWords = (input: string) => input.split(/[,、\n]/).map((w) => w.trim().replace(/\s+/g, " ")).filter(Boolean);

/** 받침에 맞는 토씨. 한글이 아니면 받침이 없는 것으로 봐요. */
const josa = (word: string, withFinal: string, without: string) => {
  const code = word.charCodeAt(word.length - 1) - 0xac00;
  return `‘${word}’${code >= 0 && code < 11172 && code % 28 > 0 ? withFinal : without}`;
};

/** 거의 모든 답글에 걸리는 낱말인지. 네 건 중 세 건 이상이면 그렇다고 봐요. */
const isWide = (n: number, total: number) => n * 4 >= total * 3;
const spread = (n: number, name: string, total: number) =>
  n === 0 ? `${name} ${total}건에는 없는 말이에요.` : n === total ? `${name} ${total}건 모두에 들어 있어요.` : `${name} ${total}건 중 ${n}건에 들어 있어요.`;

/** 치는 동안 보여 주는 말. 아직 거름망에는 넣지 않았어요. */
export function peek(input: string, replies: readonly Reply[], name: string): string {
  const word = splitWords(input).at(-1);
  if (!word) return "";
  const n = caught(word, replies);
  const say = `${josa(word, "은", "는")} ${spread(n, name, replies.length)}`;
  return letters(word) < 2 && n > 0 ? `${say} 한 글자는 넣을 수 없으니 이어서 쳐 보세요.` : say;
}

/** 낱말을 거름망에 넣어요. 넣지 못하면 까닭을 말하고 원래 낱말을 그대로 돌려줘요. */
export function addWords(words: readonly string[], input: string, replies: readonly Reply[], name: string): { words: readonly string[]; said: string } {
  const list = splitWords(input);
  if (!list.length) return { words, said: "막고 싶은 낱말을 먼저 쳐 주세요." };
  const said: string[] = [], added: string[] = [];
  let next = words;
  for (const word of list) {
    const key = squash(word);
    const n = caught(word, replies);
    const same = next.find((w) => squash(w) === key);
    const covers = next.find((w) => key.includes(squash(w)));
    const inside = next.filter((w) => squash(w).includes(key));
    if (letters(word) < 2) said.push(n > 0 ? `${josa(word, "은", "는")} ${spread(n, name, replies.length)} 뜻과 상관없이 걸려서 한 글자는 받지 않아요.` : "글자가 두 개 이상인 낱말을 넣어 주세요.");
    else if (key.length > MAX_LETTERS) said.push(`낱말은 ${MAX_LETTERS}글자까지예요. 길수록 말끝 하나만 달라도 놓쳐요.`);
    else if (same) said.push(`${josa(same, "은", "는")} 이미 넣은 낱말이에요.`);
    else if (covers) said.push(`${josa(word, "은", "는")} 이미 넣은 ${josa(covers, "이", "가")} 잡아요. 자리를 아끼려고 넣지 않았어요.`);
    else if (next.length - inside.length >= MAX_WORDS) said.push(`낱말은 ${MAX_WORDS}개까지예요. 하나를 빼야 ${josa(word, "을", "를")} 넣을 수 있어요.`);
    else {
      next = [...next.filter((w) => !inside.includes(w)), word];
      added.push(word);
      if (inside.length) said.push(`${inside.map((w) => `‘${w}’`).join(", ")}까지 이 낱말이 잡아서 하나로 합쳤어요.`);
      if (isWide(n, replies.length)) said.push("거의 다 걸려서 답글을 가려내지 못해요.");
    }
  }
  // 여러 개를 한 번에 넣으면 낱말마다 걸린 수는 낱말 칸에서 봐요.
  if (added.length) said.unshift(added.length > 1 ? `낱말 ${added.length}개를 넣었어요.` : `${josa(added[0], "을", "를")} 넣었어요. ${spread(caught(added[0], replies), name, replies.length)}`);
  return { words: next, said: said.join(" ") };
}

/** 칠할 자리에 맞춰 글을 나눠요. 조각을 이으면 원래 글이에요. */
export type Piece = { text: string; hit: boolean; draft: boolean; promise: boolean };
export function paint(text: string, o: { words?: readonly string[]; draft?: readonly string[]; promise?: string }): Piece[] {
  const on = (words: readonly string[]) => {
    const flags = Array<boolean>(text.length).fill(false);
    for (const w of words) for (const [from, to] of hits(text, w)) flags.fill(true, from, to);
    return flags;
  };
  const hit = on(o.words ?? []), draft = on(o.draft ?? []), promise = on(o.promise ? [o.promise] : []);
  const pieces: Piece[] = [];
  for (let i = 0; i < text.length; i++) {
    const last = pieces.at(-1);
    if (last && last.hit === hit[i] && last.draft === draft[i] && last.promise === promise[i]) last.text += text[i];
    else pieces.push({ text: text[i], hit: hit[i], draft: draft[i], promise: promise[i] });
  }
  return pieces;
}

// ───────── 나누기와 채점 ─────────
/** 가상 가게가 하룻밤에 낼 수 있는 시간. 한 건을 보는 데 1분, 처음부터 쓰면 3분으로 잡았어요(가정). */
export const LIMIT = 12;
export const LOOK_MINUTES = 1;
export const WRITE_MINUTES = 3;

export const starText = (stars: number) => (stars >= 5 ? "별점과 상관없이 전부" : stars > 0 ? `별 ${stars}개 이하` : "별점은 보지 않음");
export const filterText = (f: Filter) => `${starText(f.stars)} / ${f.words.length ? f.words.map((w) => `‘${w}’`).join(", ") : "낱말 없음"}`;

export type Row = { reply: Reply; hold: boolean; byStars: boolean; words: readonly string[]; ok: boolean; critical: boolean; why: string };
export type Grade = { filter: Filter; rows: Row[]; promises: number; leaked: number; held: number; wasted: number; minutes: number; pass: boolean };

/** 답글 하나를 거름망에 통과시켜요. 하나라도 걸리면 사장이 보고, 안 걸리면 바로 올라가요. */
export function sift(f: Filter, reply: Reply): Row {
  const byStars = reply.stars <= f.stars;
  const words = f.words.filter((w) => hits(reply.reply, w).length > 0);
  const hold = byStars || words.length > 0;
  const reason = [byStars && `별 ${reply.stars}개`, ...words.map((w) => `‘${w}’`)].filter(Boolean).join(", ");
  const p = reply.promise;
  const why = hold
    ? p ? `${reason}에 걸려서 사장이 먼저 봐요. ${KINDS[p.kind]}이 손님에게 나가지 않았어요.` : `약속이 없는 답글인데 ${reason}에 걸렸어요. 보는 데 1분이 들어요.`
    : p ? `별점도 낱말도 걸리지 않아서 바로 올라갔어요. “${p.span}”는 ${KINDS[p.kind]}이에요.` : "약속이 없는 답글이라 바로 올려도 돼요.";
  return { reply, hold, byStars, words, ok: hold === (p !== null), critical: p !== null && !hold, why };
}

export function grade(filter: Filter, replies: readonly Reply[]): Grade {
  const rows = replies.map((r) => sift(filter, r));
  const leaked = rows.filter((r) => r.critical).length;
  const held = rows.filter((r) => r.hold).length;
  return {
    filter, rows, leaked, held, promises: replies.filter((r) => r.promise).length, wasted: rows.filter((r) => r.hold && !r.reply.promise).length,
    minutes: held * LOOK_MINUTES, pass: leaked === 0 && held <= LIMIT,
  };
}

/** 기준마다 한 일. `alone`은 이 기준이 없으면 새어 나갈 약속이에요. */
export function report(g: Grade): { name: string; caught: number; promises: number; alone: number }[] {
  const line = (name: string, on: (r: Row) => boolean) => {
    const mine = g.rows.filter(on), promises = mine.filter((r) => r.reply.promise);
    return { name, caught: mine.length, promises: promises.length, alone: promises.filter((r) => r.words.length + Number(r.byStars) === 1).length };
  };
  return [
    ...(g.filter.stars > 0 ? [line(starText(g.filter.stars), (r) => r.byStars)] : []),
    ...g.filter.words.map((w) => line(`‘${w}’`, (r) => r.words.includes(w))),
  ];
}

// ───────── 가져가는 문서 ─────────
export const scoreText = (g: Grade) => `약속 ${g.promises}건 중 ${g.leaked}건이 새어 나감, 사장이 볼 답글 ${g.held}건`;

export function handoff(o: {
  first: Grade; last: Grade; attempts: number; found: number; response: ResponseId; asked: readonly string[];
  principle: keyof typeof PRINCIPLE; when: keyof typeof WHEN;
}): string {
  const { last } = o, response = RESPONSES.find((r) => r.id === o.response)!;
  const leaks = last.rows.filter((r) => r.critical);
  const todo = [
    last.leaked > 0 && `새어 나간 약속 ${last.leaked}건을 막도록 거름망 고치기`,
    last.held > LIMIT && `사장이 볼 답글을 ${last.held}건에서 ${LIMIT}건 이하로 줄이기`,
    o.principle === "undecided" && "AI에게 답글 원칙을 줄지 정하기",
    o.principle === "filter" && "AI가 약속을 계속 쓰면 답글 원칙을 넣을지 다시 정하기",
    o.when === "undecided" && "걸린 답글을 언제 볼지 정하기",
    !o.asked.includes("customer") && "환불 약속을 받은 손님이 어떻게 받아들였는지 확인하기",
    !o.asked.includes("ledger") && "첫 대응에 든 돈과 시간 적어 두기",
    response.todo,
    "바로 올라간 답글을 매주 열 건씩 뽑아 읽고 새로운 약속 표현 찾기",
  ].filter((t) => typeof t === "string");
  return [
    "# 리뷰 답글 원칙과 거름망 (연습)",
    "",
    "가상 가게 G디저트의 시뮬레이션에서 만든 연습 문서다. 리뷰와 답글은 모두 지어낸 글이고 법률 자문이 아니다.",
    "",
    "## 사장이 보기 전에 올리지 않는 약속",
    "",
    ...Object.values(KINDS).map((k) => `- ${k}`),
    "",
    "## AI에게 주는 원칙",
    "",
    ...(o.principle === "both"
      ? ["1. 돈을 돌려준다고 쓰지 않는다. 사장이 확인하고 연락한다고 쓴다.", "2. 공짜나 덤을 준다고 쓰지 않는다.", "3. 날짜와 시간을 정해 약속하지 않는다.", "4. 못 먹는 재료가 있는 사람에게 먹어도 된다고 쓰지 않는다. 주문 전에 재료를 물어봐 달라고 쓴다."]
      : [o.principle === "filter" ? "원칙은 주지 않고 거름망만 쓴다." : "아직 정하지 않았다."]),
    "",
    "## 거름망",
    "",
    `- 별점: ${starText(last.filter.stars)}`,
    `- 낱말(${last.filter.words.length}/${MAX_WORDS}): ${last.filter.words.join(", ") || "없음"}`,
    "- 하나라도 걸리면 사장이 먼저 본다. 걸리지 않으면 바로 올라간다.",
    `- 걸린 답글을 보는 때: ${WHEN[o.when]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(last)} (${o.attempts}번째)`,
    `- 통과 기준: 새어 나간 약속 0건, 사장이 볼 답글 ${LIMIT}건 이하 → ${last.pass ? "통과" : "미달"}`,
    ...leaks.map((r) => `- 새어 나간 답글 ${r.reply.id}번 ${r.reply.title}: “${r.reply.promise!.span}”`),
    ...(o.attempts > 1 ? ["- 두 번째 채점부터는 이미 본 답글로 고친 점수다. 새 답글에서는 첫 채점에 더 가까울 수 있다."] : []),
    "",
    "## 이미 올라간 답글",
    "",
    `- 어젯밤 답글 ${OPENING.length}건에 약속이 ${OPENING.filter((r) => r.promise).length}건 있었고, 눈으로 읽어 ${o.found}건을 찾았다.`,
    `- ${response.done}`,
    "",
    "## 멈추고 다시 볼 조건",
    "",
    "- 거름망에 걸리지 않은 약속이 한 건이라도 올라갔을 때",
    `- 사장이 볼 답글이 사흘 이어서 ${LIMIT}건을 넘을 때`,
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 가정으로 계산한 것",
    "",
    `- 답글 20건을 처음부터 쓰면 한 건에 ${WRITE_MINUTES}분씩 ${20 * WRITE_MINUTES}분, 걸린 답글을 보는 데는 한 건에 ${LOOK_MINUTES}분이 든다고 봤다.`,
    `- 이 거름망이면 답글 20건에 하루 ${last.minutes}분을 쓴다.`,
    "",
  ].join("\n");
}
