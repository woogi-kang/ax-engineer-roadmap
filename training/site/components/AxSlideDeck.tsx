"use client";

import { useCallback, useEffect, useState } from "react";
import { ChevronLeft, ChevronRight, Layers } from "lucide-react";
import type { AxSlide } from "@/lib/ax-slides";

type Props = {
  slug: string;
  no: string;
  title: string;
  slides: AxSlide[];
  cover?: string;
};

export default function AxSlideDeck({ slug, no, title, slides, cover }: Props) {
  const [index, setIndex] = useState(0);
  const total = slides.length;
  const current = slides[index] ?? slides[0];

  const prev = useCallback(() => setIndex((i) => Math.max(0, i - 1)), []);
  const next = useCallback(() => setIndex((i) => Math.min(total - 1, i + 1)), [total]);

  useEffect(() => {
    setIndex(0);
  }, [slug]);

  const onKeyDown = (e: React.KeyboardEvent<HTMLElement>) => {
    if (e.key === "ArrowLeft") {
      e.preventDefault();
      prev();
    } else if (e.key === "ArrowRight") {
      e.preventDefault();
      next();
    }
  };

  return (
    <section
      className="ax-deck"
      aria-label={`${title} 핵심 이론 슬라이드`}
      tabIndex={0}
      onKeyDown={onKeyDown}
    >
      <div className="ax-deck-stage">
        <div className="ax-deck-top">
          <span className="ax-deck-badge">
            <Layers aria-hidden />
            {no}강 · {current.kind === "cover" ? "강의 개요" : current.kicker}
          </span>
          <span className="ax-deck-count" aria-live="polite">
            {index + 1} / {total}
          </span>
        </div>

        <div className={`ax-slide ax-slide-kind-${current.kind}`}>
          {current.kind === "cover" && (
            <div className="ax-slide-cover-grid">
              <div className="ax-slide-cover-text">
                <h2>{current.title}</h2>
                <p>{current.subtitle}</p>
                <ul className="ax-slide-pills">
                  {current.points.map((pt) => (
                    <li key={pt}>{pt}</li>
                  ))}
                </ul>
              </div>
              <div className="ax-slide-cover-art">
                <img
                  src={cover ?? `/ax/covers/${slug}.jpg`}
                  alt={`${current.title} 개념 일러스트`}
                  loading="eager"
                />
              </div>
            </div>
          )}

          {current.kind === "cards" && (
            <>
              <h2>{current.title}</h2>
              <div className="ax-slide-cards">
                {current.items.map((item) => (
                  <div className="ax-slide-card" key={item.title}>
                    <span className="ax-slide-card-no">{item.badge}</span>
                    <strong>{item.title}</strong>
                    <p>{item.desc}</p>
                  </div>
                ))}
              </div>
            </>
          )}

          {current.kind === "compare" && (
            <>
              <h2>{current.title}</h2>
              <div className="ax-slide-compare">
                <div className={`ax-slide-col tone-${current.left.tone ?? "accent"}`}>
                  <h3>{current.left.title}</h3>
                  <ul>
                    {current.left.points.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </div>
                <div className={`ax-slide-col tone-${current.right.tone ?? "neutral"}`}>
                  <h3>{current.right.title}</h3>
                  <ul>
                    {current.right.points.map((p) => (
                      <li key={p}>{p}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </>
          )}

          {current.kind === "steps" && (
            <>
              <h2>{current.title}</h2>
              <ol className="ax-slide-steps">
                {current.steps.map((s) => (
                  <li key={s.step}>
                    <span className="ax-slide-step-no">{s.step}</span>
                    <strong>{s.title}</strong>
                    <p>{s.desc}</p>
                  </li>
                ))}
              </ol>
            </>
          )}

          {current.kind === "metrics" && (
            <>
              <h2>{current.title}</h2>
              <div className="ax-slide-metrics">
                {current.stats.map((st) => (
                  <div className="ax-slide-stat" key={st.label}>
                    <strong>{st.value}</strong>
                    <span>{st.label}</span>
                    <small>{st.note}</small>
                  </div>
                ))}
              </div>
              <p className="ax-slide-takeaway">{current.takeaway}</p>
            </>
          )}
        </div>

        <div className="ax-deck-progress" aria-hidden>
          <span style={{ width: `${((index + 1) / total) * 100}%` }} />
        </div>
      </div>

      <div className="ax-deck-bar">
        <div className="ax-deck-nav">
          <button type="button" onClick={prev} disabled={index === 0} aria-label="이전 슬라이드">
            <ChevronLeft aria-hidden />
            이전
          </button>
          <button type="button" onClick={next} disabled={index === total - 1} aria-label="다음 슬라이드">
            다음
            <ChevronRight aria-hidden />
          </button>
        </div>
        <ol className="ax-deck-toc" aria-label="슬라이드 목차">
          {slides.map((s, i) => (
            <li key={s.title}>
              <button
                type="button"
                aria-current={i === index ? "step" : undefined}
                onClick={() => setIndex(i)}
              >
                <span>{i + 1}</span>
                {s.kind === "cover" ? "개요" : s.kicker}
              </button>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
