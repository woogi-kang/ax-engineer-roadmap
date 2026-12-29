"use client";
import { useEffect, useState } from "react";
import { Check } from "lucide-react";

const EVT = "project-steps";
const keyOf = (dir: string) => `project-steps:${dir}`;

function read(dir: string, n: number): number[] {
  try {
    const v = JSON.parse(localStorage.getItem(keyOf(dir)) || "[]");
    return Array.isArray(v) ? v.filter((x) => typeof x === "number" && x >= 1 && x <= n) : [];
  } catch {
    return [];
  }
}

/** 이 프로젝트에서 마친 단계. 어느 칸에서 바꿔도 모두 같이 바뀌어요. */
function useDone(dir: string, total: number) {
  const [done, setDone] = useState<number[]>([]);
  useEffect(() => {
    const sync = () => setDone(read(dir, total));
    sync();
    window.addEventListener(EVT, sync);
    return () => window.removeEventListener(EVT, sync);
  }, [dir, total]);
  return [done, setDone] as const;
}

type Props = { dir: string; n: number; total: number };

/** 단계 줄 앞의 번호. 아직 안 마친 첫 단계가 파랑이고, 마친 단계는 체크로 바뀌어요. */
export function StepNo({ dir, n, total }: Props) {
  const [done] = useDone(dir, total);
  const next = Array.from({ length: total }, (_, i) => i + 1).find((x) => !done.includes(x));
  if (done.includes(n)) return <span className="proj-n d"><Check aria-hidden="true" /><span className="sr-only">마친 단계</span></span>;
  return <span className={n === next ? "proj-n on" : "proj-n"}>{n}</span>;
}

/** 단계를 펼치면 나오는 "완료 기준을 모두 확인했어요" 칸. 누른 단계는 이 브라우저에만 남아요(localStorage). */
export function StepDone({ dir, n, total }: Props) {
  const [done, setDone] = useDone(dir, total);
  const toggle = () => {
    const cur = read(dir, total);
    const next = cur.includes(n) ? cur.filter((x) => x !== n) : [...cur, n].sort((a, b) => a - b);
    try {
      localStorage.setItem(keyOf(dir), JSON.stringify(next));
      window.dispatchEvent(new Event(EVT));
    } catch {
      /* 저장할 수 없는 브라우저에서도 이 칸은 바뀌어요 */
      setDone(done.includes(n) ? done.filter((x) => x !== n) : [...done, n]);
    }
  };
  return (
    <label className="proj-stepdone">
      <input type="checkbox" checked={done.includes(n)} onChange={toggle} />
      <span>완료 기준을 모두 확인했어요</span>
      <small>이 브라우저에만 남아요</small>
    </label>
  );
}

/** 주소의 # 뒤가 접힌 단계 안을 가리키면 그 단계를 펼쳐요. */
export function OpenStep() {
  useEffect(() => {
    const open = () => {
      let target: HTMLElement | null = null;
      try {
        target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      } catch {
        return;
      }
      let box = target?.closest("details");
      if (!target || !box) return;
      for (; box; box = box.parentElement?.closest("details")) box.open = true;
      target.scrollIntoView({ block: "start" });
    };
    // 접은 뒤에 같은 링크를 다시 누르면 hashchange가 오지 않아요
    const again = (e: MouseEvent) => {
      const a = (e.target as Element).closest?.<HTMLAnchorElement>('a[href^="#"]');
      if (a && a.hash === location.hash) requestAnimationFrame(open);
    };
    open();
    window.addEventListener("hashchange", open);
    document.addEventListener("click", again);
    return () => {
      window.removeEventListener("hashchange", open);
      document.removeEventListener("click", again);
    };
  }, []);
  return null;
}
