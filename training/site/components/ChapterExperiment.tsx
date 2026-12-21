import fs from "node:fs";
import path from "node:path";
import experiments from "@/content/experiments.json";
import { highlightCode } from "@/lib/highlight";
import Prediction, { type Scenario } from "./experiments/Prediction";
import TryIt, { type TryData } from "./experiments/TryIt";
import "./experiments/experiment.css";

// 시안에서 수강생용 질문과 장면만 추렸어요. 브라우저에는 이 수업 하나만 보내요.
// 새 틀(예측 → 실행 → 확인)로 옮긴 수업은 content/experiments/<폴더>.json에 있고, 나머지는 옛 세 칸 틀(Prediction)을 써요.
const scenarios: Record<string, Scenario> = experiments;
const TRY_DIR = path.join(process.cwd(), "content/experiments");

function loadTry(dir: string): TryData | null {
  const file = path.join(TRY_DIR, dir + ".json");
  return fs.existsSync(file) ? JSON.parse(fs.readFileSync(file, "utf8")) : null;
}

export function hasExperiment(dir: string) {
  return Object.hasOwn(scenarios, dir) || loadTry(dir) !== null;
}

/** 줄마다 따로 칠해요. 화면이 줄 단위로 강조하거든요. */
const paint = (lines: string[], lang: string) => Promise.all(lines.map((l) => highlightCode(l, lang)));

export default async function ChapterExperiment({ dir }: { dir: string }) {
  const next = loadTry(dir);
  if (next) {
    const painted =
      next.scene === "code"
        ? { main: await paint(next.code, next.lang), again: await paint(next.again.code, next.lang) }
        : next.scene === "table"
          ? { main: await paint(next.steps.map((s) => s.run), next.lang), again: await paint([next.again.run], next.lang) }
          : { main: await paint(next.steps.map((s) => s.run), "bash"), again: await paint([next.again.run], "bash") };
    return <TryIt key={dir} data={next} painted={painted} />;
  }
  if (!Object.hasOwn(scenarios, dir)) return null;
  const data = scenarios[dir];
  return (
    <section id="interactive" aria-labelledby="experiment-title">
      <div className="exp-kicker">
        <span className="exp-badge">단계별 상태 변화 시뮬레이션</span>
        <a href={`#slide-${data.page}`}>슬라이드 {data.page}쪽</a>
      </div>
      <h2 id="experiment-title">{data.name}</h2>
      <p>{data.why}</p>
      <p className="exp-how">아래 1단계부터 차례로 눌러 어떤 값이 바뀌는지 확인한 뒤, 확인 질문에 답해 보세요.</p>
      <Prediction key={dir} data={data} />
      <details className="exp-think">
        <summary>
          <span className="exp-think-k">한 번 더 생각해 보기</span>
          <span className="exp-think-q">{data.try}</span>
          <span className="exp-think-cta">답 보기</span>
        </summary>
        <p>{data.check}</p>
      </details>
    </section>
  );
}
