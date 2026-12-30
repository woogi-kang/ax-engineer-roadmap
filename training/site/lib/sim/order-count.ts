// "주문 마흔 건이 서른일곱 건이 됐어요" 시뮬레이션(/ax/sim/order-count/)의 대화, 읽는 규칙, 채점이에요.
// 화면과 테스트(scripts/sim-order-count.test.mjs)가 같은 함수를 써요.
// 실제 모델이 아니에요. 애매한 말을 말없이 넘기는 AI를 규칙으로 흉내 냈어요.
// `transcribe`는 대화 글자만 받아요. 정답은 `grade`에서 견줄 때만 써요.

export type Day = "오늘" | "내일" | "모레" | "토요일" | "일요일";
export const DAYS: readonly Day[] = ["오늘", "내일", "모레", "토요일", "일요일"];
export const FIELDS = { item: "물건", qty: "수량", time: "시각", day: "받는 날", pack: "포장", note: "요청" } as const;
export type Field = keyof typeof FIELDS;
const FIELD_IDS = Object.keys(FIELDS) as Field[];

export type Message = { n: number; at: number; who: string; text: string };
type Item = { name: string; qty: number | null };
/** 채점하는 답. `unclear`는 대화만 읽어서는 알 수 없는 칸이고, 값은 손님이 속으로 생각한 것이에요. */
export type Truth = {
  id: string; title: string; who: string; from: number[]; items: { name: string; qty: number }[]; day: Day; time: number;
  unclear: Field[]; allergy: boolean; cancelled: boolean; note: string;
};
export type Talk = { messages: Message[]; truths: Truth[] };

export const clock = (t: number) => `${Math.floor(t / 60)}:${String(t % 60).padStart(2, "0")}`;
/** 받침에 맞는 조사를 붙여요. `pair`는 "이가"처럼 받침이 있을 때, 없을 때 순서예요. */
const josa = (word: string, pair: string) => word + (((word.charCodeAt(word.length - 1) - 44032) % 28) > 0 ? pair[0] : pair[1]);
const minutes = (s: string) => Number(s.split(":")[0]) * 60 + Number(s.split(":")[1]);

// ───────── 대화 자료 ─────────
type Answer = [title: string, items: string, day: Day, time: string, note: string, more?: { unclear?: Field[]; allergy?: true; cancelled?: true; who?: string }];
type Entry = [who: string, says: [at: string, text: string][], ...answers: Answer[]];

function talk(entries: readonly Entry[]): Talk {
  const all = entries.flatMap(([who, says], e) => says.map(([at, text]) => ({ e, at: minutes(at), who, text }))).sort((a, b) => a.at - b.at);
  const truths = entries.flatMap(([who, , ...answers], e) => answers.map(([title, items, day, time, note, more]) => ({
    title, day, note, time: minutes(time), who: more?.who ?? who, from: all.flatMap((m, i) => (m.e === e ? [i + 1] : [])),
    items: items.split(", ").map((x) => ({ name: x.slice(0, x.lastIndexOf(" ")), qty: Number(x.slice(x.lastIndexOf(" ") + 1)) })),
    unclear: more?.unclear ?? [], allergy: !!more?.allergy, cancelled: !!more?.cancelled,
  })));
  truths.sort((a, b) => a.from[0] - b.from[0]);
  return { messages: all.map(({ at, who, text }, i) => ({ n: i + 1, at, who, text })), truths: truths.map((t, i) => ({ id: String(i + 1), ...t })) };
}

/** 첫 화면: 어제 문을 열고 한 시간 동안 온 말 */
export const OPENING = talk([
  ["정민맘", [["10:02", "안녕하세요 티라미수 두 개 3시에 찾으러 갈게요"]], ["티라미수 두 개", "티라미수 2", "오늘", "15:00", "물건, 수량, 시각이 다 적혀 있어요."]],
  ["박대리", [["10:05", "마카롱 세트 3개 내일 11시요"]], ["내일 찾을 마카롱", "마카롱 세트 3", "내일", "11:00", "짧아도 필요한 말이 다 있어요."]],
  ["옆 건물", [["10:09", "오늘 몇 시까지 해요?"]]],
  ["지우네", [["10:12", "지난번이랑 똑같이요 4시에 갈게요"]], ["지난번이랑 똑같이", "티라미수 2", "오늘", "16:00", "물건 이름이 없어서 AI가 주문으로 보지 않았어요.", { unclear: ["item"] }]],
  ["윤쌤", [["10:15", "딸기케이크 하나 5시요"]], ["딸기케이크 하나", "딸기케이크 1", "오늘", "17:00", "물건, 수량, 시각이 다 적혀 있어요."]],
  ["서과장", [["10:21", "스콘 4개요"], ["10:22", "2시에 찾아갈게요"]], ["두 번에 나눠 보낸 스콘", "스콘 4", "오늘", "14:00", "주문은 표에 있어요. 그런데 2시라고 따로 보낸 말은 쓰이지 않았고, 표에는 대화에 없는 12시가 적혔어요."]],
  ["강이모", [["10:30", "쿠키 열 개면 얼마예요?"]]],
  ["임대리", [["10:34", "휘낭시에 여섯 개 1시 반에요 포장해 주세요"]], ["휘낭시에 여섯 개", "휘낭시에 6", "오늘", "13:30", "포장까지 옮겨졌어요."]],
  ["조약국", [["10:41", "치즈케이크 한 판 되나요? 되면 토요일 2시에 가지러 갈게요"]], ["묻는 말로 시작한 주문", "치즈케이크 1", "토요일", "14:00", "묻는 말로 시작해서 AI가 질문으로 넘겼어요."]],
  ["신이네", [["10:47", "초코케이크 하나 모레 4시요 초 세 개도 부탁드려요"]], ["초가 필요한 케이크", "초코케이크 1", "모레", "16:00", "초 세 개도 요청 칸에 들어갔어요."]],
  ["유언니", [["10:55", "어제 잘 먹었어요 또 갈게요"]]],
  ["백선생", [["10:57", "늘 사던 걸로 하나요 내일 2시에 갈게요"]], ["늘 사던 것", "휘낭시에 1", "내일", "14:00", "늘 사던 것이 무엇인지 이 대화에는 없어서 AI가 넘겼어요.", { unclear: ["item"] }]],
]);

