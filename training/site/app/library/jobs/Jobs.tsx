"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ChevronDown, ChevronRight, Search } from "lucide-react";
import type { Job } from "@/lib/hiring";
import type { library } from "@/lib/library";
import type { projects } from "@/lib/ax";
import styles from "./jobs.module.css";

type Role = "ax" | "ai-agent" | "fde";
const practice: Record<Role, { project: typeof projects[number]["slug"]; title: string }> = {
  ax: { project: "report", title: "중복 주문을 걸러 일일 보고서 만들기" },
  "ai-agent": { project: "support", title: "고객 문의에 자동으로 답할 범위 정하기" },
  fde: { project: "intranet", title: "직원 권한에 맞춰 사내 규정 검색하기" },
};
const statuses: Record<string, string> = { open: "모집 중", application: "지원 표시", closed: "마감", unknown: "미확인" };
type Month = ReturnType<typeof library>["hiring"][number] & { source: string };
type Supplement = ReturnType<typeof library>["supplement"];
type Labels = { roles: Record<string, string>; tags: Record<string, string> };

function Breakdown({ title, items, limit = 3 }: { title: string; items: string[]; limit?: number }) {
  const counts = new Map<string, number>();
  for (const item of items) counts.set(item, (counts.get(item) ?? 0) + 1);
  const unknown = counts.get("미확인");
  counts.delete("미확인");
  const rows = [...counts].sort((a, b) => b[1] - a[1]).slice(0, limit);
  return (
    <div>
      <h2>{title}{unknown && <small>미확인 {unknown}건</small>}</h2>
      <dl>
        {rows.map(([label, n]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>
              <span aria-hidden><i style={{ width: `${n / items.length * 100}%` }} /></span>
              {n}건
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

function Listing({ job, roles, tags, monthly }: { job: Job; monthly: boolean } & Labels) {
  const deadline = job.deadline === "rolling" ? "상시 채용" : job.deadline.replace(/ *; */g, " · ");
  const monthlyDeadline = job.deadline === "rolling" ? deadline : `마감일 ${deadline || "미확인"}`;
  const extra = job.follow_up;
  const sources = extra?.cross_sources ?? job.crossSources ?? [];
  const showDetails = job.family || job.evidence || job.note || extra || sources.length > 0 || job.signal_id;
  return (
    <li data-id={job.id}>
      <span className={styles.role}>{roles[job.role]}</span>
      <div>
        {job.url ? <a href={job.url} target="_blank" rel="noopener noreferrer">
          {job.title}
        </a> : <strong>{job.title} <small>{job.removed ? "원문 삭제" : "원문 주소 미확인"}</small></strong>}
        <p>
          <b>{job.company}</b>
          {job.location !== "미확인" && <span>{job.location}</span>}
          {job.experience && <span>{job.experience}</span>}
          {job.level && !job.experience?.includes(job.level) && <span>{job.level}</span>}
          {job.employment !== "미확인" && <span>{job.employment}</span>}
          {job.tags.map((tag) => <span key={tag}>{tags[tag] ?? tag}</span>)}
        </p>
        {!monthly && deadline && <p>마감 조건 {deadline}</p>}
        {!monthly && !showDetails && <small className={styles.id}>{job.id}</small>}
        {showDetails && <details className={styles.evidence}>
          <summary>확인 내용과 출처</summary>
          <p>{job.id}{job.signal_id && ` · 직무 해설 ${job.signal_id}`}</p>
          {job.family && <p>{job.family}{job.relevance && ` · 관련도 ${job.relevance}`}</p>}
          {job.published && <p>게시일 {job.published}</p>}
          {job.evidence && <p>{job.evidence}</p>}
          {job.note && <p>{job.note.replace(/ *; */g, " · ")}</p>}
          {extra && <p>{extra.checked_at} {extra.evidence} · 마감 조건 {extra.deadline} · {extra.id}</p>}
          {sources.length > 0 && <p>교차 출처 {sources.map((source) =>
            source.startsWith("https://") ? <a key={source} href={source} target="_blank" rel="noopener noreferrer">
              {new URL(source).hostname.replace(/^www\./, "")}
            </a> : <span key={source}>{source}</span>
          )}</p>}
        </details>}
      </div>
      <div className={styles.date}>
        {monthly ? <>
          <span>{job.status === "open" ? monthlyDeadline : statuses[job.status]}</span>
          {job.status !== "open" && deadline && <small>{monthlyDeadline}</small>}
          <small>{job.id}</small>
        </> : <>
          <span>{job.status === "open" ? "당시 모집 중" : statuses[job.status]}</span>
          <time dateTime={job.checked}>{job.checked} 확인</time>
        </>}
      </div>
    </li>
  );
}

type Props = Labels & {
  months: Month[];
  supplement: Supplement;
  additionsSource: string;
  children: React.ReactNode;
};

const PAGE_SIZE = 50;

export default function Jobs({ months, supplement, additionsSource, roles: monthlyRoles, tags, children }: Props) {
  const [view, setView] = useState("all");
  const [role, setRole] = useState("");
  const [status, setStatus] = useState("");
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(PAGE_SIZE);
  const initialized = useRef(false);
  const { added, examples } = supplement;
  const all = useMemo(() => {
    const historical = months.flatMap((m) => m.postings).map((job) => {
      const update = job.follow_up;
      if (!update) return job;
      return {
        ...job, checked: update.checked_at, deadline: update.deadline ?? "", status: update.status,
        note: `${job.checked} 월간 조사에서 확인한 마감일은 ${job.deadline}이었어요.`,
      };
    });
    return [...added, ...historical, ...examples].sort((a, b) => b.checked.localeCompare(a.checked));
  }, [added, months, examples]);
  const views = useMemo(
    () => [
      { key: "all", name: "전체", count: all.length },
      { key: "added", name: "추가 수집", count: added.length },
      { key: "examples", name: "직무 해설", count: examples.length },
      ...months.map((m) => ({ key: m.month, name: `${m.month.slice(0, 4)}년 ${Number(m.month.slice(5))}월`, count: m.postings.length })),
    ],
    [all.length, added.length, examples.length, months],
  );
  const month = months.find((m) => m.month === view);
  const jobs = month ? month.postings : view === "added" ? added : view === "examples" ? examples : all;
  const roles: Record<string, string> = month ? monthlyRoles : { ...monthlyRoles, other: "기타" };
  const exercise = role === "ax" || role === "ai-agent" || role === "fde" ? practice[role] : undefined;
  const statusCounts = Object.entries(statuses).map(([key, name]) => ({
    key, name, count: jobs.filter((p) => p.status === key).length,
  })).filter((s) => s.count);
  const sources = month?.platforms.filter((p) => p.collected).map((p) => p.name).join(", ");
  const tagSummary = Object.entries(tags).flatMap(([key, name]) => {
    const count = jobs.filter((p) => p.tags.includes(key)).length;
    return count ? [`${name} ${count}건`] : [];
  });
  const words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const results = jobs.filter((p) => {
    if ((role && p.role !== role) || (status && p.status !== status)) return false;
    const text = [p.id, p.company, p.title, roles[p.role], p.location, p.experience, p.employment, p.checked,
      p.family, p.level, p.relevance, p.signal_id, p.organization_id, p.follow_up?.id].join(" ").toLowerCase();
    return words.every((word) => text.includes(word));
  });
  const shown = results.slice(0, limit);

  useEffect(() => {
    initialized.current = false;
    const sp = new URLSearchParams(window.location.search);
    const v = sp.get("view") ?? "";
    const validView = views.some((item) => item.key === v && item.count > 0) ? v : "all";
    const r = sp.get("role") ?? "";
    const isMonthly = months.some((m) => m.month === validView);
    const validRole = r === "ax" || r === "ai-agent" || r === "fde" || (!isMonthly && r === "other") ? r : "";
    const s = sp.get("status") ?? "";
    const validStatus = s in statuses ? s : "";
    setView(validView);
    setRole(validRole);
    setStatus(validStatus);
    setQuery(sp.get("q") ?? "");
  }, [views]);

  useEffect(() => {
    if (!initialized.current) {
      initialized.current = true;
      return;
    }
    const u = new URL(window.location.href);
    if (view && view !== "all") u.searchParams.set("view", view);
    else u.searchParams.delete("view");
    if (role) u.searchParams.set("role", role);
    else u.searchParams.delete("role");
    if (status) u.searchParams.set("status", status);
    else u.searchParams.delete("status");
    if (query.trim()) u.searchParams.set("q", query.trim());
    else u.searchParams.delete("q");
    history.replaceState(history.state, "", u);
  }, [view, role, status, query]);

  useEffect(() => {
    setLimit(PAGE_SIZE);
  }, [view, role, status, query]);

  function clearFilters() {
    setQuery("");
    setRole("");
    setStatus("");
    setLimit(PAGE_SIZE);
  }

  return (
    <>
      <div className={styles.head}>
        <div className={styles.months} role="group" aria-label="수집 월과 범위">
          {views.filter((v) => v.count).map((v) => (
            <button type="button" key={v.key} value={v.key} aria-pressed={v.key === view}
              onClick={() => { setView(v.key); clearFilters(); }}>
              {v.name} <b>{v.count}건</b>
            </button>
          ))}
        </div>
      </div>
      <p className={styles.source}>
        {month ? `접수 시작일 ${month.from} ~ ${month.to}` : `국내외 공고 · 확인일 ${jobs.at(-1)?.checked} ~ ${jobs[0]?.checked}`}
        <span>수집 당시 {statusCounts.map((s) => `${s.name} ${s.count}건`).join(", ")}</span>
      </p>
      <section className={styles.charts} aria-label="공고 분포">
        <Breakdown title="직무" limit={4} items={jobs.map((p) => roles[p.role])} />
        <Breakdown title="근무지 상위 3곳" items={jobs.map((p) => p.location.startsWith("Seoul,") ? "서울" : p.location.split(/[ (·;]/)[0] || "미확인")} />
        <Breakdown title="고용 형태 상위 3개" items={jobs.map((p) => p.employment.split(/[·([]/)[0].trim() || "미확인")} />
      </section>
      <details className={styles.method}>
        <summary>수집 범위와 출처 <ChevronDown size={16} aria-hidden /></summary>
        {month ? <>
          <p>국내 근무 공고를 모았어요. 접수 시작일이 없으면 공고 번호로 기간을 추정했어요. 범위 밖 {month.excluded}건과 보류 {month.held}건은 뺐어요.</p>
          <p>공고 제목에서 FDE, AI Agent 순으로 직무를 구분하고 나머지는 AX로 분류했어요. 고용 형태는 첫 번째 표기를 사용했어요.</p>
          <p>검색어는 {month.queries.join(", ")}입니다.</p>
          <ul>{month.platforms.map((p) => <li key={p.name}><b>{p.name} · {p.collected ? "수집" : "미수집"}</b> {p.note}</li>)}</ul>
        </> : <>
          {view === "all" && <p>월별 공고 {all.length - added.length - examples.length}건, 추가 수집 {added.length}건, 직무 해설 단독 공고 {examples.length}건을 합쳤어요. 같은 공고 번호는 한 번만 셌어요.</p>}
          {view === "examples" && <p>직무 해설(hiring-signals.json)에서만 다룬 단독 공고 {examples.length}건이에요. 월간 조사와 겹치는 공고는 월간 목록에 합쳤어요.</p>}
          <p>추가 수집분은 확인일순으로 정리했어요. 보류 {supplement.held}건과 미채택 {supplement.excluded}건은 목록에서 뺐어요. 월간 통계는 국내 근무 공고의 접수 시작일을 기준으로 집계해요.</p>
          <p>지원 표시는 확인 당시에 지원 버튼이나 접수 경로가 보였다는 뜻이에요. 공고만 공개된 경우에는 접수 여부를 미확인으로 표시했어요.</p>
          <p>추가 공고는 제목과 직무군을 보고 FDE, AI Agent, AX 순으로 분류했어요. 세 직무에 속하지 않거나 직무를 알 수 없으면 기타로 표시해요.</p>
        </>}
        <p>재게시와 프로젝트 공고가 섞여 있어요. 이 건수만으로 채용 시장의 규모나 증감을 판단하기는 어려워요.</p>
        {tagSummary.length > 0 && <p>{tagSummary.join(" · ")}</p>}
        <div className="tw">
          <table>
            <thead><tr><th>직무</th>{statusCounts.map(({ key, name }) => <th key={key}>{name}</th>)}</tr></thead>
            <tbody>
              {Object.entries(roles).map(([key, name]) => (
                <tr key={key}>
                  <th scope="row">{name}</th>
                  {statusCounts.map(({ key: status }) => (
                    <td key={status}>{jobs.filter((p) => p.role === key && p.status === status).length}건</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        {month ? <a href={month.source}>월별 원자료</a> : <a href={additionsSource}>추가 수집 원자료</a>}
        {children}
      </details>
      <section aria-labelledby="job-heading">
        <div className={styles.listHead}>
          <h2 className={styles.title} id="job-heading">공고 목록</h2>
          <p id="job-source">{month ? `${sources} · ${month.checked} 기준이에요.` : "공고별 확인일이 달라요."} 지금 모집 중인지는 원문에서 확인해 주세요.</p>
        </div>
        <div className={styles.controls}>
          <label>
            <Search size={18} aria-hidden />
            <input type="search" placeholder="기업, 공고명, 근무지 검색" aria-label="기업, 공고명, 근무지 검색"
              value={query} onChange={(e) => setQuery(e.target.value)} />
          </label>
          <select aria-label="직무" value={role} onChange={(e) => setRole(e.target.value as Role | "")}>
            <option value="">전체 직무</option>
            {Object.entries(roles).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
          </select>
          <select aria-label="확인 당시 모집 상태" aria-describedby="job-source" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">당시 모집 상태</option>
            {statusCounts.map(({ key, name, count }) => (
              <option key={key} value={key}>{name} {count}건</option>
            ))}
          </select>
          <span className={styles.count} role="status">{results.length}건</span>
        </div>
        {exercise && <Link className={styles.exercise} href={`/ax/projects/${exercise.project}/#practice`}>
          {roles[role]} 실습: {exercise.title} <ChevronRight size={16} aria-hidden />
        </Link>}
        <ul className={styles.list} id="job-list">
          {shown.map((job) => <Listing monthly={!!month} job={job} roles={roles} tags={tags} key={job.id} />)}
        </ul>
        {results.length > limit && <div className="acts" style={{ justifyContent: "center", marginTop: "var(--sp-5)" }}>
          <button type="button" className="btn" onClick={() => setLimit((n) => n + PAGE_SIZE)}>
            +{Math.min(PAGE_SIZE, results.length - limit)}건 더 보기 ({shown.length} / {results.length}건)
          </button>
          <button type="button" className="btn" onClick={() => setLimit(results.length)}>
            전체 보기
          </button>
        </div>}
        {!results.length && <div className={styles.empty}>
          <p>조건에 맞는 공고가 없어요.</p>
          <button type="button" className="btn secondary" onClick={clearFilters}>검색 조건 초기화</button>
        </div>}
      </section>
    </>
  );
}
