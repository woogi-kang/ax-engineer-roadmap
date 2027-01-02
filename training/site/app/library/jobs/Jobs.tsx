"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ArrowUpRight, ChevronDown, ChevronRight, Search } from "lucide-react";
import type { Job } from "@/lib/hiring";
import { lastDay, OTHER_REGIONS, placeText, regionOf, REGIONS, statusOn, todayKst } from "@/lib/hiring-view";
import type { library } from "@/lib/library";
import type { projects } from "@/lib/ax";
import styles from "./jobs.module.css";

type Role = "ax" | "ai-agent" | "fde";
const practice: Record<Role, { project: (typeof projects)[number]["slug"]; title: string }> = {
  ax: { project: "report", title: "중복 주문을 걸러 일일 보고서 만들기" },
  "ai-agent": { project: "support", title: "고객 문의에 자동으로 답할 범위 정하기" },
  fde: { project: "intranet", title: "직원 권한에 맞춰 사내 규정 검색하기" },
};
const statuses: Record<string, string> = { open: "모집 중", application: "지원 표시", closed: "마감", unknown: "미확인" };
type Month = ReturnType<typeof library>["hiring"][number] & { source: string };
type Supplement = ReturnType<typeof library>["supplement"];
type Labels = { roles: Record<string, string>; tags: Record<string, string> };

/** 화면에 보이는 공고. found는 확인한 날의 모집 상태이고, status는 오늘 날짜로 다시 정한 상태예요. */
type Shown = Job & { found: string };
const place = (p: Job) => regionOf(p.location);

/** 공고마다 다르게 적힌 경력 조건을 최소 연차로 묶어요. 신입을 받는 공고가 먼저예요. */
const EXP = ["신입 가능", "경력 무관", "최소 1~3년", "최소 4~7년", "최소 8년 이상", "연차 안 적힘", "미확인"];
const expOf = (p: Job) => {
  const t = (p.experience || "").trim();
  if (!t || t === "미확인") return "미확인";
  if (t.includes("신입")) return "신입 가능";
  if (t.includes("무관")) return "경력 무관";
  const y = Number(/(\d+)\s*(?:년|\+|~|-|–|years?)/.exec(t)?.[1] ?? 0);
  return !y ? "연차 안 적힘" : y <= 3 ? "최소 1~3년" : y <= 7 ? "최소 4~7년" : "최소 8년 이상";
};

/** 2026-11-27 → 2026년 11월 27일 */
const dateKo = (d?: string) => (d ? d.replace(/^(\d{4})-0?(\d+)-0?(\d+)$/, "$1년 $2월 $3일") : "");

/* 줄에 적는 짧은 글. 원문 값은 "자세한 내용"에 그대로 있어요. */
const expText = (p: Job) =>
  (p.experience ?? "")
    .replace(/^경력 (?=\d)/, "")
    .replace(/년이상/, "년 이상")
    .replace("신입·경력", "신입, 경력")
    .replace("경력무관", "경력 무관") || "-";
const titleText = (p: Job) => {
  const m = /^\[([^\]]+)\]\s*(.+)$/.exec(p.title);
  return m && p.company.includes(m[1]) ? m[2] : p.title;
};
/** 마감 칸. 해가 바뀐 뒤에도 헷갈리지 않게 연도까지 적어요. */
function dueText(p: Shown) {
  const day = dateKo(lastDay(p.deadline) ?? undefined);
  if (p.status === "closed") return day && p.found !== "closed" ? `${day} 마감` : "마감";
  if (p.status !== "open" && p.status !== "application") return statuses[p.status] ?? "";
  if (day) return day;
  return p.deadline === "rolling" ? "상시" : p.deadline ? "원문 확인" : "안 적힘";
}

