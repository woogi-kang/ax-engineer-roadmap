"use client";

import { useState } from "react";
import { Check, X } from "lucide-react";
import type { Quiz } from "@/lib/ax";
import Fold from "./ax/Fold";
import "./quiz/quiz.css";

function Question({ quiz, label }: { quiz: Quiz; label: string }) {
  const [choice, select] = useState<number>();
  const right = choice === quiz.correct;
  return (
    <div className="ax-q" role="group" aria-label={label}>
      <p className="qz-ask">{quiz.question}</p>
      <div className="qz-choices">
        {quiz.options.map((option, i) => {
          const state = choice !== i ? "" : right ? "ok" : "no";
          return (
            <button key={option} type="button" className={`qz-c ${state}`} aria-pressed={choice === i} onClick={() => select(i)}>
              <span className="qz-t">{option}</span>
              {state === "ok" && <span className="qz-r">맞았어요<Check aria-hidden="true" /></span>}
              {state === "no" && <span className="qz-r">다시 볼까요<X aria-hidden="true" /></span>}
            </button>
          );
        })}
      </div>
      <div className="qz-fb" role="status">{choice !== undefined && <p>{quiz.why}</p>}</div>
    </div>
  );
}

/** 확인 문제. 첫 문제만 펼쳐 두고 나머지는 한 줄로 접어요. 틀리면 다른 보기를 다시 고를 수 있어요. */
export default function AxQuiz({ quizzes }: { quizzes: Quiz[] }) {
  const [first, ...rest] = quizzes;
  const label = (i: number) => `${quizzes.length}문제 중 ${i + 1}번`;
  return (
    <section className="ax-check" aria-labelledby="check">
      <h2 id="check">확인 문제</h2>
      <Question quiz={first} label={label(0)} />
      {rest.length > 0 && (
        <Fold title={`문제 ${rest.length}개 더 풀기`}>
          {rest.map((quiz, i) => <Question key={quiz.question} quiz={quiz} label={label(i + 1)} />)}
        </Fold>
      )}
    </section>
  );
}
