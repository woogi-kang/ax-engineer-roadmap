"use client";

import { useState } from "react";
import type { Quiz } from "@/lib/ax";

export default function AxQuiz({quiz}: {quiz: Quiz}) {
  const [choice, select] = useState<number>();
  const right = choice === quiz.correct;
  return (
    <section className="ax-check" aria-labelledby="check">
      <h2 id="check">확인 문제</h2>
      <p>{quiz.question}</p>
      {quiz.options.map((option, i) =>
        <button key={option} type="button" aria-pressed={choice === i} onClick={() => select(i)}>{option}</button>)}
      <div role="status">
        {choice !== undefined && <p><strong>{right ? "맞아요. " : "다시 생각해 보세요. "}</strong>{quiz.why}</p>}
      </div>
    </section>
  );
}
