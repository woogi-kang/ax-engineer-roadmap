import { readRmJson } from "./roadmap";

/* 채용 현황 맨 위의 "공고에서 찾은 다섯 가지"예요.
   숫자는 모두 research/hiring-insights.json의 분류에서 세고, 여기에는 문장과 이어 볼 강의만 적어요.
   분류를 고치면 scripts/hiring-insights.test.mjs가 문장과 어긋난 숫자를 알려 줘요. */

type Row = {
  id: string;
  read_at: string;
  closed: boolean;
  role: string;
  work: string | null;
  newcomer: "open" | "experience" | "degree" | null;
  required: string[];
  duties: string[] | null;
};
type Doc = {
  classified_at: string;
  /** 하는 일을 따로 두 번 나눴을 때 같게 나온 수 */
  work_type_agreement: { same: number; of: number };
  competencies: Record<string, { ko: string }>;
  work_types: Record<string, { ko: string }>;
  newcomer_gates: Record<string, { ko: string }>;
  postings: Row[];
};
export type Posting = { id: string; company: string; title: string; url: string | null; closed: boolean; why?: string };
export type FindingBar = { label: string; n: number; of?: number; on?: boolean };
export type Finding = {
  key: string;
  /** 줄 앞에 보이는 값. [작은 글, 큰 글, 작은 글] */
  value: [string, string, string];
  /** 화면을 읽어 주는 프로그램이 읽을 값 */
  spoken: string;
  title: string;
  sub: string;
  caption: string;
  bars: FindingBar[];
  note: string;
  prep: string;
  links: [string, string][];
  examples: Posting[];
  all?: { label: string; postings: Posting[] };
};

const DEV = ["frontend", "backend", "sql", "operations", "cloud"];
const TALK = ["problem", "communication"];
const AI = ["llm", "agent"];
/** 다섯째 줄에서 이미 할 줄 안다고 보는 일곱 가지 */
const BASE = ["python", "frontend", "backend", "sql", "llm", "agent", "ai-coding"];
/** 필수 역량을 이만큼 채우면 맞는 공고로 세요. */
const FIT = 0.75;

/** 2026-12-28 → 2026년 12월 28일 */
const dateKo = (d: string) => d.replace(/^(\d{4})-0?(\d+)-0?(\d+)$/, "$1년 $2월 $3일");

