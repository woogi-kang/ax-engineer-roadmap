"use client";

import { useEffect, useRef, useState } from "react";
import { ArrowLeft, ArrowRight, Pause, Play, RotateCcw } from "lucide-react";

export type Scenario = {
  page: number;
  name: string;
  why: string;
  labels: string[];
  frames: (string | string[])[][];
  ask: string;
  answer: string;
  wrong: string;
  hint: string;
  try: string;
  check: string;
  lab?: string;
};

function LiveLab({ id }: { id: string }) {
  const panel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const target = panel.current;
    let active = true;
    let dispose: (() => void) | undefined;
    import("./labs.mjs").then(({ mountLab }) => {
      if (active && target) dispose = mountLab(target, id);
    });
    return () => {
      active = false;
      dispose?.();
    };
  }, [id]);
  return <div className="live" ref={panel} />;
}

export default function Prediction({ data }: { data: Scenario }) {
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [choice, setChoice] = useState("");
  const { answer, wrong, frames, labels } = data;
  const options = (data.page + data.name.length) % 2 ? [answer, wrong] : [wrong, answer];
  const [title, values, note] = frames[step];
  const previous = frames[step - 1]?.[1];
  const last = step === frames.length - 1;

  useEffect(() => {
    if (!playing) return;
    const timer = setTimeout(() => {
      if (step + 2 === frames.length) setPlaying(false);
      setStep(step + 1);
    }, 5000);
    return () => clearTimeout(timer);
  }, [playing, step, frames.length]);

  function go(index: number) {
    setPlaying(false);
    setStep(index);
  }

  function choose(value: string) {
    setChoice(value);
    go(value === answer ? Math.max(1, step) : 0);
  }

  return (
    <>
      <div className="scene">
        <div className="split">
          <div className="strip" role="group" aria-label="단계 선택">
            {frames.map(([name], i) => (
              <button
                type="button"
                key={i}
                data-step={i + 1}
                aria-label={`${i + 1}단계 ${name}`}
                aria-pressed={i === step}
                onClick={() => go(i)}
              >
                {i + 1}<span className="exp-step-word">단계</span>
              </button>
            ))}
          </div>
          <div className="strip">
            <span className="exp-step-count">{step + 1} / {frames.length}단계</span>
            <button
              type="button"
              className="link"
              onClick={() => {
                if (last) setStep(0);
                setPlaying(!playing);
              }}
            >
              {playing ? <Pause size={16} /> : <Play size={16} />}
              {playing ? "일시 정지" : last ? "다시 재생" : "자동 재생"}
            </button>
          </div>
        </div>
        <div aria-live="polite" aria-atomic="true">
          <h3><span className="exp-step-tag">{step + 1}단계</span> {title}</h3>
          <div className="tiles" style={{ gridTemplateColumns: `repeat(${labels.length}, minmax(0, 1fr))` }}>
            {labels.map((label, i) => {
              const changed = previous && previous[i] !== values[i];
              return (
                <div key={i} className={changed ? "tile active is-moving" : "tile"}>
                  <div className="tile-head">
                    <small>{label}</small>
                    {changed && <span className="tile-diff">바뀜</span>}
                  </div>
                  <b>{values[i]}</b>
                  {changed && (
                    <span className="deltaStack">
                      이전 <del>{previous[i]}</del>
                    </span>
                  )}
                </div>
              );
            })}
          </div>
          <p>{note}</p>
        </div>
        <div className="split">
          <div className="strip">
            <button type="button" disabled={step === 0} onClick={() => go(step - 1)}>
              <ArrowLeft size={15} />
              이전
            </button>
            <button type="button" disabled={last} className="primary" onClick={() => go(step + 1)}>
              다음 단계
              <ArrowRight size={15} />
            </button>
          </div>
          <button
            type="button"
            aria-label="처음부터"
            title="처음부터"
            className="link"
            onClick={() => {
              go(0);
              setChoice("");
            }}
          >
            <RotateCcw size={17} />
          </button>
        </div>
      </div>
      <div className="question">
        <p className="exp-q-label">확인 질문</p>
        <h3>{data.ask}</h3>
        <div className="strip">
          {options.map((value) => (
            <button
              type="button"
              key={value}
              aria-pressed={choice === value}
              className={choice === value ? (value === answer ? "ok" : "wrong") : ""}
              onClick={() => choose(value)}
            >
              {value}
            </button>
          ))}
        </div>
        <p role="status" className={choice ? (choice === answer ? "exp-fb ok" : "exp-fb wrong") : ""}>
          {choice &&
            (choice === answer ? "정답이에요. 어떤 값이 바뀌었는지 위의 단계에서 확인해 보세요." : `다시 생각해 보세요. ${data.hint}`)}
        </p>
      </div>
      {data.lab && <LiveLab id={data.lab} />}
    </>
  );
}
