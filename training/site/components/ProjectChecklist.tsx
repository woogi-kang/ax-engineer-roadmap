"use client";
import { useEffect, useState } from "react";

/** 미니 프로젝트의 마무리 체크리스트. 누른 칸은 이 브라우저에만 남아요(localStorage). */
export default function ProjectChecklist({ dir, items }: { dir: string; items: string[] }) {
  const key = `project-check:${dir}`;
  const [done, setDone] = useState<number[]>([]);
  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(key) || "[]");
      if (Array.isArray(saved)) setDone(saved.filter((n) => typeof n === "number" && n < items.length));
    } catch {
      /* 저장된 값이 깨졌으면 빈 상태로 시작해요 */
    }
  }, [key, items.length]);
  const toggle = (i: number) => {
    const next = done.includes(i) ? done.filter((n) => n !== i) : [...done, i].sort((a, b) => a - b);
    setDone(next);
    try {
      localStorage.setItem(key, JSON.stringify(next));
    } catch {
      /* 저장할 수 없는 브라우저에서도 화면에서는 체크돼요 */
    }
  };
  return (
    <div className="proj-check">
      <ul>
        {items.map((html, i) => (
          <li key={i}>
            <label>
              <input type="checkbox" checked={done.includes(i)} onChange={() => toggle(i)} />
              <span dangerouslySetInnerHTML={{ __html: html }} />
            </label>
          </li>
        ))}
      </ul>
      <p className="proj-check-n" role="status">
        {done.length === items.length ? "모두 확인했어요. 예시 답안과 비교해 보세요." : `${items.length}개 중 ${done.length}개 확인했어요`}
      </p>
    </div>
  );
}