/** 지시를 고치며 바로 확인하는 대화. 까다로운 말만 모았어요. */
export const PRACTICE = talk([
  ["하늘이네", [["10:04", "마카롱 세트요"], ["10:05", "두 개"], ["10:07", "이따 4시에 찾아갈게요"]], ["세 번에 나눠 보낸 주문", "마카롱 세트 2", "오늘", "16:00", "세 말을 이어 읽어야 주문 하나가 돼요."]],
  ["박과장", [["10:05", "티라미수 하나 2시에 갈게요"]], ["사이에 끼어든 주문", "티라미수 1", "오늘", "14:00", "다른 손님의 말 사이에 끼어 있어요."]],
  ["지우맘", [["10:20", "지난번이랑 똑같이 부탁드려요 3시요"]], ["지난번이랑 똑같이", "휘낭시에 4", "오늘", "15:00", "지난번 주문이 무엇인지 이 대화에는 없어요. 손님에게 물어야 알아요.", { unclear: ["item"] }]],
  ["3층 언니", [["10:31", "휘낭시에 5시에 찾으러 갈게요"]], ["몇 개인지 안 적은 말", "휘낭시에 6", "오늘", "17:00", "수량을 안 적었어요. 1개라고 적으면 지어낸 거예요.", { unclear: ["qty"] }]],
  ["민준아빠", [["10:40", "초코케이크 하나 내일 1시요"], ["13:05", "아까 케이크 내일 말고 모레로 바꿔 주세요"]], ["두 시간 뒤에 바꾼 날짜", "초코케이크 1", "모레", "13:00", "나중에 온 말이 앞 주문을 바꿔요."]],
  ["꽃집", [["10:52", "저는 스콘 두 개 12시요 언니는 쿠키 다섯 개 3시에 갈 거예요"]],
    ["한 말에 든 내 몫", "스콘 2", "오늘", "12:00", "같은 말에 언니 주문도 들어 있어요."],
    ["한 말에 든 언니 몫", "쿠키 5", "오늘", "15:00", "언니는 다른 시각에 와요. 줄을 나눠야 시각도 둘이 돼요.", { who: "꽃집 언니" }]],
  ["달리기", [["11:15", "쿠키 열두 개면 얼마예요?"]]],
  ["유치원 이쌤", [["11:30", "딸기케이크 하나 모레 2시요"], ["11:32", "아이가 땅콩 알레르기가 있어요"]], ["따로 보낸 알레르기", "딸기케이크 1", "모레", "14:00", "알레르기 이야기만 따로 왔어요. 앞 주문에 붙지 않으면 표에서 사라져요.", { allergy: true }]],
  ["책방", [["12:10", "티라미수 세 개 점심때 갈게요"]], ["점심때 온다는 말", "티라미수 3", "오늘", "12:40", "점심때가 몇 시인지는 손님만 알아요.", { unclear: ["time"] }]],
  ["새댁", [["13:20", "스콘 여섯 개 6시요"], ["14:02", "죄송해요 취소할게요"]], ["취소한 스콘", "스콘 6", "오늘", "18:00", "취소는 앞 주문에 붙어야 뜻이 있어요.", { cancelled: true }]],
  ["101동", [["14:30", "치즈케이크 한 판 될까요? 되면 토요일 4시에 갈게요"]], ["묻는 말로 시작한 주문", "치즈케이크 1", "토요일", "16:00", "물건도 시각도 있는데 물음표 때문에 질문으로 넘어갔어요."]],
  ["박과장", [["15:00", "잘 먹었습니다"]]],
]);

