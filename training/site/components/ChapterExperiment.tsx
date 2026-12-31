import fs from "node:fs";
import path from "node:path";
import experiments from "@/content/experiments.json";
import { highlightCode } from "@/lib/highlight";
import { Inline } from "./lesson/Inline";
import Prediction, { type Scenario } from "./experiments/Prediction";
import TryIt, { type TryData, type TryScene } from "./experiments/TryIt";
import { caseKey, codeOf } from "@/lib/react-scene";
import "./experiments/experiment.css";

// 시안에서 수강생용 질문과 장면만 추렸어요. 브라우저에는 이 수업 하나만 보내요.
// 새 틀(예측 → 실행 → 확인)로 옮긴 수업은 content/experiments/<폴더>.json에 있고, 나머지는 옛 세 칸 틀(Prediction)을 써요.
const scenarios: Record<string, Scenario> = experiments;
const TRY_DIR = path.join(process.cwd(), "content/experiments");

/** 장면이 하나면 파일이 곧 장면이고, 여럿이면 scenes에 차례로 있어요. */
function loadTry(dir: string): TryData[] | null {
  const file = path.join(TRY_DIR, dir + ".json");
  if (!fs.existsSync(file)) return null;
  const data = JSON.parse(fs.readFileSync(file, "utf8"));
  return data.scenes ?? [data];
}

export function hasExperiment(dir: string) {
  return Object.hasOwn(scenarios, dir) || loadTry(dir) !== null;
}

/** 줄마다 따로 칠해요. 화면이 줄 단위로 강조하거든요. */
const paint = (lines: string[], lang: string) => Promise.all(lines.map((l) => highlightCode(l, lang)));
/** TSX는 한 줄만 떼어 칠하면 세미콜론이 오류 색이 돼요. 전체를 칠한 다음 줄로 나눠요. */
const paintTsx = async (lines: string[]) => (await highlightCode(lines.join("\n"), "tsx")).split("\n");

async function sceneOf(dir: string, data: TryData, i: number): Promise<TryScene> {
  if (data.scene === "react") {
    const recorded = JSON.parse(fs.readFileSync(path.join(TRY_DIR, "recorded", dir + ".json"), "utf8"))[i];
    const cases = Object.fromEntries(await Promise.all(data.cases.map(async (c) => [caseKey(data, c.set), await paintTsx(codeOf(data, c.set))] as const)));
    return { data, recorded, painted: { main: [], again: [], cases } };
  }
  const painted =
    data.scene === "code"
      ? { main: await paint(data.code, data.lang), again: await paint(data.again.code, data.lang) }
      : { main: await paint(data.steps.map((s) => s.run), data.scene === "table" ? data.lang : "bash"), again: await paint([data.again.run], data.scene === "table" ? data.lang : "bash") };
  return { data, painted };
}

export default async function ChapterExperiment({ dir }: { dir: string }) {
  const next = loadTry(dir);
  if (next) return <TryIt key={dir} scenes={await Promise.all(next.map((d, i) => sceneOf(dir, d, i)))} />;
  if (!Object.hasOwn(scenarios, dir)) return null;
  const data = scenarios[dir];
  return (
    <section id="interactive" aria-labelledby="experiment-title">
      <div className="exp-kicker">
        <span className="exp-badge">순서대로 눌러 보기</span>
        <a href={`#slide-${data.page}`}>슬라이드 {data.page}쪽</a>
      </div>
      <h2 id="experiment-title"><Inline>{data.name}</Inline></h2>
      <p><Inline>{data.why}</Inline></p>
      <p className="exp-how">아래 1단계부터 차례로 눌러 어떤 값이 바뀌는지 확인한 뒤, 확인 질문에 답해 보세요.</p>
      <Prediction key={dir} data={data} />
      <details className="exp-think">
        <summary>
          <span className="exp-think-k">한 번 더 생각해 보기</span>
          <span className="exp-think-q"><Inline>{data.try}</Inline></span>
          <span className="exp-think-cta">답 보기</span>
        </summary>
        <p><Inline>{data.check}</Inline></p>
      </details>
    </section>
  );
}
