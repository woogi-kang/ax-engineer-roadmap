// 왼쪽 목차와 찾기 창에 넘길 데이터를 만들어요(빌드할 때 한 번).
import { advanced } from "./ax";
import { load } from "./content";
import { roadmap } from "./roadmap";
import type { LogoKey } from "./logos";
import { STAGE_IC, AREA_IC, LIB_IC, LIB_GROUP, LIB_HREF, LIB_NAME, stageShort, type LibKey } from "./site";

export type NavData = {
  roadmap: { no: number; title: string; icon: string; topics: { href: string; t: string; n: string }[] }[];
  lectures: { no: number; title: string; logo: LogoKey; area: string; areaStart: boolean; chapters: { href: string; no: string; seq: number; label: string; t: string }[]; project: { href: string; t: string } | null }[];
  tips: number;
  library: { key: LibKey; title: string; icon: string; href: string }[];
};

export function navData(): NavData {
  const { stages, chapters, extras } = load();
  const r = roadmap();
  return {
    roadmap: r.stages.map((s) => ({
      no: s.no,
      title: stageShort(s.title),
      icon: STAGE_IC[s.no],
      topics:
        s.no === 5
          ? r.cases.map((c, n) => ({ href: `/library/cases/${c.id}/`, t: c.t, n: `${s.no}.${n + 1}` }))
          : s.topics.map((t) => ({ href: `/roadmap/${t.slug}/`, t: t.t, n: `${s.no}.${t.n}` })),
    })),
    lectures: stages.map((s, i) => {
      const list = chapters.filter((c) => c.stageNo === s.no);
      return { no: s.no, title: s.title, logo: s.logo, area: s.areaTitle, areaStart: i === 0 || stages[i - 1].areaId !== s.areaId, chapters: list.map((c) => ({ href: `/chapters/${c.dir}/`, no: c.no, seq: c.seq, label: c.label, t: c.title })), project: s.project ? { href: `/lectures/projects/${s.project.dir}/`, t: s.project.title } : null };
    }),
    tips: extras.length + advanced.length,
    library: LIB_GROUP.map((k) => ({ key: k, title: LIB_NAME[k], icon: LIB_IC[k], href: LIB_HREF[k] })),
  };
}
export { AREA_IC };
