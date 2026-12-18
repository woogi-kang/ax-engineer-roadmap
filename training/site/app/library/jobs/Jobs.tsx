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

function deltaText(cur: number, prev: number | undefined) {
  if (!prev || prev <= 0) return null;
  const pct = ((cur - prev) / prev) * 100;
  return `${pct >= 0 ? "+" : ""}${pct.toFixed(1)}%`;
}

function topRoundedBarPath(x: number, y: number, w: number, h: number, r = 8) {
  const rr = Math.min(r, w / 2, h);
  if (rr <= 0) return `M${x},${y} h${w} v${h} h-${w} Z`;
  return `M${x},${y + rr} a${rr},${rr} 0 0 1 ${rr},-${rr} h${w - rr * 2} a${rr},${rr} 0 0 1 ${rr},${rr} v${h - rr} h-${w} Z`;
}

function MonthlyComparisonChart({ latest, prev }: { latest: Month; prev: Month }) {
  const countRole = (m: Month, r: Role) => m.postings.filter((p) => p.role === r).length;
  const groups: { role: Role; label: string; prevN: number; nowN: number; color: string; pillBg: string; pillInk: string }[] = [
    {
      role: "ax",
      label: "AX 엔지니어",
      prevN: countRole(prev, "ax"),
      nowN: countRole(latest, "ax"),
      color: "var(--ac)",
      pillBg: "var(--ac-s)",
      pillInk: "var(--ac)",
    },
    {
      role: "ai-agent",
      label: "AI Agent 개발",
      prevN: countRole(prev, "ai-agent"),
      nowN: countRole(latest, "ai-agent"),
      color: "var(--sub)",
      pillBg: "var(--surface-subtle)",
      pillInk: "var(--mute)",
    },
    {
      role: "fde",
      label: "FDE (Forward Deployed)",
      prevN: countRole(prev, "fde"),
      nowN: countRole(latest, "fde"),
      color: "var(--mute)",
      pillBg: "var(--surface-subtle)",
      pillInk: "var(--sub)",
    },
  ];
  const maxVal = Math.max(100, ...groups.flatMap((g) => [g.prevN, g.nowN]));
  const yMax = Math.ceil(maxVal / 25) * 25;
  const chartBottom = 196;
  const chartTop = 36;
  const chartH = chartBottom - chartTop;
  const yOf = (v: number) => chartBottom - Math.round((v / yMax) * chartH);
  const xs = [82, 268, 454];

  return (
    <div className={styles.analyticsCard}>
      <div className={styles.analyticsHead}>
        <div>
          <h2>
            직무군별 월간 공고 변화 ({prev.month.replace("-", ".")} vs {latest.month.replace("-", ".")})
          </h2>
          <p>국내 월간 조사에서 확인된 AX · AI Agent · FDE 직무별 공고 추이예요.</p>
        </div>
        <div className={styles.legend}>
          <span className={styles.legendItem}>
            <span className={styles.legendSwatch} aria-hidden="true" />
            {prev.month.replace("-", ".")} ({prev.postings.length})
          </span>
          <span className={styles.legendItem}>
            <span className={`${styles.legendSwatch} ${styles.legendSwatchNow}`} aria-hidden="true" />
            {latest.month.replace("-", ".")} ({latest.postings.length})
          </span>
        </div>
      </div>

      <svg
        className={styles.barChartSvg}
        viewBox="0 0 620 242"
        role="img"
        aria-label={`${prev.month} 대비 ${latest.month} 직무군별 공고 비교 막대 차트`}
      >
        {[1, 0.75, 0.5, 0.25].map((ratio) => {
          const y = chartBottom - Math.round(chartH * ratio);
          const tick = Math.round(yMax * ratio);
          return (
            <g key={ratio}>
              <line x1="42" y1={y} x2="596" y2={y} stroke="var(--line)" strokeWidth="1" strokeDasharray="4 4" />
              <text x="34" y={y + 4} textAnchor="end" fontSize="11" fontWeight="600" fill="var(--subtle-ink)">
                {tick}
              </text>
            </g>
          );
        })}
        <line x1="42" y1={chartBottom} x2="596" y2={chartBottom} stroke="var(--line2)" strokeWidth="1.2" />
        <text x="34" y={chartBottom + 4} textAnchor="end" fontSize="11" fontWeight="600" fill="var(--subtle-ink)">
          0
        </text>

        {groups.map((g, i) => {
          const xPrev = xs[i];
          const xNow = xPrev + 54;
          const yPrev = yOf(g.prevN);
          const yNow = yOf(g.nowN);
          const hPrev = Math.max(4, chartBottom - yPrev);
          const hNow = Math.max(4, chartBottom - yNow);
          const delta = deltaText(g.nowN, g.prevN);
          const pillY = Math.max(8, yNow - 40);
          return (
            <g key={g.role}>
              <path d={topRoundedBarPath(xPrev, yPrev, 44, hPrev)} fill="var(--line2)" />
              <text x={xPrev + 22} y={yPrev - 8} textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--mute)">
                {g.prevN}
              </text>

              <path d={topRoundedBarPath(xNow, yNow, 44, hNow)} fill={g.color} />
              <text x={xNow + 22} y={yNow - 8} textAnchor="middle" fontSize="13" fontWeight="800" fill={g.role === "ax" ? "var(--ac)" : "var(--ink)"}>
                {g.nowN}
              </text>

              {delta && (
                <>
                  <rect x={xNow - 8} y={pillY} width="60" height="21" rx="10.5" fill={g.pillBg} />
                  <text x={xNow + 22} y={pillY + 14} textAnchor="middle" fontSize="10.5" fontWeight="700" fill={g.pillInk}>
                    {delta}
                  </text>
                </>
              )}

              <text x={xPrev + 49} y={222} textAnchor="middle" fontSize="13" fontWeight="700" fill="var(--ink)">
                {g.label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

function ExperienceDonutCard({ jobs, scopeLabel }: { jobs: Job[]; scopeLabel: string }) {
  const counts = new Map<string, number>();
  for (const j of jobs) {
    const raw = (j.experience || "").trim();
    if (!raw || raw === "미확인") continue;
    const key = raw.split(/[·(;]/)[0].trim();
    if (!key || key === "미확인") continue;
    counts.set(key, (counts.get(key) ?? 0) + 1);
  }
  const top4 = [...counts.entries()].sort((a, b) => b[1] - a[1]).slice(0, 4);
  const topSum = top4.reduce((s, [, n]) => s + n, 0);
  const rest = Math.max(0, jobs.length - topSum);
  const maxItem = Math.max(1, top4[0]?.[1] ?? 1);
  const colors = ["var(--ac)", "#60a5fa", "var(--mute)", "var(--line2)"];
  const radius = 46;
  const circ = 2 * Math.PI * radius;

  let offset = 0;
  const segments = top4.map(([label, n], idx) => {
    const len = topSum > 0 ? (n / topSum) * circ : 0;
    const seg = { label, n, len, offset, color: colors[idx] ?? "var(--line2)" };
    offset += len;
    return seg;
  });

  return (
    <div className={styles.analyticsCard}>
      <div className={styles.analyticsHead}>
        <div>
          <h2>주요 경력 요건 분포 ({scopeLabel})</h2>
          <p>경력 표기 상위 4개 구간({topSum}건) 비중 요약이에요.</p>
        </div>
      </div>

      <div className={styles.donutWrap}>
        <svg className={styles.donutSvg} viewBox="0 0 132 132" role="img" aria-label="경력 분포 도넛 차트">
          <circle cx="66" cy="66" r={radius} fill="none" stroke="var(--surface-subtle)" strokeWidth="18" />
          {segments.map((seg) => (
            <circle
              key={seg.label}
              cx="66"
              cy="66"
              r={radius}
              fill="none"
              stroke={seg.color}
              strokeWidth="18"
              strokeDasharray={`${seg.len.toFixed(1)} ${circ.toFixed(1)}`}
              strokeDashoffset={(-seg.offset).toFixed(1)}
              transform="rotate(-90 66 66)"
            />
          ))}
          <text x="66" y="58" textAnchor="middle" fontSize="11" fontWeight="700" fill="var(--mute)">
            {scopeLabel}
          </text>
          <text x="66" y="80" textAnchor="middle" fontSize="19" fontWeight="800" fill="var(--ink)">
            {jobs.length}건
          </text>
        </svg>

        <div className={styles.expBars}>
          {segments.map((seg) => (
            <div key={seg.label}>
              <div className={styles.expRowTop}>
                <span className={styles.expLabel} title={seg.label}>
                  <span className={styles.expDot} style={{ background: seg.color }} aria-hidden="true" />
                  {seg.label}
                </span>
                <span className="num">{seg.n}건</span>
              </div>
              <div className={styles.expTrack} aria-hidden="true">
                <div className={styles.expFill} style={{ width: `${Math.round((seg.n / maxItem) * 100)}%`, background: seg.color }} />
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className={styles.expFoot}>
        나머지 {rest}건은 세부 연차·별도 협의·경력 미표기 공고를 포함해요.
      </div>
    </div>
  );
}

function Breakdown({ title, items, limit = 3 }: { title: string; items: string[]; limit?: number }) {
  const counts = new Map<string, number>();
  for (const item of items) counts.set(item, (counts.get(item) ?? 0) + 1);
  const unknown = counts.get("미확인");
  counts.delete("미확인");
  const rows = [...counts].sort((a, b) => b[1] - a[1]).slice(0, limit);
  const total = Math.max(1, items.length);
  return (
    <div className={styles.chartCard}>
      <h2>
        {title}
        {unknown && <small>미확인 {unknown}건</small>}
      </h2>
      <dl>
        {rows.map(([label, n]) => (
          <div key={label}>
            <dt title={label}>{label}</dt>
            <dd>
              <span aria-hidden="true">
                <i style={{ width: `${(n / total) * 100}%` }} />
              </span>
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
      <span className={`${styles.role}${job.role === "ax" ? ` ${styles.roleAx}` : ""}`}>{roles[job.role]}</span>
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
          {job.level && !job.experience?.includes(job.level) && <span>{job.level}</span>}
          {job.employment !== "미확인" && <span>{job.employment}</span>}
          {job.tags.map((tag) => (
            <span key={tag}>{tags[tag] ?? tag}</span>
          ))}
        </p>
        {!monthly && deadline && <p>마감 조건 {deadline}</p>}
        {reqSkills.length > 0 && (
          <div className={styles.skills} aria-label="확인된 기술 키워드">
            {reqSkills.slice(0, 6).map((s) => (
              <span className={styles.skill} key={s}>
                {s}
              </span>
            ))}
            {reqSkills.length > 6 && <span className={styles.skill}>+{reqSkills.length - 6}</span>}
          </div>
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
  const [query, setQuery] = useState("");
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
    if ((role && p.role !== role) || (status && p.status !== status)) return false;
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

  const countRole = (list: Job[], r: string) => list.filter((j) => j.role === r).length;
  const axN = countRole(jobs, "ax");
  const agentN = countRole(jobs, "ai-agent");
  const fdeN = countRole(jobs, "fde");
  const totalN = jobs.length;
  const prevTotal = prevMonth?.postings.length;
  const prevAx = prevMonth ? countRole(prevMonth.postings, "ax") : undefined;
  const prevAgent = prevMonth ? countRole(prevMonth.postings, "ai-agent") : undefined;
  const prevFde = prevMonth ? countRole(prevMonth.postings, "fde") : undefined;
  const sharePct = (n: number) => (totalN > 0 ? `${((n / totalN) * 100).toFixed(1)}%` : "0%");

  const scopeLabel = month
    ? `${Number(month.month.slice(5))}월`
    : extraMonth
      ? `${Number(extraMonth.key.slice(5))}월`
      : "전체";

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

  const totalDelta = deltaText(totalN, prevTotal);
  const axDelta = deltaText(axN, prevAx);
  const agentDelta = deltaText(agentN, prevAgent);
  const fdeDelta = deltaText(fdeN, prevFde);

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
        </span>
        <span>수집 당시 {statusCounts.map((s) => `${s.name} ${s.count}건`).join(", ")}</span>
      </p>

      <section className={styles.kpis} aria-label="직무별 공고 요약">
        <div className={`${styles.kpi} ${styles.kpiPrimary}`}>
          <div className={styles.kpiTop}>
            <span className={styles.kpiLabel}>{month ? `${month.month} 전체 공고` : "선택 범위 공고"}</span>
            {totalDelta && <span className="badge ac num">{totalDelta}</span>}
          </div>
          <div className={styles.kpiVal}>
            {totalN}
            <small>건</small>
          </div>
          <div className={styles.kpiSub}>
            {prevMonth ? `전월(${prevMonth.month}) ${prevTotal}건 대비` : "확인일 기준 중복 제거 집계"}
          </div>
        </div>

        <div className={styles.kpi}>
          <div className={styles.kpiTop}>
            <span className={styles.kpiLabel}>AX 엔지니어</span>
            {axDelta ? <span className="badge ac num">{axDelta}</span> : <span className="badge num">{sharePct(axN)}</span>}
          </div>
          <div className={styles.kpiVal}>
            {axN}
            <small>건</small>
          </div>
          <div className={styles.kpiSub}>
            {prevMonth ? `전월 ${prevAx}건 → ${axN}건 (${sharePct(axN)})` : `전체 중 ${sharePct(axN)}`}
          </div>
        </div>

        <div className={styles.kpi}>
          <div className={styles.kpiTop}>
            <span className={styles.kpiLabel}>AI Agent 개발</span>
            {agentDelta ? <span className="badge num">{agentDelta}</span> : <span className="badge num">{sharePct(agentN)}</span>}
          </div>
          <div className={styles.kpiVal}>
            {agentN}
            <small>건</small>
          </div>
          <div className={styles.kpiSub}>
            {prevMonth ? `전월 ${prevAgent}건 → ${agentN}건 (${sharePct(agentN)})` : `전체 중 ${sharePct(agentN)}`}
          </div>
        </div>

        <div className={styles.kpi}>
          <div className={styles.kpiTop}>
            <span className={styles.kpiLabel}>FDE (현장 배치)</span>
            {fdeDelta ? <span className="badge num">{fdeDelta}</span> : <span className="badge num">{sharePct(fdeN)}</span>}
          </div>
          <div className={styles.kpiVal}>
            {fdeN}
            <small>건</small>
          </div>
          <div className={styles.kpiSub}>
            {prevMonth ? `전월 ${prevFde}건 → ${fdeN}건 (${sharePct(fdeN)})` : `전체 중 ${sharePct(fdeN)}`}
          </div>
        </div>
      </section>

      {months.length >= 2 && (
        <section className={styles.analyticsGrid} aria-label="월간 공고 비교 및 경력 분포">
          <MonthlyComparisonChart latest={months[0]} prev={months[1]} />
          <ExperienceDonutCard jobs={jobs} scopeLabel={scopeLabel} />
        </section>
      )}

      <section className={styles.charts} aria-label="근무지 및 고용 형태 분포">
        <Breakdown
          title="근무지 상위 3곳"
          items={jobs.map((p) => (p.location.startsWith("Seoul,") ? "서울" : p.location.split(/[ (·;]/)[0] || "미확인"))}
        />
        <Breakdown
          title="고용 형태 상위 3개"
          items={jobs.map((p) => p.employment.split(/[·([]/)[0].trim() || "미확인")}
        />
      </section>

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

      <section className={styles.listWrap} aria-labelledby="job-heading">
        <div className={styles.listTop}>
          <div className={styles.listHead}>
            <h2 className={styles.title} id="job-heading">
              공고 목록
            </h2>
            <p id="job-source">
              {month ? `${sources} · ${month.checked} 기준이에요.` : "공고별 확인일이 달라요."} 지금 모집 중인지는 원문에서
              확인해 주세요.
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
            <select aria-label="직무" value={role} onChange={(e) => setRole(e.target.value as Role | "")}>
              <option value="">전체 직무</option>
              {Object.entries(roles).map(([key, name]) => (
                <option key={key} value={key}>
                  {name}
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
            <button type="button" className="btn" onClick={() => setLimit((n) => n + PAGE_SIZE)}>
              +{Math.min(PAGE_SIZE, results.length - limit)}건 더 보기 ({shown.length} / {results.length}건)
            </button>
            <button type="button" className="btn" onClick={() => setLimit(results.length)}>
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
        <div className={styles.listFoot}>
          <span>관측 시점 스냅샷이며, 현재 지원 가능 여부는 각 채용 플랫폼 원문을 확인해야 해요.</span>
          <Link href="/cases/">사례·자료실 보기 →</Link>
        </div>
      </section>
    </>
  );
}
