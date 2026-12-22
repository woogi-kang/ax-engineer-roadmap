"use client";
// 실습 칸이 엔진(워커)을 부르는 곳이에요. 파이썬과 SQL 워커를 하나씩만 띄워 여러 칸이 같이 써요.
// 엔진 파일은 같은 사이트의 /engines/ 에 있어요(scripts/copy-engines.mjs가 빌드 때 복사).
import { jobOf, type PracticeData } from "../../engines/practice.mjs";

export type Kind = "python" | "sql" | "js";
export type Result = { out: string[]; status: "ok" | "err" | "long" | "stopped" | "fail"; ms?: number; rest?: string; text?: string };
type Listener = (s: Status) => void;
export type Status = "idle" | "loading" | "packages" | "ready" | "running";
type Pending = { id: number; resolve: (r: Result) => void; onChunk?: (s: string) => void };

class Engine {
  private kind: Kind;
  private worker: Worker | null = null;
  status: Status = "idle";
  private listeners = new Set<Listener>();
  private pending?: Pending;
  private seq = 0;
  private timer?: ReturnType<typeof setTimeout>;
  constructor(kind: Kind) {
    this.kind = kind;
  }
  private set(s: Status) {
    this.status = s;
    this.listeners.forEach((f) => f(s));
  }
  private finish(result: Result) {
    clearTimeout(this.timer);
    this.pending?.resolve(result);
    this.pending = undefined;
    this.set(this.worker ? "ready" : "idle");
  }
  private ensure() {
    if (this.worker) return this.worker;
    const url = this.kind === "python" ? "/engines/py-worker.mjs" : this.kind === "sql" ? "/engines/sql-worker.mjs" : "/engines/js-worker.mjs";
    const w = new Worker(url, { type: "module" });
    w.onmessage = (e) => {
      if (this.worker !== w) return;
      const m = e.data;
      if (m.type === "fail") this.stop(m.text);
      else if (m.type === "ready" && !this.pending) this.set("ready");
      else if (this.pending) {
        if (m.type === "status") this.set(m.text);
        else if (m.id === this.pending.id && m.type === "chunk") this.pending.onChunk?.(m.text);
        else if (m.id === this.pending.id && m.type === "done") this.finish(m);
      }
    };
    w.onerror = (e) => {
      if (this.worker === w) this.stop(e.message || "엔진을 불러오지 못했어요");
    };
    this.worker = w;
    return w;
  }
  /** 처음 손댈 때 미리 받아 둬요. */
  async warm(dir: string) {
    if (this.worker || this.pending) return;
    const { setup, packages } = await practiceData(dir);
    if (!this.worker && !this.pending) this.ensure().postMessage({ warm: true, cell: { setup, packages } });
  }
  run(dir: string, cellId: string, code: string, onChunk?: (s: string) => void): Promise<Result> {
    if (this.pending) return Promise.reject(new Error("다른 코드가 실행 중이에요."));
    const id = ++this.seq;
    return new Promise((resolve) => {
      this.pending = { id, resolve, onChunk };
      this.set("loading");
      this.timer = setTimeout(() => this.stop("실행 시간이 1분을 넘어 중단했어요."), 60_000);
      practiceData(dir).then((data) => {
        if (this.pending?.id !== id) return;
        const cell = data.cells.find((c) => c.id === cellId);
        if (!cell || (cell.kind ?? data.kind) !== this.kind) throw new Error("실습 데이터와 실행 환경을 확인해 주세요.");
        this.ensure().postMessage({ id, cell: jobOf(data, cell, code) });
      }).catch((err) => {
        if (this.pending?.id === id) this.stop(err.message);
      });
    });
  }
  /** 끝나지 않는 코드를 멈춰요: 워커를 끄고 다음 실행 때 다시 띄워요. */
  stop(text?: string) {
    this.worker?.terminate();
    this.worker = null;
    this.finish({ out: [], status: text ? "fail" : "stopped", text });
  }
  on(f: Listener) {
    this.listeners.add(f);
    f(this.status);
    return () => {
      this.listeners.delete(f);
    };
  }
}

const engines: Partial<Record<Kind, Engine>> = {};
export function engine(kind: Kind) {
  return (engines[kind] ??= new Engine(kind));
}

const dataCache = new Map<string, Promise<PracticeData>>();
/** 앞 칸과 준비 SQL이 든 practice.json(빌드 때 /practice/폴더.json으로 복사) */
function practiceData(dir: string) {
  if (!dataCache.has(dir)) {
    const request = fetch(`/practice/${dir}.json`, { signal: AbortSignal.timeout(60_000) }).then((r) => {
      if (!r.ok) throw new Error("실습 데이터를 받지 못했어요.");
      return r.json();
    }).catch((e) => {
      dataCache.delete(dir);
      throw e;
    });
    dataCache.set(dir, request);
  }
  return dataCache.get(dir)!;
}
