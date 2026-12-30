// 본문을 그림으로 다시 그린 강의예요. 나머지 강의는 README의 핵심 개념을 그대로 읽어요.
import PythonBasics from "./PythonBasics";
import SqlBasics from "./SqlBasics";
import type { ViewQ } from "@/components/quiz/QuizBox";

export type Fold = { title: string; text: string };
export type LessonShow = {
  body: React.ReactNode;
  /** 본문 끝의 문제 하나. id는 quiz.json의 문제이고, 적은 칸만 바꿔 보여요. */
  quiz: { id: string } & Partial<Pick<ViewQ, "q" | "choices" | "answer" | "explain" | "notes">>;
  /** "막힐 때"에 먼저 보일 것. 문제 해결 표 전체는 "더 보기"에 있어요. */
  stuck?: Fold[];
  /** "이어서 볼 것"도 "더 보기"로 옮겨요 */
  relatedInMore?: boolean;
};

export const SHOWS: Record<string, LessonShow> = {
  "12-python-basics": {
    body: <PythonBasics />,
    quiz: { id: "v1", q: "무엇이 출력될까요?", explain: "`total`에는 `price`가 4500일 때 계산한 값이 남아 있어요." },
    relatedInMore: true,
  },
  "36-sql-basics": {
    body: <SqlBasics />,
    quiz: {
      id: "k1",
      q: "psql에서 `shop_demo`로 옮겨 가는 명령은 무엇인가요?",
      choices: ["`USE shop_demo;`", "`\\c shop_demo`", "`\\l shop_demo`"],
      answer: 1,
      notes: [],
      explain: "`\\l`은 목록만 보여 줘요. `USE`는 MySQL에서 써요.",
    },
    stuck: [
      { title: "열 이름이 없다고 나와요", text: "글자 값을 큰따옴표로 감쌌어요. `'웹캠'`처럼 작은따옴표로 바꿔요." },
      { title: "psql에 들어가지지 않아요", text: "컨테이너를 막 켰으면 데이터베이스가 아직 준비 중이에요. `docker logs --tail 3 my-pg`에 `ready to accept connections`가 보일 때 다시 쳐요." },
      { title: "줄이 끝나지 않고 계속 기다려요", text: "닫는 작은따옴표가 빠져서 프롬프트가 `shop_demo'#`로 바뀌었어요. `Ctrl+C`로 쓰던 문장을 지우고 다시 쳐요." },
    ],
  },
};
