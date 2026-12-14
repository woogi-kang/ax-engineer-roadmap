import experiments from "@/content/experiments.json";
import Prediction, { type Scenario } from "./experiments/Prediction";
import "./experiments/experiment.css";

// 시안에서 수강생용 질문과 장면만 추렸어요. 브라우저에는 이 수업 하나만 보내요.
const scenarios: Record<string, Scenario> = experiments;

export function hasExperiment(dir: string) {
  return Object.hasOwn(scenarios, dir);
}

export default function ChapterExperiment({ dir }: { dir: string }) {
  if (!hasExperiment(dir)) return null;
  const data = scenarios[dir];
  return (
    <section id="interactive" aria-labelledby="experiment-title">
      <div className="split">
        <h2 id="experiment-title">{data.name}</h2>
        <a href={`#slide-${data.page}`}>슬라이드 {data.page}쪽</a>
      </div>
      <p>{data.why}</p>
      <Prediction key={dir} data={data} />
      <details>
        <summary>{data.try}</summary>
        <p>{data.check}</p>
      </details>
    </section>
  );
}
