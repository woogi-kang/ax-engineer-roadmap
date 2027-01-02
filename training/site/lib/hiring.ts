import { readRmJson } from "./roadmap";

type Evidence = {
  checked_at: string;
  deadline?: string;
  evidence?: string;
  cross_sources?: string[];
};

type Annotation = {
  organization_id?: string;
  level?: string;
  experience?: string;
  relevance?: string;
  signal_id?: string;
  follow_up?: Evidence & { id: string; status: string };
};

type Addition = Evidence & Annotation & {
  id: string;
  company: string;
  title_original?: string;
  family?: string;
  location?: string;
  employment?: string;
  role_type: string;
  status: "application" | "closed" | "unknown";
  published_at?: string;
  url?: string;
  note?: string;
  role_scope?: string;
  work_mode?: string;
  country?: string;
  required_skills?: string[];
  preferred_skills?: string[];
  responsibilities_summary?: string;
};

const scopes = {
  "internal-ax": "사내 AX",
  "customer-delivery": "고객사 구축",
  "pre-sales": "기술 제안/프리세일즈",
  hybrid: "혼합",
};

type Signal = {
  id: string;
  company: string;
  title_original: string;
  location: string | null;
  role_scope: keyof typeof scopes;
  availability: string;
  summary: { ko: string };
  sources: { url: string; checked_at: string; closing_date: string | null; published_at: string | null; note: { ko: string } }[];
};

export type Job = Annotation & {
  id: string;
  company: string;
  title: string;
  role: string;
  status: string;
  checked: string;
  deadline: string;
  location: string;
  employment: string;
  tags: string[];
  url: string | null;
  removed?: boolean;
  family?: string;
  evidence?: string;
  published?: string;
  note?: string;
  crossSources?: string[];
  requiredSkills?: string[];
  preferredSkills?: string[];
  responsibilities?: string;
};

export function readAdditions(monthlyKeys: Set<string> = new Set()) {
  const { postings, annotations, held, excluded } = readRmJson<{
    postings: Addition[]; annotations: Record<string, Annotation>; held: unknown[]; excluded: unknown[];
  }>("research/hiring-additions.json");

  // 나중에 만든 월간 목록에 같은 공고 번호가 있으면 월간 쪽으로 한 번만 보여 줘요.
  const added = postings.filter((p) => !monthlyKeys.has(p.id)).map((p): Job => ({
    id: p.id, company: p.company, organization_id: p.organization_id,
    title: p.title_original ?? `${p.family ? p.family + " · " : ""}직무명 미확인`,
    family: p.family, role: p.role_type, relevance: p.relevance,
    location: p.location ?? "미확인", employment: p.employment ?? "미확인",
    experience: p.experience, level: p.level, tags: [],
    checked: p.checked_at, published: p.published_at, deadline: p.deadline ?? "",
    status: p.status, evidence: p.evidence, note: p.note,
    url: p.url ?? null, crossSources: p.cross_sources,
    requiredSkills: p.required_skills,
    preferredSkills: p.preferred_skills,
    responsibilities: p.responsibilities_summary,
  }));

  // 직무 해설과 월간 목록에 같은 공고 번호가 있으면 월간 ID로 한 번만 보여 줘요.
  const linked = new Set(Object.values(annotations).map((a) => a.signal_id));
  const signals = readRmJson<{ postings: Signal[] }>("research/hiring-signals.json").postings;
  const examples = signals.filter((s) => !linked.has(s.id)).map((s): Job => {
    const [primary, ...others] = s.sources;
    const family = scopes[s.role_scope];
    const role = /FDE|Forward Deployed/i.test(s.title_original) ? "fde"
      : /Agent|에이전트/i.test(s.title_original) ? "ai-agent"
      : /AX/i.test(s.title_original) || s.role_scope === "internal-ax" ? "ax" : "other";
    return {
      ...annotations[s.id], id: s.id, company: s.company, title: s.title_original, role, family,
      location: s.location ?? "미확인", employment: "미확인", tags: [],
      status: s.availability, checked: primary.checked_at, published: primary.published_at ?? undefined,
      deadline: primary.closing_date ?? "", url: primary.url, crossSources: others.map((source) => source.url),
      evidence: primary.note.ko, note: s.summary.ko,
    };
  });
  return { annotations, supplement: { added, examples, held: held.length, excluded: excluded.length } };
}
