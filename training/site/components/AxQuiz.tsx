"use client";

import { useState } from "react";
import type { Quiz } from "@/lib/ax";

function Question({quiz, no, total}: {quiz: Quiz; no: number; total: number}) {
  const [choice, select] = useState<number>();
  const right = choice === quiz.correct;
  const state = choice === undefined ? undefined : right ? "correct" : "wrong";
  return (
    <div className="ax-check-item" role="group" aria-label={`${total}문제 중 ${no}번`}>
      <p>{total > 1 && <b>{no}. </b>}{quiz.question}</p>
      {quiz.options.map((option, i) => (
        <button
          key={option}
          type="button"
          aria-pressed={choice === i}
          data-state={choice === i ? state : undefined}
          onClick={() => select(i)}
        >
          {option}
        </button>
      ))}
      <div role="status" data-state={state}>
        {choice !== undefined && <p><strong>{right ? "정답이에요. " : "다시 확인해 보세요. "}</strong>{quiz.why}</p>}
      </div>
    </div>
  );
}

export default function AxQuiz({quizzes}: {quizzes: Quiz[]}) {
  return (
    <section className="ax-check" aria-labelledby="check">
      <h2 id="check">확인 문제</h2>
      {quizzes.map((quiz, i) => (
        <Question key={quiz.question} quiz={quiz} no={i + 1} total={quizzes.length} />
      ))}
    </section>
  );
}
