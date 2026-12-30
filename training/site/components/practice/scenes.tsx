// 전체 화면 "직접 해 보기"에서 그림과 설명을 따로 쓴 문제예요. 나머지 문제는 practice.json의 제목과 설명을 그대로 보여 줘요.
// 여기 있는 문제가 그 강의에서 처음 열려요.
import OrderSummary from "./OrderSummary";

export type Scene = { title: string; /** 코드 칸 위에 적는 파일 이름 */ file: string; /** `코드`는 글 속 코드로 바뀌어요 */ text: string; picture: React.ReactNode };

export const SCENES: Record<string, Record<string, Scene>> = {
  "12-python-basics": {
    r7c3: {
      title: "주문 금액을 셋이 나눠 내기",
      file: "order.py",
      text: "합계, 한 사람 몫, 남는 돈을 차례로 출력해 보세요. 수량 `qty`는 글자라서 `int()`로 바꿔야 해요.",
      picture: <OrderSummary />,
    },
  },
};
