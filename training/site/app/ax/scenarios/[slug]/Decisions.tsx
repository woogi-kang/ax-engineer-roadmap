"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import type { Choice, Scenario } from "@/lib/ax-scenarios";

type Props = Pick<Scenario, "choices" | "update" | "changes" | "measure"> & {
  first: ReactNode;
  second: ReactNode;
  request: string;
};

function Options({ question, options, selected, onChoose }: {
  question: string;
  options: Choice[];
  selected?: number;
  onChoose: (index: number) => void;
}) {
  const feedback = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (selected !== undefined) feedback.current?.scrollIntoView({ block: "nearest" });
  }, [selected]);

  return (
    <>
      <div role="group" aria-label={question}>
        {options.map(([label], index) => (
          <button key={label} type="button" aria-pressed={index === selected} onClick={() => onChoose(index)}>
            {label}
          </button>
        ))}
      </div>
      <div ref={feedback} role="status">
        {selected !== undefined && <p className="callout">{options[selected][1]}</p>}
      </div>
    </>
  );
}

export default function Decisions({ first, second, request, choices, update, changes, measure }: Props) {
  const [plan, setPlan] = useState<number>();
  const [revision, setRevision] = useState<number>();
  const start = useRef<HTMLElement>(null);

  return (
    <>
      <section className="ax-check scenario-step" ref={start}>
        {first}
        <p>“{request}”</p>
        <Options question={request} options={choices} selected={plan} onChoose={index => {
          if (index !== plan) setRevision(undefined);
          setPlan(index);
        }} />
      </section>
      {plan !== undefined && (
        <section className="ax-check scenario-step">
          {second}
          <p>{update}</p>
          <Options question={update} options={changes} selected={revision} onChoose={setRevision} />
        </section>
      )}
      {revision !== undefined && (
        <div className="scenario-review">
          <h3>실험 결과는 이렇게 확인해요</h3>
          <p>{measure}</p>
          <div className="acts">
            <button type="button" className="btn" onClick={() => {
              setPlan(undefined);
              setRevision(undefined);
              start.current?.querySelector("button")?.focus();
              start.current?.scrollIntoView({ block: "start" });
            }}>처음부터 다시 고르기</button>
          </div>
        </div>
      )}
    </>
  );
}
