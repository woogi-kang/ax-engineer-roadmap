"use client";
import { useState } from "react";
import { Choices, Feedback, type ViewQ } from "@/components/quiz/QuizBox";

/** 강의 본문 끝에서 바로 풀어 보는 문제 하나. 나머지는 확인 문제 탭에 있어요. */
export default function InlineQuiz({ q }: { q: ViewQ }) {
  const [pick, setPick] = useState<number>();
  return (
    <div className="qz lb-quiz">
      <p className="qz-ask" dangerouslySetInnerHTML={{ __html: q.q }} />
      <Choices q={q} pick={pick} onPick={setPick} />
      {pick !== undefined && <Feedback q={q} pick={pick} />}
      {pick !== undefined && pick !== q.answer && <button type="button" className="btn lb-again" onClick={() => setPick(undefined)}>다시 풀기</button>}
    </div>
  );
}
