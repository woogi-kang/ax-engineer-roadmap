import { Crumb, Ic } from "@/components/ui";
import { ORGS, simOf } from "@/lib/sims";

/** 시뮬레이션 한 편의 머리: 조직 그림, 제목, 어떤 회사에서 무엇을 하는지 한 줄 */
export default function SimHead({ slug }: { slug: string }) {
  const sim = simOf(slug);
  return (
    <header className="ph ax-sim-head">
      <Crumb items={[["AX 엔지니어링", "/ax/"], ["도입 시뮬레이션", "/ax/sim/"]]} />
      <div>
        <span className="ib"><Ic n={ORGS[sim.org]} /></span>
        <div>
          <h1>{sim.title}</h1>
          <p className="lede">{sim.lede}</p>
        </div>
      </div>
    </header>
  );
}
