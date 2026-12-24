import Link from "next/link";
import { library } from "@/lib/library";
import "./case-matrix.css";

const STAGES = ["operation", "limited-operation", "pilot", "adjusted-operation", "unknown"];
const VERIFY = ["cross-checked", "self-reported", "none"];

const MEAN: Record<string, string> = {
  operation: "쓰고 있다고 공개",
  "limited-operation": "일부 범위에서만 사용",
  pilot: "시험하는 중",
  "adjusted-operation": "쓰는 방식을 바꿈",
  unknown: "공개 내용으로 알 수 없음",
};

/** 공개 사례를 도입 단계별로 묶은 그림. 네모 하나가 사례 하나이고, 칠한 정도가 성과 근거예요. */
export default function CaseMatrix() {
  const { pub, stageKo, verifyKo } = library();
  const rank = (list: string[], x: string) => (list.indexOf(x) + list.length + 1) % (list.length + 1);
  const stages = [...new Set(pub.map((p) => p.stage))].sort((a, b) => rank(STAGES, a) - rank(STAGES, b));
  return (
    <div className="cmx">
      <ul>
        {stages.map((s) => {
          const list = pub.filter((p) => p.stage === s).sort((a, b) => rank(VERIFY, a.verify) - rank(VERIFY, b.verify));
          return (
            <li key={s}>
              <h3>
                {stageKo(s)} <span>{list.length}</span>
                {MEAN[s] && <small>{MEAN[s]}</small>}
              </h3>
              <div>
                {list.map((p) => (
                  <Link key={p.id} href={`/library/public/${p.id}/`} data-v={p.verify} data-mirror="" tabIndex={-1} aria-label={`${p.org}: ${p.w} (${verifyKo(p.verify)})`} data-tip={p.org} />
                ))}
              </div>
            </li>
          );
        })}
      </ul>
      <p>
        네모 하나가 사례 하나예요.
        {VERIFY.map((v) => (
          <span key={v}>
            <i data-v={v} aria-hidden="true" />
            {verifyKo(v)}
          </span>
        ))}
      </p>
    </div>
  );
}