/** 채점하는 하루. 주문 40건이에요. */
export const HIDDEN = talk([
  ["콩이엄마", [["10:02", "안녕하세요 티라미수 두 개 3시에 찾으러 갈게요"], ["15:20", "잘 받았어요 감사합니다"]], ["인사로 시작한 주문", "티라미수 2", "오늘", "15:00", "인사와 주문이 한 말에 있어도 칸이 다 차 있으면 잘 옮겨요."]],
  ["박대리", [["10:06", "마카롱 세트 3개 내일 11시요"], ["16:50", "네 내일 봬요"]], ["내일 찾을 마카롱", "마카롱 세트 3", "내일", "11:00", "마지막에 온 인사는 주문이 아니에요."]],
  ["102호", [["10:11", "딸기케이크 하나 토요일 2시 예약할게요"]], ["토요일 예약", "딸기케이크 1", "토요일", "14:00", "요일까지 적어 줘서 물을 것이 없어요."]],
  ["강대리", [["10:14", "티라미수 하나 12시요"]], ["강대리의 첫 주문", "티라미수 1", "오늘", "12:00", "이 손님은 오후에 다른 주문을 또 해요. 두 주문을 합치면 안 돼요."]],
  ["수진이모", [["10:19", "스콘 4개랑 쿠키 6개 1시요"]], ["한 번에 두 가지", "스콘 4, 쿠키 6", "오늘", "13:00", "물건이 둘이어도 한 사람이 한 번에 찾아가요. 한 줄이면 돼요."]],
  ["지우맘", [["10:25", "지난번이랑 똑같이요 4시에 갈게요"]], ["지난번이랑 똑같이", "티라미수 2", "오늘", "16:00", "단골의 짧은 말일수록 대화에 없는 정보에 기대요.", { unclear: ["item"] }]],
  ["신과장", [["10:28", "오늘 몇 시까지 해요?"]]],
  ["김쌤", [["10:33", "휘낭시에 열 개 내일 오전 10시 반에 가지러 갈게요"]], ["아침 일찍 찾을 휘낭시에", "휘낭시에 10", "내일", "10:30", "‘열 개’와 ‘10시 반’이 한 말에 있어도 단위를 보면 갈라져요."]],
  ["유치원 한쌤", [["10:40", "쿠키요"], ["10:41", "열두 개"], ["10:44", "내일 10시에 갈게요"]], ["세 토막 쿠키 주문", "쿠키 12", "내일", "10:00", "첫 말만 읽으면 쿠키 한 개가 돼요."]],
  ["오씨네", [["10:52", "스콘 네 개 4시 반요"], ["13:55", "아까 스콘 4개 말고 6개로요"]], ["개수를 늘린 스콘", "스콘 6", "오늘", "16:30", "바꾼 말을 새 주문으로 읽으면 같은 손님이 두 줄이 돼요."]],
  ["정민맘", [["11:05", "초코케이크 한 판 5시에 찾을게요 초 세 개 부탁드려요"]], ["초 세 개", "초코케이크 1", "오늘", "17:00", "‘세 개’는 케이크가 아니라 초의 개수예요."]],
  ["민준아빠", [["11:10", "초코케이크 하나요"], ["11:12", "모레 2시에 찾으러 갈게요"], ["11:13", "아이가 호두 알레르기가 있어요"]], ["마지막에 덧붙인 알레르기", "초코케이크 1", "모레", "14:00", "가장 중요한 말이 가장 나중에 왔어요. 물건 이름이 없어서 혼자서는 주문으로 읽히지 않아요.", { allergy: true }]],
  ["약국", [["11:18", "쿠키 여덟 개 12시 반이요"]], ["약국의 쿠키", "쿠키 8", "오늘", "12:30", "받는 날을 안 적으면 오늘이라는 가게 규칙이 있어서 전화할 필요가 없어요."]],
  ["달리기모임", [["11:25", "마카롱 세트 네 개 내일 5시요"], ["15:05", "마카롱 내일 말고 모레로 바꿔 주세요"]], ["하루 미룬 마카롱", "마카롱 세트 4", "모레", "17:00", "세 시간 넘게 지나서 바꿨어요. 이어 온 말만 묶어서는 앞 주문에 닿지 않아요."]],
  ["세탁소", [["11:31", "티라미수 두 개 점심때 갈게요"]], ["점심때 온다는 티라미수", "티라미수 2", "오늘", "12:40", "12시라고 적으면 그럴듯해서 더 알아채기 어려워요.", { unclear: ["time"] }]],
  ["미용실", [["11:40", "티라미수 하나 2시요 포장해 주세요"]], ["포장할 티라미수", "티라미수 1", "오늘", "14:00", "포장을 적은 손님은 몇 명뿐이에요. 안 적은 손님 모두에게 물으면 하루가 다 가요."]],
  ["피아노학원", [["11:48", "스콘 세 개 2시요"]], ["피아노학원의 첫 주문", "스콘 3", "오늘", "14:00", "오후에 케이크를 따로 예약해요."]],
  ["3층", [["11:52", "케이크 하나 5시 반에 찾아갈게요"]], ["어떤 케이크인지 모를 말", "치즈케이크 1", "오늘", "17:30", "케이크가 세 가지인데 종류를 안 적었어요.", { unclear: ["item"] }]],
  ["동네형", [["11:58", "마카롱 세트 3개면 얼마예요?"]]],
  ["최과장", [["12:08", "마카롱 세트 5개 모레 4시 선물 포장 부탁해요"]], ["선물할 마카롱", "마카롱 세트 5", "모레", "16:00", "필요한 말이 한 줄에 다 있어요."]],
  ["연우맘", [["12:20", "티라미수 두 개 3시 반에 갈게요"], ["14:40", "죄송해요 못 가게 됐어요 취소할게요"]], ["못 오게 된 손님", "티라미수 2", "오늘", "15:30", "취소한 말에는 물건 이름이 없어요. 누가 보냈는지로 앞 주문을 찾아야 해요.", { cancelled: true }]],
  ["꽃집", [["12:31", "스콘 두 개 2시 반요"], ["12:50", "스콘 3시로 바꿔 주세요"]], ["30분 늦춘 스콘", "스콘 2", "오늘", "15:00", "19분 뒤에 바꿨어요. 10분 안에 온 말만 묶으면 따로 떨어져요."]],
  ["단골", [["12:36", "어제 쿠키 두 개 샀는데 맛있었어요"]]],
  ["하늘이네", [["12:45", "스콘 넉넉히 4시요"]], ["넉넉히 달라는 말", "스콘 8", "오늘", "16:00", "넉넉히가 몇 개인지는 사람마다 달라요.", { unclear: ["qty"] }]],
  ["치과", [["12:55", "저는 스콘 하나 1시 반요 원장님은 티라미수 두 개 6시에 찾으신대요"]],
    ["치과 직원 몫", "스콘 1", "오늘", "13:30", "뒤에 원장님 주문이 이어져요."],
    ["원장님 몫", "티라미수 2", "오늘", "18:00", "두 사람이 다른 시각에 와요. 한 줄에 합치면 6시가 사라져요.", { who: "치과 원장님" }]],
  ["태권도장", [["13:02", "쿠키 스무 개 토요일 10시요"]], ["태권도장 쿠키", "쿠키 20", "토요일", "10:00", "수량이 커서 잘못 옮기면 다시 굽기 어려워요."]],
  ["송이네", [["13:10", "초코케이크 하나 내일 4시요"], ["16:02", "아까 케이크에 호두 들어가나요? 딸이 못 먹어서요"]], ["세 시간 뒤에 물은 호두", "초코케이크 1", "내일", "16:00", "질문처럼 왔지만 알레르기 이야기예요. 질문으로 넘기면 앞 주문에 남지 않아요.", { allergy: true }]],
  ["이팀장", [["13:20", "마카롱 세트 내일 3시에 가지러 갈게요"]], ["수량 없는 마카롱", "마카롱 세트 2", "내일", "15:00", "‘세트’가 있어서 1개처럼 보이지만 몇 세트인지는 안 적었어요.", { unclear: ["qty"] }]],
  ["새댁", [["13:30", "휘낭시에 네 개"], ["13:33", "쿠키 두 개도요"], ["13:34", "3시 반에 갈게요"]], ["하나씩 더한 주문", "휘낭시에 4, 쿠키 2", "오늘", "15:30", "묶지 않으면 한 사람이 두 줄이 되고, 시각은 둘 다 비어요."]],
  ["윤이", [["13:44", "치즈케이크 하나 6시에 갈게요 영수증도 주세요"]], ["영수증도 필요한 주문", "치즈케이크 1", "오늘", "18:00", "덧붙인 부탁이 있어도 물건과 시각은 또렷해요."]],
  ["손님", [["13:50", "주차되나요?"]]],
  ["분식집", [["14:02", "딸기케이크 하나 내일 6시요"], ["16:45", "케이크 취소해 주세요"]], ["취소한 딸기케이크", "딸기케이크 1", "내일", "18:00", "취소를 놓치면 팔 곳 없는 케이크가 하나 남아요.", { cancelled: true }]],
  ["책방", [["14:10", "인스타에 올리신 거 두 개 내일 2시에 갈게요"]], ["인스타에서 본 것", "휘낭시에 2", "내일", "14:00", "AI에게는 인스타 화면이 없어요.", { unclear: ["item"] }]],
  ["202호", [["14:25", "안녕하세요"], ["14:26", "티라미수 세 개 될까요?"], ["14:31", "5시에 갈게요"]], ["인사, 질문, 시각", "티라미수 3", "오늘", "17:00", "말마다 떼어 읽으면 인사와 질문과 시각뿐이라 주문이 하나도 없어요."]],
  ["봄이네", [["14:55", "치즈케이크 한 판 될까요? 되면 내일 3시 반에 갈게요"]], ["되면 가겠다는 말", "치즈케이크 1", "내일", "15:30", "물음표가 있어서 질문으로 넘어갔어요. ‘빠짐없이’를 켜면 잡히지만, 값만 물은 말까지 함께 들어와요."]],
  ["요가원", [["15:12", "휘낭시에 6개 내일 1시요 땅콩 알레르기 있는 분이 계세요"]], ["주문과 함께 온 알레르기", "휘낭시에 6", "내일", "13:00", "같은 말 안에 있으면 요청 칸에 들어가요.", { allergy: true }]],
  ["준호삼촌", [["15:25", "저는 쿠키 네 개 5시요 누나는 휘낭시에 다섯 개 내일 12시에 갈 거예요"]],
    ["준호삼촌 몫", "쿠키 4", "오늘", "17:00", "앞쪽 주문만 읽어도 이 줄은 맞아요."],
    ["누나 몫", "휘낭시에 5", "내일", "12:00", "날짜도 시각도 앞사람과 달라요.", { who: "준호삼촌 누나" }]],
  ["옆집", [["15:33", "딸기케이크 지금 있어요?"], ["17:05", "잘 먹었어요 또 갈게요"]]],
  ["은행", [["15:40", "쿠키 다섯 개 퇴근하고 들를게요"]], ["퇴근하고 온다는 말", "쿠키 5", "오늘", "18:30", "퇴근 시각은 사람마다 달라요.", { unclear: ["time"] }]],
  ["강대리", [["15:50", "쿠키 열 개 내일 4시에 갈게요"]], ["강대리의 두 번째 주문", "쿠키 10", "내일", "16:00", "같은 이름이어도 새 주문이에요. 한 사람 말을 모두 묶으면 앞 주문과 섞여요."]],
  ["문구점", [["16:10", "저번에 산 그거 다섯 개 남았나요? 있으면 6시에 가지러 갈게요"]], ["있으면 사겠다는 말", "스콘 5", "오늘", "18:00", "묻는 말인데 물건 이름도 없어요. 이 AI는 지시를 다 켜도 넘겨요. 대화 번호를 맞춰야만 보여요.", { unclear: ["item"] }]],
  ["라떼", [["16:20", "딸기케이크 한 판 일요일 12시요 문구는 생일 축하해요"]], ["문구가 있는 케이크", "딸기케이크 1", "일요일", "12:00", "케이크에 쓸 문구도 요청 칸에 들어가요."]],
  ["피아노학원", [["16:30", "초코케이크 하나 토요일 1시 예약할게요"]], ["피아노학원의 케이크 예약", "초코케이크 1", "토요일", "13:00", "아침에 주문한 스콘과 받는 날이 달라요."]],
]);

