import type { Metadata } from "next";
import Link from "next/link";
import {
  ArrowRight,
  Check,
  ChevronRight,
  FileSpreadsheet,
  Layers,
  MessageSquareText,
  Play,
  SearchCode,
  ShieldCheck,
  Terminal,
} from "lucide-react";
import JsonLd from "@/components/JsonLd";
import { lessons, projects } from "@/lib/ax";
import { load, news } from "@/lib/content";
import { libCounts, stageCount } from "@/lib/home";
import { library } from "@/lib/library";
import { roadmap } from "@/lib/roadmap";
import { CORE_KEYWORDS, courseJsonLd, pageMeta } from "@/lib/seo";
import { REPO_URL, stageShort } from "@/lib/site";
import "./pathways.css";

export const metadata: Metadata = pageMeta({
  path: "/",
  description:
    "AI/AX 엔지니어 5단계 로드맵, 개발 기초 강의, AX 엔지니어링 실습, 업무 사례와 공개 자료를 로그인 없이 무료로 브라우저에서 바로 학습할 수 있어요.",
  keywords: CORE_KEYWORDS,
});

const STAGE_SUMMARIES: Record<number, { desc: string; cta: string }> = {
  1: { desc: "AX 정의와 MLOps·RPA·PM 경계, AI 도입 전 판단 기준", cta: "기준 문서 보기 →" },
  2: { desc: "API·LLM·에이전트·MCP·Eval·운영·보안 핵심 토대", cta: "기초 강의 연결 →" },
  3: { desc: "기준선 측정 → 비AI 우선 자동화 → Eval → 카나리 배포", cta: "전환 절차 보기 →" },
  4: { desc: "보고서 자동화, 문의 Eval, 권한 RAG, 도구 호출과 승인, 한국형 DocOps", cta: "실습 보기 →" },
  5: { desc: "글로벌 VOC, 공공 민원, 재무 승인, 실패 사례 점검", cta: "근거 아카이브 →" },
};

const PROJECT_ICONS = {
  report: FileSpreadsheet,
  support: MessageSquareText,
  intranet: SearchCode,
  tools: Terminal,
  approval: ShieldCheck,
} as const;

