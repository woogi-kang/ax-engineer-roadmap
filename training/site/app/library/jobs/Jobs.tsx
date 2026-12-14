"use client";

import { useState } from "react";
import { ArrowRight, ArrowUpRight, ChevronDown, Search } from "lucide-react";
import type { library } from "@/lib/library";
import type { projects } from "@/lib/ax";
import type { LibKey } from "@/lib/site";
import LibraryTabs from "@/components/LibraryTabs";
import styles from "./jobs.module.css";

type Role = "ax" | "ai-agent" | "fde";
const practice: Record<Role, { project: typeof projects[number]["slug"]; title: string }> = {
  ax: { project: "report", title: "중복 주문을 걸러 일일 보고서 만들기" },
  "ai-agent": { project: "support", title: "고객 문의에 자동으로 답할 범위 정하기" },
  fde: { project: "intranet", title: "직원 권한에 맞춰 사내 규정 검색하기" },
};
const statuses: Record<string, string> = { open: "모집 중", closed: "마감", unknown: "미확인" };
type Month = ReturnType<typeof library>["hiring"][number] & { source: string };
type Posting = Month["postings"][number];
type Labels = { roles: Record<string, string>; tags: Record<string, string> };

function Breakdown({ title, items }: { title: string; items: string[] }) {
  const counts = new Map<string, number>();
  for (const item of items) counts.set(item, (counts.get(item) ?? 0) + 1);
  const unknown = counts.get("미확인");
  counts.delete("미확인");
  const rows = [...counts].sort((a, b) => b[1] - a[1]).slice(0, 3);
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

function Listing({ job, roles, tags }: { job: Posting } & Labels) {
  const deadline = job.deadline === "rolling" ? "상시 채용" : `마감일 ${job.deadline || "미확인"}`;
  return (
    <li data-id={job.id}>
      <span className={styles.role}>{roles[job.role] ?? job.role}</span>
      <div>
        {job.url ? <a href={job.url} target="_blank" rel="noopener noreferrer">
          {job.title} <ArrowUpRight size={16} aria-hidden />
        </a> : <strong>{job.title} <small>원문 삭제</small></strong>}
        <p>
          <b>{job.company}</b><span>{job.location}</span><span>{job.experience}</span><span>{job.employment}</span>
          {job.tags.map((tag) => <span key={tag}>{tags[tag] ?? tag}</span>)}
        </p>
      </div>
      <div className={styles.date}>
        <span>{job.open ? deadline : statuses[job.status] ?? "미확인"}</span>
        {!job.open && job.deadline && <small>{deadline}</small>}
        <small>{job.id}</small>
      </div>
    </li>
  );
}

export default function Jobs({ months, roles, tags, counts, children }: { months: Month[]; counts: Record<LibKey, number>; children: React.ReactNode } & Labels) {
  const [month, setMonth] = useState(months[0]);
  const [role, setRole] = useState<Role | "">("");
  const [status, setStatus] = useState("");
  const [query, setQuery] = useState("");
  const jobs = month.postings;
  const exercise = role && practice[role];
  const statusCounts = Object.entries(statuses).map(([key, name]) => ({
    key, name, count: jobs.filter((p) => p.status === key).length,
  }));
  const sources = month.platforms.filter((p) => p.collected).map((p) => p.name);
  const tagSummary = Object.entries(tags).flatMap(([key, name]) => {
    const count = jobs.filter((p) => p.tags.includes(key)).length;
    return count ? [`${name} ${count}건`] : [];
  });
  const words = query.toLowerCase().trim().split(/\s+/);
  const results = jobs.filter((p) => {
    if ((role && p.role !== role) || (status && p.status !== status)) return false;
    const text = [p.id, p.company, p.title, roles[p.role], p.location, p.experience, p.employment].join(" ").toLowerCase();
    return words.every((word) => text.includes(word));
  });
  function clearFilters() {
    setQuery("");
    setRole("");
    setStatus("");
  }

  return (
    <>
      <div className={styles.head}>
        <h1>채용 현황</h1>
        <div className={styles.months} role="group" aria-label="수집 월">
          {months.map((m) => (
            <button type="button" key={m.month} value={m.month} aria-pressed={m.month === month.month}
              onClick={() => { setMonth(m); clearFilters(); }}>
              {m.month.slice(0, 4)}년 {Number(m.month.slice(5))}월 <b>{m.postings.length}건</b>
            </button>
          ))}
        </div>
      </div>
      <LibraryTabs on="jobs" counts={{ ...counts, jobs: jobs.length }} />
      <p className={styles.source}>
        접수 시작일 {month.from} ~ {month.to}
        <span>수집 당시 {statusCounts.filter((s) => s.count).map((s) => `${s.name} ${s.count}건`).join(", ")}</span>
      </p>
      <section className={styles.charts} aria-label="월별 공고 분포">
        <Breakdown title="직무" items={jobs.map((p) => roles[p.role])} />
        <Breakdown title="근무지 상위 3곳" items={jobs.map((p) => p.location.split(" ")[0] || "미확인")} />
        <Breakdown title="고용 형태 상위 3개" items={jobs.map((p) => p.employment.split("·")[0].split("(")[0].trim())} />
      </section>
      <details className={styles.method}>
        <summary>수집 범위와 출처 <ChevronDown size={16} aria-hidden /></summary>
        <p>국내 근무 공고를 모았어요. 접수 시작일이 없으면 공고 번호로 기간을 추정했어요. 범위 밖 {month.excluded}건과 보류 {month.held}건은 뺐어요.</p>
        <p>재게시와 프로젝트 공고가 섞여 있어요. 이 건수만으로 국내 채용 시장의 규모나 증감을 판단하기는 어려워요.</p>
        <p>공고 제목에서 FDE, AI Agent 순으로 직무를 구분하고 나머지는 AX로 분류했어요. 고용 형태는 첫 번째 표기를 사용했어요.</p>
        {tagSummary.length > 0 && <p>{tagSummary.join(" · ")}</p>}
        <p>검색어는 {month.queries.join(", ")}입니다.</p>
        <ul>{month.platforms.map((p) => <li key={p.name}><b>{p.name} · {p.collected ? "수집" : "미수집"}</b> {p.note}</li>)}</ul>
        <div className="tw">
          <table>
            <thead><tr><th>직무</th>{Object.values(statuses).map((name) => <th key={name}>{name}</th>)}</tr></thead>
            <tbody>
              {Object.entries(roles).map(([key, name]) => (
                <tr key={key}>
                  <th scope="row">{name}</th>
                  {Object.keys(statuses).map((status) => (
                    <td key={status}>{jobs.filter((p) => p.role === key && p.status === status).length}건</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <a href={month.source}>월별 원자료</a>
        {children}
      </details>
      <section aria-labelledby="job-heading">
        <div className={styles.listHead}>
          <h2 className={styles.title} id="job-heading">공고 목록 <span role="status">{results.length}건</span></h2>
          <p id="job-source">{sources.join(", ")} · {month.checked} 기준입니다. 현재 모집 여부는 원문에서 확인하세요.</p>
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
              count || key !== "unknown" ? <option key={key} value={key}>{name} {count}건</option> : null
            ))}
          </select>
        </div>
        {exercise && <a className={styles.exercise} href={`/ax/projects/${exercise.project}/#practice`}>
          {roles[role]} 실습 · {exercise.title} <ArrowRight size={16} aria-hidden />
        </a>}
        <ul className={styles.list} id="job-list">
          {results.map((job) => <Listing job={job} roles={roles} tags={tags} key={job.id} />)}
        </ul>
        {!results.length && <div className={styles.empty}>
          <p>조건에 맞는 공고가 없어요.</p>
          <button type="button" className="btn secondary" onClick={clearFilters}>검색 조건 초기화</button>
        </div>}
      </section>
    </>
  );
}