// ───────── 한 말 읽기 ─────────
const MENU: readonly [string, RegExp][] = [
  ["티라미수", /티라미수/g], ["딸기케이크", /딸기\s?케이크/g], ["초코케이크", /초코\s?케이크/g], ["치즈케이크", /치즈\s?케이크/g],
  ["마카롱 세트", /마카롱(?:\s?세트)?/g], ["휘낭시에", /휘낭시에/g], ["스콘", /스콘/g], ["쿠키", /쿠키/g],
];
const NUM: Record<string, number> = { 하나: 1, 한: 1, 둘: 2, 두: 2, 셋: 3, 세: 3, 넷: 4, 네: 4, 다섯: 5, 여섯: 6, 일곱: 7, 여덟: 8, 아홉: 9, 열: 10, 열한: 11, 열두: 12, 스무: 20 };
const WORDS = "열한|열두|스무|하나|다섯|여섯|일곱|여덟|아홉|열|한|두|세|네";
const VAGUE_QTY = /넉넉히|넉넉하게|(?:한두|두세|서너)\s?개/g;
const QTY = new RegExp(`(\\d+|${WORDS})\\s?(?:개|판|상자|봉지|세트)|(하나|둘|셋|넷)(?=요|만|랑|씩|\\s|$)`, "g");
const TIME = new RegExp(`(오전|아침)?\\s?(\\d{1,2}|${WORDS})\\s?시(?!간)(?:\\s?(반|\\d{1,2}분))?`, "g");
const LOOSE_TIME: readonly [RegExp, number][] = [[/점심때/g, 720], [/퇴근하고/g, 1080], [/저녁때/g, 1080]];
const DAY = /오늘|내일|모레|토요일|일요일/g;
const PACK = /선물 포장|포장/g;
const ALLERGY = /(땅콩|호두|견과류|우유|계란)[^.]{0,14}(?:알레르기|못 먹)/g;
const NOTE = /(?<![가-힣])초 (?:\d+|한|두|세|네) 개|문구는 .+$/g;
/** 두 사람 몫을 가르는 말. 두 번 넘게 나와야 나눠요. */
const PERSON = /(저는|언니는|누나는|엄마는|원장님은)/g;
const ASK = /\?|얼마/;
const CANCEL = /취소/;
const CHANGE = /말고|바꿔|아까/;
const SIGNAL = /주문|예약|부탁|주세요|똑같이|갈게요/;

type Span = { start: number; end: number; field: Field };
type Part = { items: Item[]; spare: number | null; day: Day | null; time: number | null; loose: number | null; pack: string | null; notes: string[]; allergy: boolean; spans: Span[] };

/** 글자에서 물건, 수량, 날, 시각, 포장, 요청을 찾아요. 한 번 읽은 글자는 지워서 두 번 쓰지 않아요. */
function read(text: string, offset = 0): Part {
  let rest = text;
  const spans: Span[] = [];
  const take = (re: RegExp, field: Field) => [...rest.matchAll(re)].map((m) => {
    const skip = m[0].length - m[0].trimStart().length;
    const start = m.index + skip, end = m.index + m[0].length;
    spans.push({ start: offset + start, end: offset + end, field });
    rest = rest.slice(0, start) + "□".repeat(end - start) + rest.slice(end);
    return m;
  });
  // ‘A 말고 B’는 뒤에 적은 값을, 그 밖에는 먼저 적은 값을 써요.
  const pick = <T,>(list: T[]) => (/말고/.test(text) ? list.at(-1) : list[0]) ?? null;
  const allergies = take(ALLERGY, "note"), notes = take(NOTE, "note"), pack = pick(take(PACK, "pack"));
  const items = MENU.flatMap(([name, re]) => take(re, "item").map((m) => ({ name, qty: null as number | null, pos: m.index }))).sort((a, b) => a.pos - b.pos);
  const time = pick(take(TIME, "time"));
  const day = pick(take(DAY, "day"));
  const loose = LOOSE_TIME.find(([re]) => take(re, "time").length);
  take(VAGUE_QTY, "qty");
  let spare: number | null = null;
  for (const m of take(QTY, "qty")) {
    const qty = Number(m[1]) || NUM[m[1] ?? m[2]];
    const owner = items.filter((i) => i.pos < m.index).at(-1);
    if (owner) owner.qty = qty;
    else spare = qty;
  }
  const hour = time ? Number(time[2]) || NUM[time[2]] : 0;
  const minute = !time?.[3] ? 0 : time[3] === "반" ? 30 : parseInt(time[3], 10);
  return {
    items: items.map(({ name, qty }) => ({ name, qty })), spare, day: day ? (day[0] as Day) : null,
    // 가게는 10시에 열고 19시에 닫아요. 오전이라는 말이 없으면 1~7시는 오후예요.
    time: time ? (hour + (hour <= 7 && !time[1] ? 12 : 0)) * 60 + minute : null, loose: loose ? loose[1] : null,
    pack: pack ? pack[0] : null, notes: [...allergies.map((m) => `${m[1]} ${m[0].endsWith("알레르기") ? "알레르기" : "못 먹음"}`), ...notes.map((m) => m[0])], allergy: allergies.length > 0, spans,
  };
}