export default function Home() {
  const { chapters, areas } = load();
  const r = roadmap();
  const counts = libCounts();
  const lib = library();
  const caseTotal = counts.cases + counts.public + counts.failures;
  const practiceTotal = projects.length + 2; // 브라우저 프로젝트 + 설계 시뮬레이터(/ax/lab/) + 워크벤치(/ax/workbench/)

  const latestMonth = lib.hiring.at(-1);
  const prevMonth = lib.hiring.at(-2);
  const roleCount = (m: typeof latestMonth, role: string) =>
    m ? m.postings.filter((p) => p.role === role).length : 0;
  const latestTotal = latestMonth?.postings.length ?? 0;
  const prevTotal = prevMonth?.postings.length ?? 0;
  const momPct =
    prevTotal > 0 ? `${latestTotal >= prevTotal ? "+" : ""}${(((latestTotal - prevTotal) / prevTotal) * 100).toFixed(1)}%` : "";
  const hiringBars = (["ax", "ai-agent", "fde"] as const).map((role) => ({
    role,
    label: role === "ax" ? "AX" : role === "ai-agent" ? "Agent" : "FDE",
    prev: roleCount(prevMonth, role),
    now: roleCount(latestMonth, role),
  }));
  const maxBar = Math.max(1, ...hiringBars.flatMap((b) => [b.prev, b.now]));

  const allNews = news();
  const latestUpdates = allNews.filter((n) => n.kind === "update").slice(0, 2);
  const latestChapter = allNews.find((n) => n.kind === "chapter");
  const featuredNews = [
    ...(latestChapter ? [latestChapter] : []),
    ...latestUpdates,
  ].sort((a, b) =>
    a.date < b.date ? 1 : a.date > b.date ? -1 : a.kind === b.kind ? 0 : a.kind === "update" ? -1 : 1,
  );

  const tracks = [
    {
      href: "/lectures/",
      title: "개발 기초",
      badge: `${chapters.length}강 · ${areas.length}개 분야`,
      text: "터미널·Git·파이썬·SQL·Docker부터 React·Next.js·Firebase까지 브라우저에서 바로 실행해요.",
      tags: ["터미널·Git", "Python", "Docker·SQL", "React·Next.js"],
      cta: "개발 기초 전체 보기",
      featured: false,
      Icon: Terminal,
    },
    {
      href: "/ax/",
      title: "AX 엔지니어링",
      badge: `이론 ${lessons.length}강 + 실습 ${practiceTotal}종`,
      text: "반복 업무를 분석하고 자동화·로컬 LLM·RAG·에이전트·보안·운영까지 테스트 코드로 검증해요.",
      tags: ["v0.1–v1.0", "슬라이드·도해", "labs 114 tests", "로컬 LLM·RAG"],
      cta: "AX 엔지니어링 허브 보기",
      featured: true,
      Icon: Layers,
    },
    {
      href: "/tips/",
      title: "실전 심화",
      badge: "팀 운영 · 하네스",
      text: "에이전트 스킬·승인 훅을 설정하고 데이터 전송 경계와 킬스위치를 팀 운영에 연결해요.",
      tags: ["번외 강의", "승인 훅", "도구 권한", "오안내 복구"],
      cta: "실전 심화 보기",
      featured: false,
      Icon: ShieldCheck,
    },
  ];

  return (
    <div className="home">
      <JsonLd
        data={courseJsonLd({
          name: "AI/AX 엔지니어 5단계 무료 로드맵",
          description: `개발 기초 ${chapters.length}강, AX 실습 프로젝트 ${projects.length}개, 업무·공개·실패 사례 ${caseTotal}건을 5단계 로드맵으로 엮은 무료 공개 커리큘럼이에요.`,
          path: "/",
          items: [
            { name: "5단계 학습 로드맵", path: "/roadmap/" },
            { name: "개발 기초 강의", path: "/lectures/" },
            { name: `AX 엔지니어링 ${lessons.length}강`, path: "/ax/" },
            { name: "실전 심화", path: "/tips/" },
            { name: "사례·자료", path: "/cases/" },
          ],
        })}
      />

      <header className="home-hero" id="start">
        <div className="hero-badge">
          <span className="hero-badge-dot" aria-hidden="true" />
          <span>로그인 없이 무료 · 브라우저에서 바로 실행</span>
          {r.version && <span className="hero-badge-ver">{r.version} · MIT</span>}
        </div>
        <h1>
          AI/AX 엔지니어의 모든 길, <span className="key-word">하나의 로드맵</span>으로 시작해요
        </h1>
        <p className="lede">
          개발 기초 <strong>{chapters.length}강</strong>, AX 엔지니어링 <strong>{lessons.length}강</strong>, 브라우저 실습{" "}
          <strong>{practiceTotal}종</strong>, 업무·공개·실패 사례 <strong>{caseTotal}건</strong>. 설치 없이 코드를 실행하며 업무 전환 순서와 검증 기준을 익혀요.
        </p>
        <div className="hero-ctas">
          <Link className="btn pri" href="/roadmap/">
            5단계 로드맵 시작하기 <ArrowRight aria-hidden="true" />
          </Link>
          <Link className="btn" href="/start/">
            경험별 시작점 안내
          </Link>
          <Link className="btn btn-ghost" href="/chapters/12-python-basics/">
            <Play aria-hidden="true" /> 파이썬 1강 바로 체험
          </Link>
        </div>
        <nav className="home-more" aria-label="함께 볼 곳">
          <Link href="/glossary/">용어 사전</Link>
          <Link href="/cases/">사례·자료 ({caseTotal}건)</Link>
          <Link href="/library/jobs/">채용 현황</Link>
          <Link href="/updates/">최근 소식</Link>
          <a href={REPO_URL} target="_blank" rel="noopener noreferrer">GitHub ↗</a>
        </nav>

        <div className="showcase-stage">
          <aside className="showcase-side" aria-label="5단계 로드맵 진행 미리보기">
            <div>
              <div className="showcase-side-head">
                <span className="badge">5단계 로드맵</span>
                <span className="num note">01 → 05</span>
              </div>
              <div className="showcase-side-title">표준 학습 순서</div>
              <ol className="mini-step-list">
                {r.stages.map((stage) => (
                  <li
                    key={stage.no}
                    className={`mini-step${stage.no <= 2 ? " is-done" : stage.no === 3 ? " is-active" : ""}`}
                  >
                    <span className="mini-step-num" aria-hidden="true">
                      {stage.no <= 2 ? "✓" : String(stage.no).padStart(2, "0")}
                    </span>
                    <span>{stageShort(stage.title)}</span>
                  </li>
                ))}
              </ol>
            </div>
            <div className="mini-prog">
              <div className="mini-prog-meta">
                <span>단계별 통과 기준 포함</span>
                <strong>5단계</strong>
              </div>
              <div className="mini-prog-track" aria-hidden="true">
                <span className="mini-prog-fill" />
              </div>
            </div>
          </aside>

          <div className="showcase-center" aria-label="브라우저 실습 미리보기">
            <div className="window-topbar">
              <div className="window-dots" aria-hidden="true">
                <span className="window-dot" />
                <span className="window-dot" />
                <span className="window-dot" />
              </div>
              <span className="window-url">axroadmap.com/ax/workbench · docops_check.py</span>
              <span className="window-ready">
                <span className="window-ready-dot" aria-hidden="true" />
                브라우저 실행
              </span>
            </div>
            <div className="window-body">
              <div className="window-tags">
                <div className="window-tag-list">
                  <span className="window-tag">HWPX v2.1</span>
                  <span className="window-tag">ACL: legal</span>
                  <span className="window-tag">공공 API 4종</span>
                </div>
                <span className="window-local">서버 전송 없음</span>
              </div>
              <pre className="window-code">
                <code>
                  <span className="code-line">
                    <span className="code-ln">1</span>
                    <span>
                      doc = <span className="tok-fn">load_latest_hwpx</span>(<span className="tok-str">&quot;contract_v2.1.hwpx&quot;</span>, role=<span className="tok-str">&quot;legal&quot;</span>)
                    </span>
                  </span>
                  <span className="code-line">
                    <span className="code-ln">2</span>
                    <span>
                      rule = <span className="tok-fn">fetch_law_api</span>(<span className="tok-str">&quot;국가계약법_시행규칙&quot;</span>) <span className="tok-cm"># 상한 0.10%</span>
                    </span>
                  </span>
                  <span className="code-line code-line-active">
                    <span className="code-ln">3</span>
                    <span>
                      conflict = doc.penalty_rate &gt; rule.max_rate <span className="tok-cm"># 0.15% &gt; 0.10%</span>
                    </span>
                  </span>
                  <span className="code-line">
                    <span className="code-ln">4</span>
                    <span>
                      <span className="tok-kw">if</span> conflict: <span className="tok-fn">request_hitl</span>(reviewer=<span className="tok-str">&quot;법무팀&quot;</span>, diff=<span className="tok-num">0.05</span>)
                    </span>
                  </span>
                  <span className="code-line">
                    <span className="code-ln">5</span>
                    <span>
                      <span className="tok-fn">print</span>(<span className="tok-str">f&quot;검토 결과: 위반 &#123;conflict&#125; · 승인 게이트 보류&quot;</span>)
                    </span>
                  </span>
                </code>
              </pre>
              <div className="window-result-bar">
                <span className="window-result-msg">
                  <Check size={14} aria-hidden="true" />
                  지체상금률 충돌 탐지 (0.15% &gt; 0.10%) · HITL 승인 대기
                </span>
                <span>114 + 33 tests</span>
              </div>
            </div>
          </div>

          <aside className="showcase-side" aria-label="월별 채용 현황과 검증 사례 요약">
            <div>
              <div className="showcase-side-head">
                <span className="badge">{latestMonth ? `${latestMonth.month.replace("-", ".")} 관측` : "월간 관측"}</span>
                {momPct && <span className="badge ac num">{momPct}</span>}
              </div>
              <div className="hiring-mini-k">국내 월간 AX · Agent · FDE</div>
              <div className="hiring-mini-val">
                {latestTotal}
                <span>건</span>
              </div>
              <div className="hiring-mini-bars" aria-hidden="true">
                {hiringBars.map((b) => (
                  <div className="hiring-bar-col" key={b.role}>
                    <div className="hiring-bar-pair">
                      <span className="hiring-bar" style={{ height: `${Math.max(8, Math.round((b.prev / maxBar) * 56))}px` }} />
                      <span
                        className={`hiring-bar ${b.role === "ax" ? "is-primary" : "is-now"}`}
                        style={{ height: `${Math.max(8, Math.round((b.now / maxBar) * 56))}px` }}
                      />
                    </div>
                    <span className="hiring-bar-label">
                      {b.label} {b.now}
                    </span>
                  </div>
                ))}
              </div>
            </div>
            <div className="hiring-mini-foot">
              <strong>검증 사례 {caseTotal}건</strong>
              <span>
                업무 {counts.cases} · 공개 {counts.public} · 실패 {counts.failures}
              </span>
            </div>
          </aside>
        </div>
      </header>

      <section className="sec">
        <div className="home-sec-head">
          <div>
            <span className="eyebrow">CORE LEARNING TRACKS</span>
            <h2>기초 문법부터 팀 에이전트 운영까지, 3대 학습 축</h2>
            <p className="home-sec-desc">현재 실력에 맞는 트랙에서 바로 시작하고, 필요한 모듈만 골라 연결할 수 있어요.</p>
          </div>
          <Link href="/roadmap/">
            추천 경로 비교하기 <ChevronRight aria-hidden="true" />
          </Link>
        </div>
        <nav className="home-paths" aria-label="교육 과정">
          {tracks.map(({ href, title, badge, text, tags, cta, featured, Icon }) => (
            <Link href={href} key={href} className={`track-card${featured ? " is-featured" : ""}`}>
              <div>
                <div className="track-head">
                  <span className={`track-icon${featured ? " is-key" : ""}`} aria-hidden="true">
                    <Icon />
                  </span>
                  <span className={`badge${featured ? " ac" : ""}`}>{badge}</span>
                </div>
                <h3>{title}</h3>
                <p>{text}</p>
                <div className="track-tags">
                  {tags.map((t) => (
                    <span className="track-tag" key={t}>
                      {t}
                    </span>
                  ))}
                </div>
              </div>
              <span className="track-foot">
                <span>{cta}</span>
                <ChevronRight aria-hidden="true" />
              </span>
            </Link>
          ))}
        </nav>
      </section>

      <section className="sec">
        <div className="home-sec-head">
          <div>
            <span className="eyebrow">5-STAGE ROADMAP</span>
            <h2>01에서 05까지, 실무로 이어지는 5단계 순서</h2>
          </div>
          <Link href="/roadmap/">
            단계별 통과 기준 보기 <ChevronRight aria-hidden="true" />
          </Link>
        </div>
        <ol className="home-steps">
          {r.stages.map((stage) => {
            const info = STAGE_SUMMARIES[stage.no];
            return (
              <li key={stage.no}>
                <Link href={`/roadmap/#stage-${stage.no}`}>
                  <div>
                    <div className="step-top">
                      <span className={`badge num${stage.no === 1 ? " ac" : ""}`}>
                        {String(stage.no).padStart(2, "0")}
                      </span>
                      <span className="step-cnt">{stageCount(stage.no)}</span>
                    </div>
                    <b>{stageShort(stage.title)}</b>
                    {info && <span className="step-desc">{info.desc}</span>}
                  </div>
                  {info && <span className="step-go">{info.cta}</span>}
                </Link>
              </li>
            );
          })}
        </ol>
      </section>

      <section className="sec">
        <div className="home-sec-head">
          <div>
            <span className="eyebrow">HANDS-ON LABS &amp; CAPSTONE</span>
            <h2>직접 해결해 볼 브라우저 실습과 캡스톤 워크벤치</h2>
          </div>
          <Link href="/ax/#projects">
            실습·코드 랩 전체 보기 <ChevronRight aria-hidden="true" />
          </Link>
        </div>
        <div className="spotlight-grid">
          <div className="workbench-spotlight">
            <div>
              <div className="workbench-badges">
                <span className="badge ac">준서비스 캡스톤</span>
                <span className="badge mono">skills/ · capstone/ · 33 tests</span>
              </div>
              <h3>한국형 AX 문서·공공 API 워크벤치</h3>
              <p>
                HWPX 최신본(v2.1) 자동 판별, 역할별 열람 권한(ACL) 전환, PMS/ERP와 공공 API 4종 교차 검토, 그리고
                HITL 승인 게이트까지 실무 흐름을 브라우저에서 체험해요.
              </p>
              <div className="workbench-flow" aria-label="처리 단계">
                <span className="track-tag">1. HWPX v2.1 판별</span>
                <span className="workbench-arrow" aria-hidden="true">→</span>
                <span className="track-tag">2. ACL 권한 필터</span>
                <span className="workbench-arrow" aria-hidden="true">→</span>
                <span className="track-tag">3. 공공 API 4종 대조</span>
                <span className="workbench-arrow" aria-hidden="true">→</span>
                <span className="badge ok">4. HITL 승인</span>
              </div>
            </div>
            <div className="workbench-foot">
              <span className="workbench-hint">
                규정 충돌 탐지 예시: <strong>지체상금률 0.15% &gt; 0.10%</strong>
              </span>
              <Link className="btn pri" href="/ax/workbench/">
                워크벤치 체험하기 <ArrowRight aria-hidden="true" />
              </Link>
            </div>
          </div>

          <div className="practice-stack" aria-label="AX 프로젝트">
            {projects.map((p) => {
              const Icon = PROJECT_ICONS[p.slug];
              return (
                <Link className="practice-mini" key={p.slug} href={`/ax/projects/${p.slug}/`}>
                  <div className="practice-mini-l">
                    <span className="track-icon" aria-hidden="true">
                      <Icon />
                    </span>
                    <div className="practice-mini-tx">
                      <b>{p.title}</b>
                      <span>{p.summary}</span>
                    </div>
                  </div>
                  <span className="badge mono">{p.files.slice(0, 2).join(" · ")}</span>
                </Link>
              );
            })}
          </div>
        </div>
      </section>

      <section className="sec" id="news">
        <div className="home-sec-head">
          <div>
            <span className="eyebrow">LATEST RELEASES</span>
            <h2>최근 업데이트 소식</h2>
          </div>
          <Link href="/updates/">
            모두 보기 <ChevronRight aria-hidden="true" />
          </Link>
        </div>
        <div className="updates-grid">
          {featuredNews.map((n) => (
            <Link className="update-card" key={n.href} href={n.href}>
              <div className="update-card-top">
                <time dateTime={n.date}>{n.date}</time>
                <span className="badge">{n.tag}</span>
              </div>
              <b>{n.title}</b>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
