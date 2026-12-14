"use client";

import { useState } from "react";
import type { Quiz } from "@/lib/ax";

export default function AxQuiz({ quiz }: { quiz: Quiz }) {
  const [choice, select] = useState<number>();
  const right = choice === quiz.correct;
  return (
    <section className="ax-check" aria-labelledby="check">
      <h2 id="check">확인 문제</h2>
      <p id="check-question">{quiz.question}</p>
      {quiz.table && (
        <table className="ax-sample" aria-labelledby="check-question">
          <thead>
            <tr>{quiz.table[0].map(label => <th key={label} scope="col">{label}</th>)}</tr>
          </thead>
          <tbody>
            {quiz.table.slice(1).map(([label, a, b]) => (
              <tr key={label}>
                <th scope="row">{label}</th><td>{a}</td><td>{b}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <div role="group" aria-labelledby="check-question">
        {quiz.options.map((option, i) => (
          <button key={option} type="button" aria-pressed={choice === i} onClick={() => select(i)}>
            {option}
          </button>
        ))}
      </div>
      <div role="status" aria-atomic="true">
        {choice !== undefined && (
          <p><strong>{right ? "맞아요. " : "다시 생각해 보세요. "}</strong>{quiz.feedback[choice]}</p>
        )}
      </div>
    </section>
  );
}