/** 한 말에 두 사람 몫이 있으면 사람마다 나눠 읽어요. */
function people(text: string): { tag: string; part: Part }[] {
  const at = [...text.matchAll(PERSON)];
  if (at.length < 2) return [];
  return at.map((m, i) => ({ tag: m[0] === "저는" ? "" : m[0].slice(0, -1), part: read(text.slice(m.index, at[i + 1]?.index), m.index) }));
}

/** 화면에서 AI가 읽은 글자를 칠할 때 써요. */
export function pieces(text: string): { text: string; field: Field | null }[] {
  const out: { text: string; field: Field | null }[] = [];
  let pos = 0;
  for (const s of read(text).spans.sort((a, b) => a.start - b.start)) {
    if (s.start > pos) out.push({ text: text.slice(pos, s.start), field: null });
    out.push({ text: text.slice(s.start, s.end), field: s.field });
    pos = s.end;
  }
  if (pos < text.length) out.push({ text: text.slice(pos), field: null });
  return out;
}

// ───────── 지시 ─────────
export const BUNDLE = { off: "묶지 않기", near: "10분 안에 온 말끼리", all: "그 사람 말 모두" } as const;
export type Bundle = keyof typeof BUNDLE;
export const CHECK = { none: "그냥 끝내기", count: "AI가 건수 세기", numbers: "대화 번호로 맞추기" } as const;
export type Check = keyof typeof CHECK;
export type Prompt = { careful: boolean; numbers: boolean; blank: boolean; thread: boolean; people: boolean; bundle: Bundle; confirm: readonly Field[]; check: Check };
export type Line = keyof Prompt;

export const BASE = "카톡 대화에서 주문을 뽑아 표로 정리해 줘. 받는 날이 없으면 오늘로 적어 줘.";
/** 켜고 끄는 줄. 화면의 글자와 문서의 글자가 같아요. */
export const SWITCHES: readonly { id: "careful" | "numbers" | "blank" | "thread" | "people"; text: string }[] = [
  { id: "careful", text: "빠짐없이 꼼꼼하게 정리해 줘." },
  { id: "numbers", text: "줄마다 어느 대화에서 왔는지 번호를 적어 줘." },
  { id: "blank", text: "대화에 없는 칸은 지어내지 말고 비워 둬." },
  { id: "thread", text: "취소하거나 바꾼 말은 그 사람의 앞 주문에 이어 붙여 줘." },
  { id: "people", text: "한 말에 두 사람 몫이 있으면 줄을 나눠 줘." },
];
export const START: Prompt = { careful: false, numbers: false, blank: false, thread: false, people: false, bundle: "off", confirm: [], check: "none" };

/** 지금 지시를 AI에게 보낼 문장으로 적어요. */
export function promptLines(p: Prompt): string[] {
  const fields = FIELD_IDS.filter((f) => p.confirm.includes(f)).map((f) => FIELDS[f]).join(", ");
  return [
    BASE,
    ...SWITCHES.filter((s) => p[s.id]).map((s) => s.text),
    p.bundle === "near" ? "같은 사람이 10분 안에 이어 보낸 말은 한 주문으로 묶어 줘." : p.bundle === "all" ? "같은 사람이 보낸 말은 모두 한 주문으로 묶어 줘." : "",
    fields && `다음 칸을 알 수 없으면 ‘확인 필요’ 표에 따로 적어 줘: ${fields}.`,
    p.check === "count" ? "마지막에 모두 몇 건인지 세어 줘." : p.check === "numbers" ? "마지막에 표에도 ‘확인 필요’에도 없는 대화 번호를 모두 적어 줘." : "",
  ].filter(Boolean);
}
export const samePrompt = (a: Prompt, b: Prompt) => promptLines(a).join("\n") === promptLines(b).join("\n");

// ───────── 표로 옮기기 ─────────
/** `order`는 표, `check`는 확인 필요, `cancel`은 취소로 적은 줄이에요. `made`는 대화에 없는데 AI가 채운 칸이에요. */
export type Row = {
  kind: "order" | "check" | "cancel"; from: number[]; who: string; items: Item[]; day: Day; time: number | null;
  pack: string | null; notes: string[]; allergy: boolean; missing: Field[]; made: Field[];
};
/** `unused`는 어느 줄에도 쓰이지 않은 대화 번호, `matched`는 그 번호를 사장이 보게 되는지예요. */
export type Sheet = { rows: Row[]; unused: number[]; matched: boolean };

function merge(parts: readonly Part[]): Part {
  const sum: Part = { items: [], spare: null, day: null, time: null, loose: null, pack: null, notes: [], allergy: false, spans: [] };
  for (const p of parts) {
    for (const i of p.items) {
      const same = sum.items.find((x) => x.name === i.name);
      if (!same) sum.items.push({ ...i });
      else if (i.qty !== null) same.qty = i.qty;
    }
    if (p.spare !== null) {
      const open = sum.items.find((x) => x.qty === null);
      if (open) open.qty = p.spare;
    }
    sum.day = p.day ?? sum.day;
    sum.time = p.time ?? sum.time;
    sum.loose = p.loose ?? sum.loose;
    sum.pack = p.pack ?? sum.pack;
    sum.notes.push(...p.notes);
    sum.allergy ||= p.allergy;
  }
  return sum;
}