type Bar = { key: string; label: string; n: number };
/** 가로 막대. 가장 많은 값이 끝까지 차고, 누르면 그 공고만 보여요. */
function Bars({ title, bars, picked, onPick }: { title: string; bars: Bar[]; picked: string; onPick: (key: string) => void }) {
  const max = Math.max(1, ...bars.map((b) => b.n));
  return (
    <section>
      <h3>{title}</h3>
      <ul className="lb-bars">
        {bars.map((b) => (
          <li key={b.key}>
            <button type="button" className="lb-bar" aria-pressed={picked === b.key} data-dim={picked && picked !== b.key ? "" : undefined} onClick={() => onPick(picked === b.key ? "" : b.key)}>
              <span>{b.label}</span>
              <i>
                <i style={{ width: `${((b.n / max) * 100).toFixed(1)}%` }} />
              </i>
              <b>{b.n}</b>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

/** 공고의 자세한 내용. "자세한 내용 함께 보기"를 켜면 줄 아래에 나와요. */
function Detail({ job, roles, tags }: { job: Shown } & Labels) {
  const extra = job.follow_up;
  const sources = extra?.cross_sources ?? job.crossSources ?? [];
  const lines: [string, React.ReactNode][] = [
    ["직무", [roles[job.role], job.family, job.relevance && `관련도 ${job.relevance}`].filter(Boolean).join(" · ")],
    ["조건", [job.location !== "미확인" && job.location, job.experience, job.employment !== "미확인" && job.employment, ...job.tags.map((t) => tags[t] ?? t)].filter(Boolean).join(" · ")],
    ["공고 태그", job.requiredSkills?.join(", ")],
    ["있으면 좋은 기술", job.preferredSkills?.join(", ")],
    ["하는 일", job.responsibilities],
    ["모집", [job.status === job.found ? statuses[job.status] : `마감일 지남(확인한 날에는 ${statuses[job.found]})`, job.deadline && `마감 ${job.deadline === "rolling" ? "상시 채용" : job.deadline.replace(/ *; */g, " · ")}`, job.published && `게시 ${job.published}`, `${job.checked} 확인`].filter(Boolean).join(" · ")],
    ["확인한 내용", job.evidence],
    ["메모", job.note?.replace(/ *; */g, " · ")],
    ["다시 확인", extra && `${extra.checked_at} ${extra.evidence ?? ""} · 마감 조건 ${extra.deadline ?? "없음"} · ${extra.id}`],
    [
      "다른 출처",
      sources.length > 0 &&
        sources.map((x) =>
          x.startsWith("https://") ? (
            <a key={x} className="lk" href={x} target="_blank" rel="noopener noreferrer">
              {new URL(x).hostname.replace(/^www\./, "")}
            </a>
          ) : (
            <span key={x}>{x}</span>
          ),
        ),
    ],
    ["번호", [job.id, job.signal_id && `직무 해설 ${job.signal_id}`].filter(Boolean).join(" · ")],
  ];
  return (
    <dl className={styles.detail}>
      {lines
        .filter(([, v]) => v)
        .map(([k, v]) => (
          <div key={k}>
            <dt>{k}</dt>
            <dd>{v}</dd>
          </div>
        ))}
    </dl>
  );
}

function Listing({ job, roles, tags, full }: { job: Shown; full: boolean } & Labels) {
  const due = dueText(job);
  const where = placeText(job.location);
  const body = (
    <>
      <span className="tx">
        <b>{titleText(job)}</b>
        <span>
          {job.company.replace(/㈜|\(주\)/g, "")}
          {where && <span className="lb-m"> · {where}</span>}
          {!job.url && ` · ${job.removed ? "원문 삭제" : "원문 주소 모름"}`}
        </span>
      </span>
      <span className={`${styles.c1} lb-d`}>{roles[job.role]}</span>
      <span className={`${styles.c2} lb-d`}>{where || "-"}</span>
      <span className={`${styles.c3} lb-d`}>{expText(job)}</span>
      <span className={styles.c4}>
        {due}
        {/일$/.test(due) && <span className="lb-d">까지</span>}
      </span>
      {job.url ? <ArrowUpRight className="lb-out lb-d" aria-hidden="true" /> : <span className={`${styles.c5} lb-d`} />}
    </>
  );
  return (
    <li data-id={job.id}>
      {job.url ? (
        <a className="row" href={job.url} target="_blank" rel="noopener noreferrer">
          {body}
        </a>
      ) : (
        <div className="row">{body}</div>
      )}
      {full && <Detail job={job} roles={roles} tags={tags} />}
    </li>
  );
}

/** 처음 보이는 건수와 "더 보기"를 누를 때 늘어나는 건수 */
const FIRST = 8;
const STEP = 50;
/** 막대로 보여 주는 지역 수. 나머지는 하나로 묶어요. */
const TOP = 3;

type Props = Labels & {
  months: Month[];
  supplement: Supplement;
  additionsSource: string;
  /** 사이트를 만든 날. 화면이 열리면 접속한 날짜로 바꿔요 */
  builtOn: string;
  children: React.ReactNode;
};

export default function Jobs({ months, supplement, additionsSource, builtOn, roles: monthlyRoles, tags, children }: Props) {
  const latest = months[0]?.month ?? "all";
  const [today, setToday] = useState(builtOn);
  const [view, setView] = useState(latest);
  const [role, setRole] = useState("");
  const [status, setStatus] = useState("");
  const [skill, setSkill] = useState("");
  const [exp, setExp] = useState("");
  const [query, setQuery] = useState("");
  const [region, setRegion] = useState("");
  const [deep, setDeep] = useState(false);
  const [full, setFull] = useState(false);
  const [limit, setLimit] = useState(FIRST);
  const initialized = useRef(false);
  const { added, examples } = supplement;
  // 확인한 날 모집 중이던 공고도 마감일이 지나면 마감으로 바꿔요
  const dated = useMemo(() => (job: Job): Shown => ({ ...job, found: job.status, status: statusOn(job, today) }), [today]);
  const all = useMemo(() => {
    const historical = months
      .flatMap((m) => m.postings)
      .map((job) => {
        const update = job.follow_up;
        if (!update) return job;
        return {
          ...job,
          checked: update.checked_at,
          deadline: update.deadline ?? "",
          status: update.status,
          note: `${job.checked} 월간 조사에서 확인한 마감일은 ${job.deadline}이었어요.`,
        };
      });
    return [...added, ...historical, ...examples].map(dated).sort((a, b) => b.checked.localeCompare(a.checked));
  }, [added, months, examples, dated]);
  const extraMonths = useMemo(() => {
    const known = new Set(months.map((m) => m.month));
    const keys = [...new Set(all.map((j) => j.checked.slice(0, 7)).filter((k) => /^\d{4}-\d{2}$/.test(k) && !known.has(k)))].sort((a, b) =>
      b.localeCompare(a),
    );
    return keys.map((key) => ({
      key,
      name: `${key.slice(0, 4)}년 ${Number(key.slice(5))}월`,
      postings: all.filter((j) => j.checked.startsWith(key)),
    }));
  }, [all, months]);
  // 달마다 모은 목록을 앞에, 따로 더 모은 달과 전체를 뒤에 둬요
  const views = useMemo(
    () => [
      ...months.map((m) => ({ key: m.month, name: `${m.month.slice(0, 4)}년 ${Number(m.month.slice(5))}월`, count: m.postings.length })),
      ...extraMonths.map((m) => ({ key: m.key, name: `${Number(m.key.slice(5))}월 추가 수집`, count: m.postings.length })),
      { key: "all", name: "전체", count: all.length },
    ],
    [all.length, extraMonths, months],
  );
  // 날짜가 바뀌어도 그대로인 값이라, 주소를 읽는 효과가 다시 돌지 않아요
  const viewKeys = views.filter((v) => v.count > 0).map((v) => v.key).join();
  const month = months.find((m) => m.month === view);
  const extraMonth = extraMonths.find((m) => m.key === view);
  const jobs = useMemo(() => {
    if (!month) return extraMonth ? extraMonth.postings : all;
    // 나중에 다시 확인한 공고는 그때의 마감일과 상태를 써요
    return month.postings.map((job) => dated(job.follow_up ? { ...job, deadline: job.follow_up.deadline ?? "", status: job.follow_up.status } : job));
  }, [month, extraMonth, all, dated]);
  const closed = jobs.filter((p) => p.status === "closed").length;
  // 처음에는 마감된 공고를 빼고 보여 줘요. all이면 모두, 상태를 고르면 그 상태만이에요
  const inStatus = (p: Shown) => (status === "all" ? true : status ? p.status === status : p.status !== "closed");
  const roles: Record<string, string> = { ...monthlyRoles, "ai-agent": "AI 에이전트", ...(month ? {} : { other: "기타" }) };
  const exercise = role === "ax" || role === "ai-agent" || role === "fde" ? practice[role] : undefined;
  const statusCounts = Object.entries(statuses)
    .map(([key, name]) => ({
      key,
      name,
      count: jobs.filter((p) => p.status === key).length,
    }))
    .filter((s) => s.count);
  const sources = month?.platforms.filter((p) => p.collected).map((p) => p.name).join(", ");
  const tagSummary = Object.entries(tags).flatMap(([key, name]) => {
    const count = jobs.filter((p) => p.tags.includes(key)).length;
    return count ? [`${name} ${count}건`] : [];
  });
  const live = jobs.filter(inStatus);
  // 지역은 지금 보는 공고에서 많은 순서이고, 해외, 원격, 기타는 맨 뒤예요. 숫자가 같으면 시·도 순서를 따라요.
  // 고른 지역은 공고가 모두 마감돼도 선택 칸에 남겨 둬요.
  const count = (name: string) => live.filter((p) => place(p) === name).length;
  const known = REGIONS.filter((name) => count(name) > 0);
  const regions = [...known.filter((x) => !OTHER_REGIONS.includes(x)).sort((a, b) => count(b) - count(a)), ...known.filter((x) => OTHER_REGIONS.includes(x))];
  if (REGIONS.includes(region) && !regions.includes(region)) regions.push(region);
  const top = regions.slice(0, TOP);
  const inRegion = (p: Job) => !region || (region === "rest" ? !top.includes(place(p)) : place(p) === region);
  const words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const fits = (p: Shown) => {
    if (!inRegion(p) || (role && p.role !== role) || (skill && !p.requiredSkills?.includes(skill)) || (exp && expOf(p) !== exp)) return false;
    const text = [
      p.id,
      p.company,
      p.title,
      roles[p.role],
      p.location,
      p.experience,
      p.employment,
      p.checked,
      p.family,
      p.level,
      p.relevance,
      p.signal_id,
      p.organization_id,
      p.follow_up?.id,
      p.responsibilities,
      ...(p.requiredSkills ?? []),
      ...(p.preferredSkills ?? []),
    ]
      .join(" ")
      .toLowerCase();
    return words.every((word) => text.includes(word));
  };
  const results = live.filter(fits);
  /** 고른 조건에는 맞지만 마감돼서 뺀 공고 */
  const hiddenClosed = status ? 0 : jobs.filter((p) => p.status === "closed" && fits(p)).length;
  const shown = results.slice(0, limit);

  // 그림마다 자기 조건만 빼고 나머지 고른 조건으로 다시 세요.
  const pool = (own: "role" | "exp" | "skill" | "region") =>
    live.filter((p) => (own === "role" || !role || p.role === role) && (own === "exp" || !exp || expOf(p) === exp) && (own === "skill" || !skill || p.requiredSkills?.includes(skill)) && (own === "region" || inRegion(p)));
  const roleBars = Object.entries(roles)
    .map(([key, label]) => ({ key, label, n: pool("role").filter((p) => p.role === key).length }))
    .filter((b) => b.n);
  const byRegion = pool("region");
  const regionBars = [
    ...top.map((name) => ({ key: name, label: name, n: byRegion.filter((p) => place(p) === name).length })),
    { key: "rest", label: "나머지", n: byRegion.filter((p) => !top.includes(place(p))).length },
  ].filter((b) => b.n);
  const byExp = pool("exp");
  const expBars = EXP.map((label) => ({ key: label, n: byExp.filter((p) => expOf(p) === label).length })).filter((b) => b.n);
  const newbie = expBars.find((b) => b.key === EXP[0])?.n ?? 0;
  const skillCount = new Map<string, number>();
  for (const p of pool("skill")) for (const x of new Set(p.requiredSkills ?? [])) skillCount.set(x, (skillCount.get(x) ?? 0) + 1);
  const skills = [...skillCount].sort((a, b) => b[1] - a[1]).slice(0, 12);
  if (skill && !skills.some(([x]) => x === skill)) skills.push([skill, skillCount.get(skill) ?? 0]);
  const dirty = !!(role || region || (status && status !== "all") || skill || exp || query.trim());
  const extra = all.length - views.slice(0, -1).reduce((sum, v) => sum + v.count, 0);

  useEffect(() => setToday(todayKst()), []);

  useEffect(() => {
    initialized.current = false;
    const sp = new URLSearchParams(window.location.search);
    const v = sp.get("view") ?? "";
    const validView = viewKeys.split(",").includes(v) ? v : latest;
    const r = sp.get("role") ?? "";
    const isMonthly = months.some((m) => m.month === validView);
    const validRole = r === "ax" || r === "ai-agent" || r === "fde" || (!isMonthly && r === "other") ? r : "";
    const s = sp.get("status") ?? "";
    const validStatus = s === "all" || s in statuses ? s : "";
    setView(validView);
    setRole(validRole);
    setStatus(validStatus);
    setSkill(sp.get("skill") ?? "");
    setExp(EXP.includes(sp.get("exp") ?? "") ? sp.get("exp")! : "");
    const reg = sp.get("region") ?? "";
    setRegion(reg === "rest" || REGIONS.includes(reg) ? reg : "");
    setQuery(sp.get("q") ?? "");
    if ((validStatus && validStatus !== "all") || ["skill", "exp", "q"].some((x) => sp.get(x))) setDeep(true);
  }, [viewKeys, months, latest]);

  useEffect(() => {
    if (!initialized.current) {
      initialized.current = true;
      return;
    }
    const u = new URL(window.location.href);
    if (view !== latest) u.searchParams.set("view", view);
    else u.searchParams.delete("view");
    if (role) u.searchParams.set("role", role);
    else u.searchParams.delete("role");
    if (status) u.searchParams.set("status", status);
    else u.searchParams.delete("status");
    if (skill) u.searchParams.set("skill", skill);
    else u.searchParams.delete("skill");
    if (exp) u.searchParams.set("exp", exp);
    else u.searchParams.delete("exp");
    if (region) u.searchParams.set("region", region);
    else u.searchParams.delete("region");
    if (query.trim()) u.searchParams.set("q", query.trim());
    else u.searchParams.delete("q");
    history.replaceState(history.state, "", u);
  }, [view, role, region, status, skill, exp, query, latest]);

  useEffect(() => {
    const [key, n] = JSON.parse(sessionStorage.getItem("jobs-limit") ?? "[]") as [string?, number?];
    setLimit(key === window.location.search && n ? n : FIRST);
  }, [view, role, region, status, skill, exp, query]);

  // 새로 나온 첫 공고로 초점을 옮기고, 돌아왔을 때 같은 자리를 볼 수 있게 개수를 남겨요.
  function grow(n: number) {
    const from = limit;
    setLimit(n);
    sessionStorage.setItem("jobs-limit", JSON.stringify([window.location.search, n]));
    requestAnimationFrame(() => document.querySelectorAll<HTMLElement>("#job-list li[data-id]")[from]?.querySelector<HTMLElement>("a")?.focus({ preventScroll: true }));
  }

  function clearFilters() {
    setQuery("");
    setRole("");
    setRegion("");
    setStatus("");
    setSkill("");
    setExp("");
    setLimit(FIRST);
  }

  return (
    <>
      <h2 className={styles.head}>월별 공고</h2>
      <div className="lb-months">
        <div className="fchips" id="job-months" role="group" aria-label="수집 월과 범위">
          {views
            .filter((v) => v.count)
            .map((v) => (
              <button
                type="button"
                key={v.key}
                value={v.key}
                aria-pressed={v.key === view}
                onClick={() => {
                  setView(v.key);
                  clearFilters();
                }}
              >
                {v.name}
              </button>
            ))}
        </div>
      </div>

      <div className={styles.total}>
        <h3>
          공고 <span role="status">{results.length}건</span>
        </h3>
        {dirty && (
          <button type="button" className="lf-x" onClick={clearFilters}>
            조건 지우기
          </button>
        )}
        {closed > 0 && (!status || status === "all") && (
          <button type="button" className={`lf-x ${styles.past}`} onClick={() => setStatus(status ? "" : "all")}>
            {status ? `마감 ${closed}건 빼고 보기` : `마감 ${closed}건도 보기`}
          </button>
        )}
      </div>
      <div className={styles.bars}>
        <Bars title="직무" bars={roleBars} picked={role} onPick={(x) => setRole(x)} />
        <Bars title="지역" bars={regionBars} picked={region} onPick={setRegion} />
      </div>

      <section className="sec" aria-labelledby="job-heading">
        <div className="sh">
          <h2 id="job-heading">공고 보기</h2>
          <button type="button" className="lf-more" aria-expanded={deep} onClick={() => setDeep(!deep)}>
            자세히 고르기
            <ChevronDown aria-hidden="true" />
          </button>
        </div>
        <div className={styles.picks}>
          <select className="sel" aria-label="직무" value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="">모든 직무</option>
            {Object.entries(roles)
              .filter(([key]) => jobs.some((p) => p.role === key))
              .map(([key, name]) => (
                <option key={key} value={key}>
                  {name}
                </option>
              ))}
          </select>
          <select className="sel" aria-label="지역" value={region} onChange={(e) => setRegion(e.target.value)}>
            <option value="">모든 지역</option>
            {regions.map((name) => (
              <option key={name} value={name}>
                {name}
              </option>
            ))}
            {regions.length > TOP && <option value="rest">나머지 지역</option>}
          </select>
        </div>
        <div className={`lf-deep ${styles.deep}`} hidden={!deep}>
          <label className="search-in">
            <Search aria-hidden="true" />
            <input type="search" placeholder="회사, 공고, 태그로 찾기" aria-label="회사, 공고, 태그로 찾기" value={query} onChange={(e) => setQuery(e.target.value)} />
          </label>
          <select className="sel" aria-label="경력" value={exp} onChange={(e) => setExp(e.target.value)}>
            <option value="">모든 경력</option>
            {expBars.map((b) => (
              <option key={b.key} value={b.key}>
                {b.key} {b.n}건
              </option>
            ))}
          </select>
          {skills.length > 0 && (
            <select className="sel" aria-label="많이 붙은 공고 태그" value={skill} onChange={(e) => setSkill(e.target.value)}>
              <option value="">모든 태그</option>
              {skills.map(([x, n]) => (
                <option key={x} value={x}>
                  {x} {n}건
                </option>
              ))}
            </select>
          )}
          <select className="sel" aria-label="모집 상태" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">마감된 공고 빼기</option>
            <option value="all">모든 모집 상태</option>
            {statusCounts.map(({ key, name, count }) => (
              <option key={key} value={key}>
                {name} {count}건
              </option>
            ))}
          </select>
          <button type="button" className="btn" aria-pressed={full} onClick={() => setFull(!full)}>
            {full ? "자세한 내용 접기" : "자세한 내용 함께 보기"}
          </button>
          <p className="lb-hint">
            {byExp.length}건 가운데 {newbie}건은 신입도 지원할 수 있어요. 지원 표시는 확인한 날 지원 단추가 보였다는 뜻이에요.
          </p>
        </div>
        {exercise && (
          <Link className="lb-more" href={`/ax/projects/${exercise.project}/#practice`}>
            {roles[role]} 연습: {exercise.title}
            <ChevronRight aria-hidden="true" />
          </Link>
        )}

        <div className={styles.cols} aria-hidden="true">
          <span>공고</span>
          <span className={styles.c1}>직무</span>
          <span className={styles.c2}>지역</span>
          <span className={styles.c3}>경력</span>
          <span className={styles.c4}>마감</span>
          <span className={styles.c5} />
        </div>
        <ul className={`rows ${styles.list}`} id="job-list">
          {shown.map((job) => (
            <Listing job={job} roles={roles} tags={tags} full={full} key={job.id} />
          ))}
        </ul>
        {results.length > limit && (
          <div className={styles.pager}>
            <button type="button" className="btn lb-b48" onClick={() => grow(limit + STEP)}>
              더 보기
            </button>
            {limit > FIRST && (
              <button type="button" className="btn lb-b48" onClick={() => grow(results.length)}>
                전체 보기
              </button>
            )}
          </div>
        )}
        {!results.length && (
          <div className={styles.empty}>
            <p>{hiddenClosed > 0 ? "조건에 맞는 공고가 모두 마감됐어요." : "조건에 맞는 공고가 없어요."}</p>
            <button type="button" className="btn" onClick={hiddenClosed > 0 ? () => setStatus("all") : clearFilters}>
              {hiddenClosed > 0 ? `마감된 공고 ${hiddenClosed}건 보기` : "조건 지우기"}
            </button>
          </div>
        )}
        <p className={`lb-hint ${styles.foot}`}>
          막대를 누르면 그 공고만 보여요.{" "}
          {month ? `${sources}에서 ${dateKo(month.checked)}에 모았어요.` : `${dateKo(jobs.at(-1)?.checked)}부터 ${dateKo(jobs[0]?.checked)}까지 확인했어요.`} 마감일이 지난 공고는 오늘 날짜를 기준으로 뺐어요. 지금도 뽑는지는 원문에서 확인해요.
        </p>
      </section>

      <div className="lb-folds sec">
        <details className="lb-fold">
          <summary>
            <span>어떻게 모았나요</span>
            <ChevronRight aria-hidden="true" />
          </summary>
          <div className={styles.method}>
            <p>
              {month ? `${month.from}부터 ${month.to}까지 올라온 공고예요.` : "국내와 해외 공고예요."}
              {view === "all" && extra > 0 && ` 달마다 모은 목록에 없는 공고 ${extra}건도 들어 있어요.`}
            </p>
        {month ? (
          <>
            <p>
              국내 근무 공고를 모았어요. 접수 시작일이 없으면 공고 번호로 기간을 추정했어요. 범위 밖 {month.excluded}건과
              보류 {month.held}건은 뺐어요.
            </p>
            <p>
              공고 제목에서 FDE, AI Agent 순으로 직무를 구분하고 나머지는 AX로 분류했어요. 고용 형태는 첫 번째 표기를
              사용했어요.
            </p>
            <p>검색어는 {month.queries.join(", ")}예요.</p>
            <ul>
              {month.platforms.map((p) => (
                <li key={p.name}>
                  <b>
                    {p.name} · {p.collected ? "수집" : "미수집"}
                  </b>{" "}
                  {p.note}
                </li>
              ))}
            </ul>
          </>
        ) : (
          <>
            {view === "all" && (
              <p>
                월별 공고 {all.length - added.length - examples.length}건, 추가 수집 {added.length}건, 직무 해설 단독 공고{" "}
                {examples.length}건을 합쳤어요. 같은 공고 번호는 한 번만 셌어요.
              </p>
            )}
            <p>
              추가 수집분은 확인일순으로 정리했어요. 보류 {supplement.held}건과 미채택 {supplement.excluded}건은 목록에서
              뺐어요. 월간 통계는 국내 근무 공고의 접수 시작일을 기준으로 집계해요.
            </p>
            <p>
              지원 표시는 확인 당시에 지원 버튼이나 접수 경로가 보였다는 뜻이에요. 공고만 공개된 경우에는 접수 여부를
              미확인으로 표시했어요.
            </p>
            <p>
              추가 공고는 제목과 직무군을 보고 FDE, AI Agent, AX 순으로 분류했어요. 세 직무에 속하지 않거나 직무를 알 수
              없으면 기타로 표시해요.
            </p>
          </>
        )}
        <p>아래 표는 오늘 날짜를 기준으로 셌어요. 마감일이 지난 공고는 확인한 날에 모집 중이었어도 마감으로 봤어요.</p>
        <p>재게시와 프로젝트 공고가 섞여 있어요. 이 건수만으로 채용 시장의 규모나 증감을 판단하기는 어려워요.</p>
        {tagSummary.length > 0 && <p>{tagSummary.join(" · ")}</p>}
        <div className="tw">
          <table>
            <thead>
              <tr>
                <th>직무</th>
                {statusCounts.map(({ key, name }) => (
                  <th key={key}>{name}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {Object.entries(roles).map(([key, name]) => (
                <tr key={key}>
                  <th scope="row">{name}</th>
                  {statusCounts.map(({ key: st }) => (
                    <td key={st}>{jobs.filter((p) => p.role === key && p.status === st).length}건</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
            <p>{month ? <a className="lk" href={month.source}>이 달의 원자료</a> : <a className="lk" href={additionsSource}>추가로 모은 원자료</a>}</p>
            {children}
          </div>
        </details>
      </div>
    </>
  );
}