export function hiringInsights() {
  const doc = readRmJson<Doc>("research/hiring-insights.json");
  const rows = doc.postings;
  type Source = { id: string; company: string; title_original?: string; family?: string; url?: string; sources?: { url: string }[] };
  const known = new Map(
    ["research/hiring-additions.json", "research/hiring-signals.json"]
      .flatMap((f) => readRmJson<{ postings: Source[] }>(f).postings)
      .map((p) => [p.id, p]),
  );

  const has = (list: string[] | null, keys: string[]) => keys.some((k) => list?.includes(k));
  const count = (list: Row[], f: (r: Row) => boolean) => list.filter(f).length;
  const name = (k: string) => doc.competencies[k].ko;
  const posting = (id: string, why?: string): Posting => {
    const row = rows.find((r) => r.id === id);
    const job = known.get(id);
    if (!row || !job) throw new Error(`research/hiring-insights.json: 공고 ${id}를 찾을 수 없어요`);
    const title = job.title_original ?? `${job.family ? job.family + " · " : ""}직무명 미확인`;
    const m = /^\[([^\]]+)\]\s*(.+)$/.exec(title);
    return {
      id,
      company: job.company.replace(/㈜|\(주\)|주식회사/g, "").trim(),
      title: m && job.company.includes(m[1]) ? m[2] : title,
      url: job.url ?? job.sources?.[0].url ?? null,
      closed: row.closed,
      why,
    };
  };
  /** 읽을 때 모집 중이던 공고를 앞에 둬요 */
  const postings = (list: Row[]) => list.toSorted((a, b) => Number(a.closed) - Number(b.closed)).map((r) => posting(r.id));

  // 1. 직무 이름과 하는 일
  const byRole = (role: string) => rows.filter((r) => r.work && r.role === role);
  const fde = byRole("fde");
  const works = Object.entries(doc.work_types)
    .map(([key, w]) => ({ key, label: w.ko, n: count(fde, (r) => r.work === key) }))
    .filter((b) => b.n)
    .sort((a, b) => b.n - a.n);
  const customer = fde.filter((r) => r.work === "customer");

  // 2. AI 역량과 함께 요구하는 것
  const ai = rows.filter((r) => has(r.required, AI));
  const aiDev = count(ai, (r) => has(r.required, DEV));
  const aiOnly = count(ai, (r) => !has(r.required, [...DEV, ...TALK]));

  // 3. 하는 일에는 있는데 필수에는 없는 것
  const gap = (k: string) => {
    const does = rows.filter((r) => r.duties?.includes(k));
    return { n: count(does, (r) => !r.required.includes(k)), of: does.length };
  };
  const evaluation = gap("evaluation");

  // 4. 신입 가능 공고
  const newcomers = rows.filter((r) => r.newcomer);
  const open = newcomers.filter((r) => r.newcomer === "open");

  // 5. 하나를 더 갖추면
  const apps = rows.filter((r) => ["customer", "internal", "product"].includes(r.work ?? "") && r.required.length);
  const fit = (own: string[]) => count(apps, (r) => r.required.filter((k) => own.includes(k)).length / r.required.length >= FIT);
  const base = fit(BASE);
  const next = Object.keys(doc.competencies)
    .filter((k) => !BASE.includes(k))
    .map((k) => ({ key: k, label: name(k), n: fit([...BASE, k]) }))
    .sort((a, b) => b.n - a.n)
    .slice(0, 5);

  const findings: Finding[] = [
    {
      key: "work",
      value: ["", String(customer.length), ` / ${fde.length}건`],
      spoken: `${fde.length}건 중 ${customer.length}건`,
      title: "FDE 공고의 절반 가까이는 고객 회사에서 AI 앱을 만드는 일을 맡겨요",
      sub: "FDE(Forward Deployed Engineer)는 고객사의 문제를 고객과 함께 푸는 개발자예요. 나머지는 대부분 사내 자동화, 제품 설치, 모델 연구예요.",
      caption: `담당 업무를 읽은 FDE 공고 ${fde.length}건`,
      bars: works.map((w) => ({ label: w.label, n: w.n, on: w.key === "customer" })),
      note: `같은 기준으로 AX 공고는 ${byRole("ax").length}건 중 ${count(byRole("ax"), (r) => r.work === "internal")}건이 사내 업무 자동화였고, AI 에이전트 공고는 ${byRole("ai-agent").length}건 중 ${count(byRole("ai-agent"), (r) => r.work === "product")}건이 AI 제품 개발이었어요.`,
      prep: "지원하기 전에 담당 업무를 끝까지 읽고, 고객 회사에서 일하는지, 무엇을 만드는지 확인해요.",
      links: [
        ["AX 엔지니어란?", "/ax-engineer/"],
        ["담당자에게 묻고 일 적기", "/chapters/210-work-interview/"],
      ],
      examples: [
        posting("wanted:327404", "LLM이 기기 안에서 돌아가도록 크기를 줄이는 연구예요."),
        posting("wanted:397773", "고객 서버에 제품을 설치하고 운영해요."),
        posting("J037", "고객 회사에 제품을 설치하고 화면 테스트를 자동화해요."),
      ],
      all: { label: `고객 회사에서 AI 앱을 만드는 FDE 공고 ${customer.length}건`, postings: postings(customer) },
    },
    {
      key: "dev",
      value: ["", String(aiDev), ` / ${ai.length}건`],
      spoken: `${ai.length}건 중 ${aiDev}건`,
      title: "AI 개발이 필수인 공고 대부분이 백엔드, 배포 같은 개발·운영 역량도 함께 요구해요",
      sub: `LLM, RAG, 에이전트 개발을 필수로 적은 공고 ${ai.length}건 가운데 화면, 백엔드, 데이터베이스, 클라우드, 운영 중 하나라도 함께 요구한 공고예요.`,
      caption: `AI 개발이 필수인 공고 ${ai.length}건이 함께 요구하는 것`,
      bars: DEV.map((k) => ({ label: name(k), n: count(ai, (r) => r.required.includes(k)), on: true })).sort((a, b) => b.n - a.n),
      note: `한 공고가 여러 역량을 요구하면 막대마다 셌어요. 이 다섯 가지를 하나도 적지 않은 공고는 ${ai.length - aiDev}건이고, 그 가운데 ${aiOnly}건은 문제 정의와 소통도 적지 않았어요.`,
      prep: "RAG나 에이전트를 만들었다면 API 서버와 데이터베이스를 붙이고, 배포해서 다른 사람이 써 보게 해요.",
      links: [
        ["FastAPI", "/lectures/fastapi/"],
        ["Docker와 데이터베이스", "/lectures/docker-database/"],
        ["AWS와 GCP", "/lectures/aws-gcp/"],
      ],
      examples: [
        posting("remember:356398", "RAG와 에이전트에 API 서버, Docker, SQL, 운영 경험을 함께 적었어요."),
        posting("rocketpunch:159620", "LLM API와 함께 React, 데이터베이스, AWS, CI/CD를 적었어요."),
      ],
    },
    {
      key: "duties",
      value: ["", String(evaluation.n), ` / ${evaluation.of}건`],
      spoken: `${evaluation.of}건 중 ${evaluation.n}건`,
      title: "AI 결과를 평가하는 일을 맡기면서 필수 조건에는 적지 않은 공고가 많아요",
      sub: "담당 업무에 평가가 나온 공고에서 셌어요. 업무 시스템 연동과 권한·보안은 이런 공고의 비율이 더 높아요.",
      caption: "담당 업무에는 적고 필수 조건에는 적지 않은 공고",
      bars: ["evaluation", "monitoring", "integration", "security"].map((k) => ({ label: name(k), ...gap(k), on: k === "evaluation" })),
      note: `담당 업무를 읽은 공고 ${count(rows, (r) => !!r.work)}건에서 셌어요. 담당 업무에 이 네 가지가 나오는지는 한 번만 읽고 표시해서, 다른 네 가지 결과보다 덜 정확할 수 있어요.`,
      prep: "만든 AI를 어떤 질문으로 시험했고 몇 개를 맞혔는지 기록해 두면 면접에서 보여 줄 수 있어요.",
      links: [
        ["RAG 평가하기", "/chapters/151-rag-eval/"],
        ["평가를 자동으로", "/chapters/172-eval-ci/"],
        ["추적과 로그", "/chapters/171-tracing-logs/"],
      ],
      examples: [
        posting("wanted:381184", "담당 업무에 검색 품질을 평가하고 조정하는 일이 있어요."),
        posting("wanted:399298", "담당 업무에 품질 평가 체계와 데이터 접근 권한을 설계하는 일이 있어요."),
      ],
    },
    {
      key: "newcomer",
      value: ["", String(open.length), ` / ${newcomers.length}건`],
      spoken: `${newcomers.length}건 중 ${open.length}건`,
      title: "신입 가능 공고 열 건 중 여섯 건은 석사나 실무 경험이 없어도 지원할 수 있어요",
      sub: `나머지 ${newcomers.length - open.length}건은 신입을 받지만 석사, 논문, 실무 경험 가운데 하나를 요구해요.`,
      caption: `신입을 받는다고 적은 공고 ${newcomers.length}건`,
      bars: Object.entries(doc.newcomer_gates).map(([k, g]) => ({ label: g.ko, n: count(newcomers, (r) => r.newcomer === k), on: k === "open" })),
      note: `신입 가능 공고의 필수 조건에 가장 많이 나온 것은 파이썬(${count(newcomers, (r) => r.required.includes("python"))}건), 고객·비개발자 소통(${count(newcomers, (r) => r.required.includes("communication"))}건), 문제·요구사항 정의(${count(newcomers, (r) => r.required.includes("problem"))}건)였어요.`,
      prep: "직접 만든 결과물을 하나 고르고, 누가 어떤 문제를 겪었고 무엇이 나아졌는지 설명할 수 있게 준비해요.",
      links: [
        ["미니 프로젝트", "/lectures/projects/"],
        ["AI 에이전트 실무", "/lectures/ai-agent-practice/"],
      ],
      examples: [
        posting("wanted:398940", "학력과 경력은 보지 않지만 포트폴리오는 반드시 내야 해요."),
        posting("saramin:55697862", "신입 공고지만 석사 졸업이나 졸업 예정이어야 해요."),
      ],
      all: { label: `석사나 실무 경험이 없어도 되는 신입 공고 ${open.length}건`, postings: postings(open) },
    },
    {
      key: "next",
      value: [`${base} → `, String(next[0].n), "건"],
      spoken: `${base}건에서 ${next[0].n}건으로`,
      title: "일곱 가지 역량에 배포·운영 경험을 더하면 맞는 공고가 가장 많이 늘어요",
      sub: `파이썬, 백엔드 등 일곱 가지를 갖췄다고 보고, AI 앱을 만드는 공고 ${apps.length}건 중 필수 역량의 4분의 3 이상을 채우는 공고를 셌어요.`,
      caption: "일곱 가지에 하나를 더 갖췄을 때 필수 역량이 맞는 공고",
      bars: [...next.map((b, i) => ({ label: b.label, n: b.n, on: i === 0 })), { label: "일곱 가지만", n: base }],
      note: `일곱 가지는 파이썬, 화면 개발, 백엔드, SQL, LLM·RAG, 에이전트, AI 코딩 도구예요. ${apps.length}건은 고객 현장 개발, 사내 업무 자동화, AI 제품 개발 공고를 합한 수예요. 연차, 학력, 근무 조건은 계산에 넣지 않았으니 합격 가능성으로 읽지 마세요.`,
      prep: "만든 앱을 배포해 며칠이라도 운영하고, 생긴 오류와 고친 방법을 적어 둬요.",
      links: [
        ["배포 준비", "/chapters/209-fastapi-deploy-ready/"],
        ["컨테이너로 배포하기", "/chapters/197-cloud-deploy/"],
        ["테스트부터 배포까지 자동으로", "/chapters/217-fastapi-ci/"],
      ],
      examples: [],
    },
  ];

  const dates = [...new Set(rows.map((r) => r.read_at))].sort();
  const last = dates.at(-1)!;
  return {
    findings,
    total: rows.length,
    closed: count(rows, (r) => r.closed),
    agreement: doc.work_type_agreement,
    readOn: dateKo(last),
    readLast: count(rows, (r) => r.read_at === last),
    earlier: [dateKo(dates[0]), dateKo(dates.at(-2)!)],
    unread: count(rows, (r) => !r.work),
    classifiedOn: dateKo(doc.classified_at),
  };
}