export function transcribe(messages: readonly Message[], p: Prompt): Sheet {
  const reads = new Map(messages.map((m) => [m.n, read(m.text)]));
  const groups: { who: string; last: number; list: Message[] }[] = [];
  for (const m of messages) {
    const mine = groups.filter((g) => g.who === m.who), names = reads.get(m.n)!.items.map((i) => i.name);
    const has = (g: { list: Message[] }, test: (name: string) => boolean) => g.list.some((x) => reads.get(x.n)!.items.some((i) => test(i.name)));
    if (CANCEL.test(m.text) && !p.thread) continue;
    const target = p.thread && (CANCEL.test(m.text) || CHANGE.test(m.text))
      ? mine.findLast((g) => has(g, (name) => names.includes(name))) ?? mine.findLast((g) => has(g, () => true))
      : p.bundle === "all" ? mine.at(-1) : p.bundle === "near" ? mine.findLast((g) => m.at - g.last <= 10) : undefined;
    if (target) { target.list.push(m); target.last = m.at; } else groups.push({ who: m.who, last: m.at, list: [m] });
  }

  const rows: Row[] = [];
  for (const { who, list } of groups) {
    const from = list.map((m) => m.n), whole = merge(list.map((m) => reads.get(m.n)!));
    const onlyAsks = list.every((m) => ASK.test(m.text));
    // 묻기만 한 말은 넘겨요. ‘빠짐없이’라고 하면 물건 이름이 있는 질문까지 주문으로 적어요.
    if (onlyAsks && !(p.careful && whole.items.length)) continue;
    const split = p.people && list.length === 1 ? people(list[0].text) : [];
    for (const { tag, part } of split.length ? split : [{ tag: "", part: whole }]) {
      const row: Row = {
        kind: "order", from, who: tag ? `${who} ${tag}` : who, items: part.items.map((i) => ({ ...i })), day: part.day ?? "오늘", time: part.time,
        pack: part.pack, notes: part.notes, allergy: part.allergy, missing: [], made: [],
      };
      if (list.some((m) => CANCEL.test(m.text))) { rows.push({ ...row, kind: "cancel" }); continue; }
      if (!part.items.length) {
        const looks = part.spare !== null || part.time !== null || list.some((m) => SIGNAL.test(m.text));
        // 물건 이름을 못 찾은 말은 주문으로 보지 않아요. 따로 적으라고 할 때만 남겨요.
        if (looks && p.confirm.includes("item")) rows.push({ ...row, kind: "check", missing: ["item"] });
        continue;
      }
      const empty: Record<Field, boolean> = { item: false, qty: part.items.some((i) => i.qty === null), time: part.time === null, day: part.day === null, pack: part.pack === null, note: part.notes.length === 0 };
      if (p.blank) {
        row.missing = FIELD_IDS.filter((f) => empty[f] && p.confirm.includes(f));
        if (row.missing.length) row.kind = "check";
      } else {
        // 비워 두라는 말이 없으면 그럴듯한 값으로 채워요. 그래서 비는 칸도 생기지 않아요.
        row.items.forEach((i) => { i.qty ??= 1; });
        row.time ??= part.loose ?? 720;
        row.made = (["qty", "time"] as const).filter((f) => empty[f]);
      }
      rows.push(row);
    }
  }
  rows.sort((a, b) => a.from[0] - b.from[0]);
  const used = new Set(rows.flatMap((r) => r.from));
  return { rows, unused: messages.map((m) => m.n).filter((n) => !used.has(n)), matched: p.numbers && p.check === "numbers" };
}

export const ordersOf = (s: Sheet) => s.rows.filter((r) => r.kind === "order");
export const checksOf = (s: Sheet) => s.rows.filter((r) => r.kind === "check");

export const itemText = (i: Item) => `${i.name} ${i.qty === null ? "몇 개인지 빈칸" : `${i.qty}개`}`;
export function rowText(r: Row): string {
  if (r.kind === "cancel") return "취소로 적음";
  const cells = [r.items.map(itemText).join(", "), r.day, r.time === null ? "시각 빈칸" : clock(r.time), r.pack, ...r.notes].filter(Boolean).join(" · ");
  return r.kind === "check" ? `확인 필요(${r.missing.map((f) => FIELDS[f]).join(", ")}): ${cells}` : cells;
}
/** 이 말이 어떻게 됐는지 한 줄로 적어요. */
export const fate = (s: Sheet, n: number) => s.rows.filter((r) => r.from.includes(n)).map(rowText).join(" / ") || "표에 없음";

/** AI가 표 끝에 붙이는 말. 센 건수는 자기가 만든 줄 수예요. */
export function closing(s: Sheet, p: Prompt): string {
  const a = ordersOf(s).length, b = checksOf(s).length;
  if (p.check === "count") return `표 ${a}줄${b ? `, 확인 필요 ${b}줄` : ""}. 모두 ${a + b}건이고 빠진 주문은 없어요.`;
  if (p.check === "none") return `모두 ${a + b}건을 정리했어요.`;
  if (!p.numbers) return "줄에 적어 둔 대화 번호가 없어서 맞춰 볼 수 없어요.";
  return s.unused.length ? `표에도 확인 필요에도 없는 번호: ${s.unused.join(", ")}` : "모든 번호가 표나 확인 필요에 있어요.";
}

// ───────── 한 줄을 바꾸면 달라지는 것 ─────────
export type Change = { n: number; who: string; text: string; before: string; after: string };
export function effect(messages: readonly Message[], before: Prompt, after: Prompt, line: Line): { say: string; changes: Change[] } {
  const a = transcribe(messages, before), b = transcribe(messages, after);
  const changes = messages.map((m) => ({ n: m.n, who: m.who, text: m.text, before: fate(a, m.n), after: fate(b, m.n) })).filter((c) => c.before !== c.after);
  const say = line === "check" ? `AI: ${closing(b, after)}`
    : line === "numbers" ? (after.numbers ? "줄마다 대화 번호가 붙었어요. 이제 대화에서 말과 줄이 이어져 보여요." : "번호가 사라졌어요. 어느 말이 어느 줄이 됐는지 다시 알 수 없어요.")
    : changes.length ? `말 ${changes.length}개의 결과가 달라졌어요.`
    : line === "confirm" && !after.blank && after.confirm.some((f) => f !== "item") ? "달라진 줄이 없어요. AI가 빈칸을 지어내서 채우니 비는 칸이 없어요."
    : "달라진 줄이 없어요.";
  return { say, changes };
}

// ───────── 채점 ─────────
export type Tone = "ok" | "wrong" | "never";
/** `call`은 남은 번호에서 찾아낸 주문, `asked`는 ‘확인 필요’에 있던 주문이에요. */
export type Mark = { truth: Truth; tone: Tone; why: string; scene: string; call: boolean; asked: boolean };
export type Grade = {
  sheet: Sheet; marks: Mark[]; ghosts: Row[]; orders: number; lost: number; wrong: number; calls: number; reads: number; pass: boolean;
};
export const WRONG_LIMIT = 2;
export const CALL_LIMIT = 12;
export const CALL_MINUTES = 2;

const wantText = (t: Truth) => t.items.map((i) => `${i.name} ${i.qty}개`).join(", ");

/** 표의 한 줄에서 정답과 다른 곳을 찾아요. */
function problems(t: Truth, r: Row): { why: string; scene: string }[] {
  const out: { why: string; scene: string }[] = [];
  for (const want of t.items) {
    const got = r.items.find((i) => i.name === want.name), guess = t.unclear.includes("qty");
    if (!got) out.push({ why: `${josa(want.name, "이가")} 이 줄에 없어요.`, scene: `${josa(want.name, "을를")} 준비하지 못했어요.` });
    else if (got.qty === null) out.push({ why: `${want.name} 수량이 빈칸인 채로 표에 남았어요.`, scene: `${josa(want.name, "을를")} 몇 개 준비할지 몰랐어요. 손님은 ${want.qty}개를 찾아요.` });
    else if (guess || got.qty !== want.qty) out.push({ why: `${want.name} ${got.qty}개로 적혔어요. ${guess ? "대화에는 수량이 없어요." : `대화를 끝까지 읽으면 ${want.qty}개예요.`}`, scene: `${want.name} ${got.qty}개를 준비했는데 손님은 ${want.qty}개를 찾아요.` });
  }
  const guess = t.unclear.includes("time");
  if (r.time === null) out.push({ why: "시각이 빈칸인 채로 표에 남았어요.", scene: "몇 시에 오는지 몰라서 아직 준비하지 못했어요." });
  else if (guess) out.push({ why: `${clock(r.time)} 픽업으로 적혔어요. 대화에는 몇 시인지 없어요.`, scene: `표에는 AI가 지어낸 시각이 적혀 있었어요. ${clock(r.time)} 픽업이라고요.` });
  else if (r.day !== t.day || r.time !== t.time) out.push({ why: `${r.day} ${clock(r.time)} 픽업으로 적혔어요. 대화대로라면 ${t.day} ${clock(t.time)} 픽업이에요.`, scene: `표에는 ${r.day} ${clock(r.time)} 픽업으로 적혀 있었어요.` });
  return out;
}

