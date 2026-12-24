"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import { ChevronDown, ChevronRight, Search } from "lucide-react";
import type { Job } from "@/lib/hiring";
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

/** 항목을 세어 많은 순으로. 빈 값과 "미확인"은 따로 세요. */
function tally(items: string[], limit: number) {
  const counts = new Map<string, number>();
  let blank = 0;
  for (const item of items) {
    if (!item || item === "미확인") blank++;
    else counts.set(item, (counts.get(item) ?? 0) + 1);
  }
  const rows = [...counts].sort((a, b) => b[1] - a[1]);
  const top = rows.slice(0, limit).map(([label, n]) => ({ key: label, label, n }));
  return { top, rest: rows.slice(limit).reduce((sum, [, n]) => sum + n, 0), blank };
}
const place = (p: Job) => (p.location.startsWith("Seoul,") ? "서울" : p.location.split(/[ (·;]/)[0].replace(/(특별시|(?<=서울)시|광역시|특별자치시|특별자치도)$/, "").replace(/^경기도$/, "경기"));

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

type Bar = { key: string; label: string; n: number; prev?: number };
/** 가로 막대. 막대 길이는 모두 고른 범위의 전체 건수가 기준이에요. onPick을 주면 눌러서 목록을 걸러요. */
function Bars({ title, bars, total, note, picked, onPick }: { title: string; bars: Bar[]; total: number; note?: string; picked?: string; onPick?: (key: string) => void }) {
  const pct = (n: number) => `${(n / Math.max(1, total)) * 100}%`;
  return (
    <section className={styles.bars}>
      <h2>{title}</h2>
      <ul>
        {bars.map((b) => {
          const body = (
            <>
              <span>{b.label}</span>
              <span className={styles.n}>
                {b.prev !== undefined && <small>지난달 {b.prev} → </small>}
                {b.n}
              </span>
              <i className={styles.track} aria-hidden="true">
                <i style={{ width: pct(b.n) }} />
                {b.prev !== undefined && <u style={{ left: pct(b.prev) }} />}
              </i>
            </>
          );
          return (
            <li key={b.key}>
              {onPick ? (
                <button type="button" aria-pressed={picked === b.key} onClick={() => onPick(picked === b.key ? "" : b.key)}>
                  {body}
                </button>
              ) : (
                <div>{body}</div>
              )}
            </li>
          );
        })}
      </ul>
      {note && <p>{note}</p>}
    </section>
  );
}

function Listing({ job, roles, tags, monthly }: { job: Job; monthly: boolean } & Labels) {
  const deadline = job.deadline === "rolling" ? "상시 채용" : job.deadline.replace(/ *; */g, " · ");
  const monthlyDeadline = job.deadline === "rolling" ? deadline : `마감일 ${deadline || "미확인"}`;
  const extra = job.follow_up;
  const sources = extra?.cross_sources ?? job.crossSources ?? [];
  const reqSkills = job.requiredSkills ?? [];
  const prefSkills = job.preferredSkills ?? [];
  const showDetails =
    job.family ||
    job.evidence ||
    job.note ||
    job.responsibilities ||
    prefSkills.length > 0 ||
    extra ||
    sources.length > 0 ||
    job.signal_id;
  return (
    <li data-id={job.id}>
      <span className={styles.role}>{roles[job.role]}</span>
      <div>
        {job.url ? (
          <a href={job.url} target="_blank" rel="noopener noreferrer">
            {job.title}
          </a>
        ) : (
          <strong>
            {job.title} <small>{job.removed ? "원문 삭제" : "원문 주소 미확인"}</small>
          </strong>
        )}
        <p>
          <b>{job.company}</b>
          {job.location !== "미확인" && <span>{job.location}</span>}
          {job.experience && <span>{job.experience}</span>}
          {job.employment !== "미확인" && <span>{job.employment}</span>}
          {job.tags.map((tag) => (
            <span key={tag}>{tags[tag] ?? tag}</span>
          ))}
        </p>
        {reqSkills.length > 0 && (
          <p className={styles.skills}>{reqSkills.join(", ")}</p>
        )}
        {!monthly && !showDetails && <small className={styles.id}>{job.id}</small>}
        {showDetails && (
          <details className={styles.evidence}>
            <summary>확인 내용과 출처</summary>
            <p>
              {job.id}
              {job.signal_id && ` · 직무 해설 ${job.signal_id}`}
            </p>
            {job.family && (
              <p>
                {job.family}
                {job.relevance && ` · 관련도 ${job.relevance}`}
              </p>
            )}
            {job.published && <p>게시일 {job.published}</p>}
            {job.responsibilities && <p>주요 업무: {job.responsibilities}</p>}
            {prefSkills.length > 0 && <p>우대·기타 기술: {prefSkills.join(", ")}</p>}
            {job.evidence && <p>{job.evidence}</p>}
            {job.note && <p>{job.note.replace(/ *; */g, " · ")}</p>}
            {extra && (
              <p>
                {extra.checked_at} {extra.evidence} · 마감 조건 {extra.deadline} · {extra.id}
              </p>
            )}
            {sources.length > 0 && (
              <p>
                교차 출처{" "}
                {sources.map((source) =>
                  source.startsWith("https://") ? (
                    <a key={source} href={source} target="_blank" rel="noopener noreferrer">
                      {new URL(source).hostname.replace(/^www\./, "")}
                    </a>
                  ) : (
                    <span key={source}>{source}</span>
                  ),
                )}
              </p>
            )}
          </details>
        )}
      </div>
      <div className={styles.date}>
        {monthly ? (
          <>
            <span>{job.status === "open" ? monthlyDeadline : statuses[job.status]}</span>
            {job.status !== "open" && deadline && <small>{monthlyDeadline}</small>}
            <small>{job.id}</small>
          </>
        ) : (
          <>
            <span>{job.status === "open" ? "당시 모집 중" : statuses[job.status]}</span>
            {deadline && <small>마감 {deadline}</small>}
            <time dateTime={job.checked}>{job.checked} 확인</time>
          </>
        )}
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
  const [skill, setSkill] = useState("");
  const [exp, setExp] = useState("");
  const [query, setQuery] = useState("");
  const [allBars, setAllBars] = useState(false);
  const [limit, setLimit] = useState(PAGE_SIZE);
  const initialized = useRef(false);
  const { added, examples } = supplement;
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
    return [...added, ...historical, ...examples].sort((a, b) => b.checked.localeCompare(a.checked));
  }, [added, months, examples]);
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
  const views = useMemo(
    () => [
      { key: "all", name: "전체", count: all.length },
      ...extraMonths.map((m) => ({ key: m.key, name: m.name, count: m.postings.length })),
      ...months.map((m) => ({
        key: m.month,
        name: `${m.month.slice(0, 4)}년 ${Number(m.month.slice(5))}월`,
        count: m.postings.length,
      })),
    ].sort((a, b) => (a.key === "all" ? -1 : b.key === "all" ? 1 : b.key.localeCompare(a.key))),
    [all.length, extraMonths, months],
  );
  const monthIdx = months.findIndex((m) => m.month === view);
  const month = monthIdx >= 0 ? months[monthIdx] : undefined;
  const prevMonth = monthIdx >= 0 ? months[monthIdx + 1] : undefined;
  const extraMonth = extraMonths.find((m) => m.key === view);
  const jobs = month ? month.postings : extraMonth ? extraMonth.postings : all;
  const roles: Record<string, string> = month ? monthlyRoles : { ...monthlyRoles, other: "기타" };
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
  const words = query.toLowerCase().trim().split(/\s+/).filter(Boolean);
  const results = jobs.filter((p) => {
    if ((role && p.role !== role) || (status && p.status !== status) || (skill && !p.requiredSkills?.includes(skill)) || (exp && expOf(p) !== exp)) return false;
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
  });
  const shown = results.slice(0, limit);

  // 그림마다 자기 조건만 빼고 나머지 고른 조건으로 다시 세요.
  const pool = (own: "role" | "exp" | "skill") =>
    jobs.filter((p) => (own === "role" || !role || p.role === role) && (own === "exp" || !exp || expOf(p) === exp) && (own === "skill" || !skill || p.requiredSkills?.includes(skill)));
  const byExp = pool("exp");
  const byRole = pool("role");
  const bySkill = pool("skill");
  const countRole = (list: Job[], r: string) => list.filter((j) => j.role === r).length;
  const roleBars = Object.entries(roles)
    .map(([key, label]) => ({ key, label, n: countRole(byRole, key), prev: prevMonth && !exp && !skill ? countRole(prevMonth.postings, key) : undefined }))
    .filter((b) => b.n || b.prev);
  const withSkills = bySkill.filter((p) => p.requiredSkills?.length);
  const skillMonths = [...new Set(withSkills.map((p) => p.checked.slice(0, 7)))];
  const skills = tally(withSkills.flatMap((p) => [...new Set(p.requiredSkills)]), 6);
  const expBars = EXP.map((label) => ({ key: label, label, n: byExp.filter((p) => expOf(p) === label).length })).filter((b) => b.n);
  const places = tally(jobs.filter((p) => (!role || p.role === role) && (!exp || expOf(p) === exp) && (!skill || p.requiredSkills?.includes(skill))).map(place), 2);
  const newbie = expBars.find((b) => b.key === EXP[0])?.n ?? 0;
  const placeBars: Bar[] = [...places.top, ...(places.rest ? [{ key: "rest", label: "그 밖의 지역", n: places.rest }] : [])];
  const extra = all.length - views.slice(1).reduce((sum, v) => sum + v.count, 0);
  const others = (t: ReturnType<typeof tally>, word: string) => [t.rest && `그 밖의 ${word} ${t.rest}건`, t.blank && `미확인 ${t.blank}건`].filter(Boolean).join(", ");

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
    setSkill(sp.get("skill") ?? "");
    setExp(EXP.includes(sp.get("exp") ?? "") ? sp.get("exp")! : "");
    setQuery(sp.get("q") ?? "");
  }, [views, months]);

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
    if (skill) u.searchParams.set("skill", skill);
    else u.searchParams.delete("skill");
    if (exp) u.searchParams.set("exp", exp);
    else u.searchParams.delete("exp");
    if (query.trim()) u.searchParams.set("q", query.trim());
    else u.searchParams.delete("q");
    history.replaceState(history.state, "", u);
  }, [view, role, status, skill, exp, query]);

  useEffect(() => {
    const [key, n] = JSON.parse(sessionStorage.getItem("jobs-limit") ?? "[]") as [string?, number?];
    setLimit(key === window.location.search && n ? n : PAGE_SIZE);
  }, [view, role, status, skill, exp, query]);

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
    setStatus("");
    setSkill("");
    setExp("");
    setLimit(PAGE_SIZE);
  }

  return (
    <>
      <div className={styles.head}>
        <div className={styles.months} role="group" aria-label="수집 월과 범위">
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
                {v.name} <b>{v.count}건</b>
              </button>
            ))}
        </div>
      </div>

      <p className={styles.source}>
        <span>
          {month
            ? `관측 기간 ${month.from} ~ ${month.to} · 확인일 ${month.checked}`
            : `국내외 공고 · 확인일 ${jobs.at(-1)?.checked} ~ ${jobs[0]?.checked}`}
          {view === "all" && extra > 0 && ` · 월별 집계에 없는 추가 수집 ${extra}건도 들어 있어요`}
        </span>
      </p>

      <details className={styles.method}>
        <summary>
          수집 범위와 출처 <ChevronDown size={16} aria-hidden="true" />
        </summary>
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
            <p>검색어는 {month.queries.join(", ")}입니다.</p>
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
        {month ? <a href={month.source}>월별 원자료</a> : <a href={additionsSource}>추가 수집 원자료</a>}
        {children}
      </details>
      <p className={styles.toList}><a className="lk" href="#job-heading">공고 목록으로 바로 가기</a></p>
      <div className={styles.overview}>
        <Bars title={newbie ? `경력: 신입이 지원할 수 있는 공고는 ${byExp.length}건 중 ${newbie}건` : "경력"} bars={expBars} total={byExp.length} picked={exp} onPick={setExp} note="공고에 적힌 최소 연차로 묶었어요. 누르면 그 공고만 보여요." />
        <Bars title="직무" bars={roleBars} total={byRole.length} picked={role} onPick={(k) => setRole(k as Role | "")} note={prevMonth && !exp && !skill ? "검은 눈금이 지난달 건수예요." : undefined} />
        {!allBars && (
          <button type="button" className={`btn ${styles.moreBars}`} onClick={() => setAllBars(true)}>많이 적힌 기술도 보기</button>
        )}
        <div className={allBars ? styles.extra : `${styles.extra} ${styles.folded}`}>
        {withSkills.length > 0 && <Bars title={skillMonths.length === 1 ? `많이 적힌 기술 (${Number(skillMonths[0].slice(5))}월 공고)` : "많이 적힌 기술"} bars={skills.top} total={withSkills.length} picked={skill} onPick={setSkill} note={`기술을 확인한 공고 ${withSkills.length}건 기준이에요.`} />}
        <p className={styles.places}>근무지는 {[...placeBars.map((b) => `${b.label} ${b.n}건`), places.blank && `미확인 ${places.blank}건`].filter(Boolean).join(", ")}이에요.</p>
        </div>
        {(role || skill || exp) && (
          <a className={`btn pri ${styles.jump}`} href="#job-heading">
            고른 공고 {results.length}건 보기
          </a>
        )}
      </div>

      <section className={styles.listWrap} aria-labelledby="job-heading">
        <div className={styles.listTop}>
          <div className={styles.listHead}>
            <h2 className={styles.title} id="job-heading">
              공고 목록
            </h2>
            <p id="job-source">
              {month ? `${sources} · ${month.checked} 기준이에요.` : "공고별 확인일이 달라요."} ‘지원 표시’는 확인한 날 지원 버튼이 보였다는
              뜻이에요. 지금 모집 중인지는 원문에서 확인해 주세요.
            </p>
          </div>
          <div className={styles.controls}>
            <label>
              <Search size={18} aria-hidden="true" />
              <input
                type="search"
                placeholder="기업, 공고명, 기술, 근무지 검색"
                aria-label="기업, 공고명, 기술, 근무지 검색"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              />
            </label>
            <button type="button" className={`btn ${styles.newbie}`} aria-pressed={exp === EXP[0]} onClick={() => setExp(exp === EXP[0] ? "" : EXP[0])}>신입 가능만</button>
            <select aria-label="직무" value={role} onChange={(e) => setRole(e.target.value as Role | "")}>
              <option value="">전체 직무</option>
              {Object.entries(roles).map(([key, name]) => (
                <option key={key} value={key}>
                  {name}
                </option>
              ))}
            </select>
            <select aria-label="경력" value={exp} onChange={(e) => setExp(e.target.value)}>
              <option value="">전체 경력</option>
              {expBars.map((b) => (
                <option key={b.key} value={b.key}>
                  {b.label}
                </option>
              ))}
            </select>
            <select
              aria-label="확인 당시 모집 상태"
              aria-describedby="job-source"
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <option value="">당시 모집 상태</option>
              {statusCounts.map(({ key, name, count }) => (
                <option key={key} value={key}>
                  {name} {count}건
                </option>
              ))}
            </select>
            {skill && (
              <button type="button" className={styles.picked} onClick={() => setSkill("")}>
                {skill} 빼기
              </button>
            )}
            <span className={styles.count} role="status">
              {results.length}건
            </span>
          </div>
          {exercise && (
            <Link className={styles.exercise} href={`/ax/projects/${exercise.project}/#practice`}>
              {roles[role]} 실습: {exercise.title} <ChevronRight size={16} aria-hidden="true" />
            </Link>
          )}
        </div>

        <ul className={styles.list} id="job-list">
          {shown.map((job) => (
            <Listing monthly={!!month} job={job} roles={roles} tags={tags} key={job.id} />
          ))}
        </ul>

        {results.length > limit && (
          <div className={styles.pagerBar}>
            <button type="button" className="btn" onClick={() => grow(limit + PAGE_SIZE)}>
              +{Math.min(PAGE_SIZE, results.length - limit)}건 더 보기 ({shown.length} / {results.length}건)
            </button>
            <button type="button" className="btn" onClick={() => grow(results.length)}>
              전체 보기
            </button>
          </div>
        )}
        {!results.length && (
          <div className={styles.empty}>
            <p>조건에 맞는 공고가 없어요.</p>
            <button type="button" className="btn" onClick={clearFilters}>
              검색 조건 초기화
            </button>
          </div>
        )}
      </section>

    </>
  );
}
