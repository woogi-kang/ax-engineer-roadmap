import type { Metadata } from "next";
import Link from "next/link";
import { ChevronRight } from "lucide-react";
import JsonLd from "@/components/JsonLd";
import CodeTrace from "@/components/CodeTrace";
import LearnRoute, { type RouteStop } from "@/components/LearnRoute";
import { Ic, Logo, SecHead } from "@/components/ui";
import { lessons, projects } from "@/lib/ax";
import { postHref, postIcon, postLogo, posts, shortDate } from "@/lib/blog";
import { load } from "@/lib/content";
import { homeNews, libCounts } from "@/lib/home";
import type { LogoKey } from "@/lib/logos";
import { CORE_KEYWORDS, courseJsonLd, pageMeta } from "@/lib/seo";
import "./home.css";

export const metadata: Metadata = pageMeta({
  path: "/",
  description:
    "AI/AX 엔지니어 5단계 로드맵, 개발 기초 강의, AX 엔지니어링 실습, 업무 사례와 공개 자료를 로그인 없이 무료로 브라우저에서 바로 학습할 수 있어요.",
  keywords: CORE_KEYWORDS,
});

/** 실무 과제의 짧은 이름과 세 단계. 마지막 단계가 만들어지는 결과예요. 휴대폰에서는 그림 하나와 결과만 보여요. */
const FLOWS: Record<(typeof projects)[number]["slug"], { name: string; icon: string; steps: [string, string][] }> = {
  report: { name: "사내 보고서 자동화", icon: "file-text", steps: [["table-2", "주문 내역"], ["funnel", "취소와 중복 거르기"], ["file-text", "일일 보고서"]] },
  support: { name: "고객 문의 처리", icon: "messages-square", steps: [["messages-square", "반품 문의 20건"], ["git-fork", "자동 답변 범위 정하기"], ["reply", "답변 또는 담당자"]] },
  intranet: { name: "사내 지식 검색", icon: "search", steps: [["search", "직원의 질문"], ["shield-check", "권한과 날짜 확인"], ["book-open", "근거가 있는 답"]] },
  tools: { name: "도구 호출 멈추기", icon: "hand", steps: [["repeat", "반복되는 호출"], ["coins", "예산과 허용 목록"], ["hand", "사람에게 인계"]] },
  approval: { name: "승인과 재시도", icon: "file-check-corner", steps: [["clipboard-check", "승인받은 요청"], ["file-search", "바뀐 내용 확인"], ["file-check-corner", "안전한 접수"]] },
};

type LatestItem = { href: string; date: string; title: string; logo: LogoKey | null; icon: string };

/** 소식과 블로그의 최근 세 줄 */
function Latest({ id, title, href, items }: { id: string; title: string; href: string; items: LatestItem[] }) {
  return (
    <section className="home-sec" id={id}>
      <SecHead title={title} right={<Link href={href} aria-label={`${title} 모두 보기`}>모두 보기<ChevronRight aria-hidden="true" /></Link>} />
      <ul className="rows">
        {items.map((n) => (
          <li key={n.href}>
            <Link className="home-news" href={n.href}>
              {n.logo ? <Logo k={n.logo} size={28} /> : <Ic n={n.icon} />}
              <b>{n.title}</b>
              <time dateTime={n.date}>{shortDate(n.date)}</time>
              <ChevronRight className="go" aria-hidden="true" />
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function Home() {
  const { chapters, areas } = load();
  const counts = libCounts();
  const caseTotal = counts.cases + counts.public + counts.failures;
  const news = homeNews().map((n) => ({ href: n.href, date: n.date, title: n.title, logo: n.logo, icon: "megaphone" }));
  const blog = posts().slice(0, 3).map((p) => ({ href: postHref(p), date: p.date, title: p.title, logo: postLogo(p), icon: postIcon(p) }));

  // 배우는 순서에서는 과목 이름 대신 도구 이름을 써요
  const tool: Record<string, string> = { pandas: "pandas", sklearn: "scikit-learn", html: "HTML, CSS", ollama: "Ollama", claude: "Claude Code" };
  const stops: RouteStop[] = [
    ...areas.map((a, i) => ({
      href: `/lectures/#stage-${a.stages[0].no}`,
      name: a.short,
      count: `${a.count}강`,
      pin: i === 0 ? "처음이면 여기" : undefined,
      // 과목이 많은 분야는 이름난 도구만 보여요
      items: a.stages.filter((s) => !a.tab || ["ollama", "mcp", "langchain", "claude"].includes(s.logo)).map((s) => ({ href: `/lectures/#stage-${s.no}`, name: tool[s.logo] ?? s.short, logo: s.logo })),
    })),
    {
      href: "/ax/",
      name: "AX 실무",
      count: `과제 ${projects.length}개`,
      pin: "업무를 알면 여기",
      items: [
        { href: "/ax/projects/report/", name: "보고서", icon: "file-text" },
        { href: "/ax/projects/support/", name: "고객 문의", icon: "messages-square" },
        { href: "/ax/projects/intranet/", name: "사내 검색", icon: "search" },
      ],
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

      <header className="home-head">
        <div>
          <h1>업무에 AI를 붙이는<br />엔지니어가 되는 길</h1>
          <p className="lede">무료 강의로 배우고, 브라우저에서 바로 실행해요.</p>
          <p className="home-go">
            <Link className="btn big pri" href="/start/">시작점 찾기</Link>
            <Link className="btn big" href="/chapters/12-python-basics/">파이썬 첫 강의</Link>
          </p>
        </div>
        <CodeTrace />
      </header>

      <section className="home-sec">
        <SecHead title="배우는 순서" />
        <LearnRoute stops={stops} className="home-paths" />
      </section>

      <section className="home-sec home-work">
        <SecHead title="회사 일로 해 보는 과제" />
        <ul className="rows">
          {projects.map((p) => (
            <li key={p.slug}>
              <Link className="home-task" href={`/ax/projects/${p.slug}/`}>
                <span className="ib"><Ic n={FLOWS[p.slug].icon} /></span>
                <b>{FLOWS[p.slug].name}<small>{FLOWS[p.slug].steps[2][1]}</small></b>
                <span className="home-flow">
                  {FLOWS[p.slug].steps.map(([icon, label], i) => (
                    <span key={label}>
                      <Ic n={icon} />
                      {label}
                      {i < 2 && <svg className="home-arr" width="28" height="12" viewBox="0 0 28 12" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M1 6h24M20 1l5 5l-5 5" /></svg>}
                    </span>
                  ))}
                </span>
                <ChevronRight className="go" aria-hidden="true" />
              </Link>
            </li>
          ))}
        </ul>
      </section>

      <div className="home-two">
        <Latest id="news" title="소식" href="/updates/" items={news} />
        <Latest id="blog" title="블로그" href="/blog/" items={blog} />
      </div>
    </div>
  );
}