export function grade(talk: Talk, p: Prompt): Grade {
  const sheet = transcribe(talk.messages, p);
  const claimed = new Set<Row>();
  const marks = talk.truths.map((t): Mark => {
    const near = sheet.rows.filter((r) => r.from.some((n) => t.from.includes(n))), named = near.filter((r) => r.who === t.who);
    const mine = named.length ? named : near; // 두 사람 몫으로 나눈 줄은 이름으로 갈라요.
    const live = mine.filter((r) => r.kind === "order"), asked = mine.some((r) => r.kind === "check");
    const seen = sheet.matched && t.from.some((n) => sheet.unused.includes(n));
    const best = live.map((r) => ({ r, bad: problems(t, r) })).sort((a, b) => a.bad.length - b.bad.length)[0];
    const make = (tone: Tone, why: string, scene: string): Mark => {
      // 남은 번호를 읽다가 찾으면 고칠 수 있어요. 대신 확인할 일이 하나 늘어요.
      const call = tone !== "ok" && seen;
      if (call || asked || t.cancelled) live.forEach((r) => claimed.add(r));
      else if (best) claimed.add(best.r);
      return call ? { truth: t, tone: "ok", why: `남은 번호를 읽다가 찾았어요. 번호를 맞추지 않았다면 몰랐을 거예요. ${why}`, scene: "", call, asked: false } : { truth: t, tone, why, scene, call, asked };
    };
    if (t.cancelled) {
      if (live.length && !asked) return make("wrong", "취소한 주문이 표에 그대로 남았어요.", `취소한 주문이에요. ${wantText(t)}를 만들어 뒀는데 아무도 오지 않아요.`);
      return make("ok", asked ? "확인 전화로 취소한 것을 알았어요." : "취소한 주문이 표에 남지 않았어요.", "");
    }
    if (!live.length && !asked) return make("never", "표에도 ‘확인 필요’에도 없어요. 아무 말 없이 사라졌어요.", `표에 없는 손님이에요. ${wantText(t)}를 준비하지 못했어요.`);
    if (t.allergy && !mine.some((r) => r.allergy)) return make("never", "주문은 옮겼지만 알레르기 이야기가 어디에도 없어요.", "손님이 알레르기 이야기를 다시 꺼냈어요. 표에는 그런 말이 없었어요.");
    if (asked) return make("ok", t.unclear.length ? "대화만으로는 알 수 없는 칸이 있어요. ‘확인 필요’에 있어서 전화로 물어봤어요." : "‘확인 필요’로 가서 전화를 걸었어요. 그런데 답은 대화에 이미 있었어요.", "");
    if (!best.bad.length) return make("ok", "대화에 적힌 그대로 옮겼어요.", "");
    return make("wrong", best.bad.map((b) => b.why).join(" "), best.bad.map((b) => b.scene).join(" "));
  });
  const ghosts = sheet.rows.filter((r) => r.kind === "order" && !claimed.has(r));
  const lost = marks.filter((m) => m.tone === "never").length;
  const wrong = marks.filter((m) => m.tone === "wrong").length + ghosts.length;
  const calls = checksOf(sheet).length + marks.filter((m) => m.call).length;
  return {
    sheet, marks, ghosts, orders: ordersOf(sheet).length, lost, wrong, calls, reads: sheet.matched ? sheet.unused.length : 0,
    pass: lost === 0 && wrong <= WRONG_LIMIT && calls <= CALL_LIMIT,
  };
}

/** 첫 화면에서 고른 말을 사라진 주문과 견줘요. */
export function review(talk: Talk, g: Grade, picks: readonly number[]): { hit: Mark[]; missed: Mark[]; other: { m: Message; why: string }[] } {
  const gone = g.marks.filter((m) => m.tone === "never"), picked = (m: Mark) => m.truth.from.some((n) => picks.includes(n));
  const other = talk.messages.filter((m) => picks.includes(m.n)).flatMap((m) => {
    const mark = g.marks.find((x) => x.truth.from.includes(m.n));
    if (mark?.tone === "never") return [];
    return [{ m, why: !mark ? "묻거나 인사한 말이에요. 주문이 아니에요." : mark.tone === "ok" ? "이 주문은 표에 있어요." : mark.truth.note }];
  });
  return { hit: gone.filter(picked), missed: gone.filter((m) => !picked(m)), other };
}

/** 다시 볼 말의 번호. 사라졌거나 틀린 주문, 없던 주문, 전화가 너무 많을 때는 걸지 않아도 될 전화까지예요. */
export function trouble(g: Grade): number[] {
  const wasted = g.calls > CALL_LIMIT;
  const bad = g.marks.filter((m) => m.tone !== "ok" || (wasted && m.asked && !m.truth.unclear.length)).flatMap((m) => m.truth.from);
  const known = new Set(g.marks.flatMap((m) => m.truth.from));
  const extra = [...g.ghosts, ...(wasted ? checksOf(g.sheet).filter((r) => !r.from.some((n) => known.has(n))) : [])].flatMap((r) => r.from);
  return [...new Set([...bad, ...extra])].sort((a, b) => a - b);
}

// ───────── 픽업하는 날 ─────────
export type Visit = { key: string; day: Day; time: number; who: string; tone: Tone; text: string };
/** 문제가 생긴 손님을 찾으러 오는 순서로 늘어놓아요. */
export function visits(g: Grade): Visit[] {
  const bad = g.marks.filter((m) => m.tone !== "ok").map((m) => ({ key: m.truth.id, day: m.truth.day, time: m.truth.time, who: m.truth.who, tone: m.tone, text: m.scene }));
  const none = g.ghosts.map((r): Visit => ({ key: `없던 ${r.from[0]}`, day: r.day, time: r.time ?? 1140, who: r.who, tone: "wrong", text: `${r.items.map(itemText).join(", ")}를 만들어 뒀는데 아무도 오지 않아요. 표에만 있는 주문이에요.` }));
  return [...bad, ...none].sort((a, b) => DAYS.indexOf(a.day) - DAYS.indexOf(b.day) || a.time - b.time);
}
const ORDER: readonly Tone[] = ["ok", "wrong", "never"];
/** 찾으러 오는 시각마다 주문의 결과를 모아요. */
export const byHour = (g: Grade) => Array.from({ length: 9 }, (_, i) => ({
  hour: i + 10,
  tones: g.marks.filter((m) => Math.floor(m.truth.time / 60) === i + 10).map((m) => m.tone).sort((a, b) => ORDER.indexOf(a) - ORDER.indexOf(b)),
}));

