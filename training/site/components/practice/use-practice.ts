"use client";
// 실습 칸 하나의 상태예요. 교안 안의 실습 칸(PracticeCell)과 전체 화면(PracticeScreen)이 같이 써요.
import { useEffect, useRef, useState } from "react";
import { norm, results } from "../../engines/compare.mjs";
import { engine, type Kind, type Status } from "./engine";

export type ViewCell = { id: string; code: string; expect: string[]; page?: number; title?: string; diff?: string; err?: boolean; cut?: number };

export const STATUS: Record<string, string> = {
  loading: "엔진을 받고 있어요",
  packages: "패키지를 받고 있어요",
  running: "실행하고 있어요",
};

/** first는 처음 보여 줄 코드예요. 고치던 코드로 이어 갈 때 넘겨요. from은 "처음 코드로"를 눌렀을 때의 코드예요. */
export function usePractice(dir: string, kind: Kind, cell: ViewCell, first = cell.code, from = cell.code) {
  const [code, setCode] = useState(first);
  const [version, setVersion] = useState(0);
  const [out, setOut] = useState<string[] | null>(null);
  const [state, setState] = useState<"idle" | "busy" | "done">("idle");
  const [note, setNote] = useState("");
  const [status, setStatus] = useState<Status>("idle");
  const live = useRef("");

  const running = useRef(false);
  useEffect(() => {
    const runner = engine(kind);
    const detach = runner.on(setStatus);
    return () => {
      detach();
      if (running.current) runner.stop();
    };
  }, [kind]);

  const warm = () => { engine(kind).warm(dir).catch(() => {}); };
  const available = status === "idle" || status === "ready";

  const run = async () => {
    if (running.current || !available) return;
    running.current = true;
    setState("busy");
    setNote("");
    live.current = "";
    setOut([]);
    try {
      const r = await engine(kind).run(dir, cell.id, code, (s) => {
        live.current += s;
        setOut(live.current.replace(/\n$/, "").split("\n"));
      });
      if (r.status === "fail") {
        setOut([]);
        setNote(`실행하지 못했어요: ${r.text ?? ""}`);
      } else if (r.status === "stopped") {
        setNote("멈췄어요. 다시 실행하면 엔진을 새로 띄워요.");
        setOut(live.current ? live.current.replace(/\n$/, "").split("\n") : []);
      } else {
        setOut(r.out);
        if (r.status === "long") setNote("출력이 3,000줄을 넘어서 멈췄어요.");
        if (r.rest) setNote("끝에 ;가 없어서 마지막 문장은 아직 실행하지 않았어요. psql도 ;를 칠 때까지 기다려요.");
      }
    } catch (e) {
      setNote(String((e as Error).message ?? e));
    } finally {
      running.current = false;
      setState("done");
    }
  };

  const edit = (value: string) => {
    setCode(value);
    setOut(null);
    setNote("");
    setState("idle");
  };
  const reset = () => {
    edit(from);
    setVersion((v) => v + 1);
  };

  const mine = out ? norm(out) : null;
  const cls = norm(cell.expect);
  const only = kind === "sql" ? results : (l: string[]) => l;
  /** 다 돌았을 때만 수업 출력과 견줘요. 멈췄거나 못 돌렸으면 null이에요 */
  const same = mine && !note && state === "done" ? only(mine).join("\n") === only(cls).join("\n") : null;
  return { code, version, out, state, note, status, available, mine, cls, same, busy: state === "busy", warm, run, stop: () => engine(kind).stop(), edit, reset };
}