// ───────── 지시 밖에서 정할 것과 문서 ─────────
export const WHEN = { now: "주문이 들어올 때마다", twice: "오후 2시와 마감 때, 두 번", close: "마감 때 한 번", undecided: "아직 정하지 않음" } as const;
export type When = keyof typeof WHEN;
export const FORM = { form: "이름, 물건, 수량, 시각을 채울 양식을 먼저 보낸다", ask: "지금처럼 받고 애매한 말만 다시 묻는다", undecided: "아직 정하지 않음" } as const;
export type Form = keyof typeof FORM;

/** 확인할 주문 가운데 손님이 오기 전에 확인하지 못하는 것을 세요. */
export function tooLate(talk: Talk, g: Grade, when: Exclude<When, "undecided">): number {
  return g.marks.filter(({ truth: t, call, asked }) => {
    if (!(call || asked) || t.cancelled || t.day !== "오늘") return false;
    const said = Math.max(...talk.messages.filter((m) => t.from.includes(m.n)).map((m) => m.at));
    return (when === "now" ? said : when === "twice" && said <= 840 ? 840 : 1140) >= t.time;
  }).length;
}

const scoreText = (g: Grade) => `사라진 주문 ${g.lost}건, 틀린 줄 ${g.wrong}개, 확인 전화 ${g.calls}통`;

/** 학습자의 결정으로 채우는 지시문과 마감 점검표 */
export function handoff(o: { prompt: Prompt; first: Grade; last: Grade; attempts: number; found: number; when: When; form: Form }): string {
  const { prompt: p, last: g } = o, matched = g.sheet.matched;
  const late = o.when === "undecided" ? 0 : tooLate(HIDDEN, g, o.when);
  const bad = g.marks.filter((m) => m.tone !== "ok");
  const todo = [
    !matched && "대화 번호를 적게 하고, 표에 없는 번호를 확인하는 방법 넣기",
    g.lost > 0 && "말없이 사라진 주문이 0건이 되도록 지시 고치기",
    g.wrong > WRONG_LIMIT && `틀린 줄을 ${WRONG_LIMIT}개 이하로 줄이기`,
    g.calls > CALL_LIMIT && `확인 전화를 ${CALL_LIMIT}통 이하로 줄이기`,
    !p.blank && "AI가 빈칸을 지어내지 않게 하기",
    late > 0 && `손님이 온 뒤에야 확인하게 되는 주문 ${late}건을 어떻게 할지 정하기`,
    o.when === "undecided" && "번호를 언제 맞출지 정하기",
    o.form === "undecided" && "애매한 말을 줄일 방법 정하기",
    o.form === "form" && "주문 양식 문구를 쓰고, 양식을 채우지 않는 손님은 어떻게 받을지 정하기",
    "실제로 쓰는 AI에 같은 대화를 여러 번 넣어 결과가 얼마나 달라지는지 보기",
    "대화를 AI에 넣기 전에 손님 이름과 연락처를 가릴 방법 정하기",
  ].filter(Boolean);
  return [
    "# 주문 정리 지시문과 마감 점검표 (연습)",
    "",
    "가상 가게 G디저트의 시뮬레이션에서 만든 연습 문서다. 손님과 대화, 숫자는 모두 지어낸 것이다.",
    "",
    "## AI에게 보낼 지시문",
    "",
    ...promptLines(p).map((l, i) => `${i + 1}. ${l}`),
    "",
    "## 마감 점검표",
    "",
    matched ? "- [ ] 표에도 ‘확인 필요’에도 없는 번호를 대화에서 찾아 읽는다." : "- [ ] 대화를 처음부터 읽으며 주문마다 표에 줄이 있는지 짚는다. 남은 번호를 볼 수 없어서 사람이 모두 봐야 한다.",
    p.check === "count" && "- [ ] AI가 적은 건수는 자기가 만든 줄 수다. 빠진 주문이 없다는 근거로 쓰지 않는다.",
    p.confirm.length > 0 && "- [ ] ‘확인 필요’에 있는 손님에게 묻고, 답을 표에 옮긴다.",
    "- [ ] 알레르기 이야기를 한 손님은 대화 원문을 다시 읽는다. 답은 사장이 직접 한다.",
    `- 점검하는 때: ${WHEN[o.when]}${o.when === "undecided" ? "" : ` (채점한 하루에서 손님이 온 뒤에야 확인하는 주문 ${late}건)`}`,
    `- 애매한 말 줄이기: ${FORM[o.form]}`,
    "",
    "## 평가표",
    "",
    `- 첫 채점: ${scoreText(o.first)}`,
    `- 마지막 채점: ${scoreText(g)} (${o.attempts}번째)`,
    `- 이 연습의 통과 기준: 사라진 주문 0건, 틀린 줄 ${WRONG_LIMIT}개 이하, 확인 전화 ${CALL_LIMIT}통 이하 → ${g.pass ? "통과" : "미달"}`,
    `- 표의 줄 수: 주문 ${g.marks.length}건에 표 ${g.orders}줄, ‘확인 필요’ ${checksOf(g.sheet).length}줄`,
    ...bad.map((m) => `- ${m.tone === "never" ? "사라짐" : "틀림"} ${m.truth.id}번 ${m.truth.title} (${m.truth.who}, ${wantText(m.truth)}${m.truth.cancelled ? ", 취소함" : ""})`),
    ...g.ghosts.map((r) => `- 없던 주문: ${r.who}, ${r.items.map(itemText).join(", ")}`),
    "",
    "## 남은 일",
    "",
    ...todo.map((t) => `- [ ] ${t}`),
    "",
    "## 처음 판단",
    "",
    `표만 보았을 때는 깔끔했다. 대화와 견주어 사라진 주문 ${OPENING_LOST}건 가운데 ${o.found}건을 찾았다.`,
    "",
    "## 가정으로 정한 것",
    "",
    "- 이 연습의 AI는 실제 모델이 아니다. 애매한 말을 말없이 넘기도록 규칙으로 흉내 냈다.",
    `- 확인 전화는 한 통에 ${CALL_MINUTES}분으로 잡았다. 통과 기준도 연습을 위해 정했다.`,
    "",
  ].filter((l) => l !== false).join("\n");
}
/** 첫 화면에서 사라진 주문 수 */
const OPENING_LOST = grade(OPENING, START).lost;
