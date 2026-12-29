import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ChevronRight } from "lucide-react";
import { More, PageHead, SecHead } from "@/components/ui";
import AxQuiz from "@/components/AxQuiz";
import AxSlideDeck from "@/components/AxSlideDeck";
import ChapterTabs, { type ChapterTab } from "@/components/ChapterTabs";
import JsonLd from "@/components/JsonLd";
import { advanced, axNumber, coverOf, lessons, parts, projects } from "@/lib/ax";
import { axSlides } from "@/lib/ax-slides";
import { REPO_URL, breadcrumbJsonLd, learningResourceJsonLd, pageMeta } from "@/lib/seo";
import { joinDescription } from "@/lib/seo-text";
import { changedOn } from "@/lib/lastmod";
import { lessonText } from "@/lib/study";
import LessonGraphic from "@/components/visuals/LessonGraphic";
import "@/components/lesson.css";
import "../study.css";

type Props = { params: Promise<{slug: string}> };
export const dynamicParams = false;
export const generateStaticParams = () => lessons.map(({slug}) => ({slug}));
const changed = (slug: string) => changedOn(`training/site/content/ax/${slug}.md`);
const find = (slug: string) => lessons.find(l => l.slug === slug) ?? notFound();
const AX_SEO: Record<string, { title: string; keywords: string[] }> = {
  orientation: { title: "AX 엔지니어 과정 지도와 평가 기준", keywords: ["AX 엔지니어 과정", "AX 역량 진단", "P1 P5", "AX 엔지니어링"] },
  setup: { title: "AX 코드 랩 실습 환경 준비", keywords: ["AX 코드 랩", "pytest", "실습 환경", "AX 엔지니어링"] },
  discovery: { title: "업무 발견 인터뷰와 기준선 측정", keywords: ["업무 발견", "현업 인터뷰", "기준선 측정", "유스케이스 평가표", "AX 엔지니어링"] },
  evaluation: { title: "LLM 평가셋 설계와 판정 기준", keywords: ["LLM 평가", "평가셋", "LLM 심판", "코헨 카파", "AX 엔지니어링"] },
  "data-contract": { title: "데이터 계약과 업무 용어집", keywords: ["데이터 계약", "데이터 품질", "용어집", "AX 엔지니어링"] },
  integration: { title: "AI 시스템 통합: 인증·권한·시크릿", keywords: ["시스템 통합", "서비스 계정", "MCP 인증", "권한 회수", "AX 엔지니어링"] },
  prompting: { title: "LLM 프롬프트·컨텍스트 설계 기초", keywords: ["프롬프트 설계", "컨텍스트 엔지니어링", "프롬프트 인젝션", "AX 엔지니어링"] },
  ingestion: { title: "사내 문서 수집·파싱과 RAG 인덱스 갱신", keywords: ["문서 파싱", "청킹", "HWPX", "RAG 인덱스", "AX 엔지니어링"] },
  "vector-rag": { title: "벡터 RAG와 벡터 DB 고르기: 근사 검색과 필터", keywords: ["벡터 DB", "벡터 검색", "pgvector", "HNSW", "RAG", "AX 엔지니어링"] },
  "graph-rag": { title: "그래프 RAG: 지식 그래프 검색이 필요할 때", keywords: ["GraphRAG", "그래프 RAG", "지식 그래프", "Neo4j", "RAG", "AX 엔지니어링"] },
  "threat-model": { title: "AI 시스템 위협 모델과 권한 매트릭스", keywords: ["위협 모델링", "권한 매트릭스", "프롬프트 인젝션 방어", "AX 엔지니어링"] },
  "cost-control": { title: "LLM 비용 한도와 사용량 통제", keywords: ["LLM 비용 관리", "사용량 제한", "폴백", "AX 엔지니어링"] },
  reuse: { title: "AI 업무 시스템을 두 번째 업무로 재사용하기", keywords: ["재사용", "공통 기능", "버전 호환성", "AX 엔지니어링"] },
  "org-model": { title: "AX 조직 운영 모델과 확장 판단", keywords: ["AX 조직", "허브 앤드 스포크", "중앙 AI 팀", "AX 엔지니어 채용", "AX 엔지니어링"] },
  evidence: { title: "AX 캡스톤 증거 패키지 작성", keywords: ["캡스톤", "증거 기반 평가", "포트폴리오", "AX 엔지니어링"] },
  adoption: { title: "AI 도입 후 사용자 정착과 구 프로세스 폐기", keywords: ["사용자 수용 테스트", "변화 관리", "AI 도입 정착", "AX 엔지니어링"] },
  role: { title: "AX 엔지니어의 역할과 책임 경계", keywords: ["AX 엔지니어 역할", "AI 전환 직무", "역할 경계", "AX 엔지니어링"] },
  contract: { title: "AI 도입 전 문제 발견과 실행 계약", keywords: ["Non-AI 기준선", "실행 계약", "데이터 프로파일링", "AX 엔지니어링"] },
  analysis: { title: "업무 분석과 AI 도입 타당성 기준", keywords: ["업무 분석", "AI 도입 기준", "유스케이스 스코어카드", "AX 엔지니어링"] },
  automation: { title: "AI 업무 자동화 설계와 단계별 적용", keywords: ["AI 업무 자동화", "반복 업무 자동화", "AX 자동화", "AX 엔지니어링"] },
  models: { title: "LLM 모델 선택과 평가(Eval) 기준", keywords: ["LLM 평가", "Eval", "LLM 모델 비교", "프롬프트 평가", "AX 엔지니어링"] },
  local: { title: "로컬 LLM과 기업 사내 AI 인프라 도입", keywords: ["로컬 LLM", "온프레미스 AI", "기업 LLM 도입", "사내 GPU", "AX 엔지니어링"] },
  knowledge: { title: "사내 지식 검색과 RAG 아키텍처", keywords: ["사내 지식 검색", "RAG", "RAG 실습", "검색 증강 생성", "AX 엔지니어링"] },
  "tool-calling": { title: "도구 호출(Function Calling) API로 직접 짜기", keywords: ["도구 호출", "Function Calling", "tool_use", "tool_choice", "AI 에이전트", "AX 엔지니어링"] },
  "agent-frameworks": { title: "LangChain·LangGraph·LangSmith로 에이전트 만들기", keywords: ["LangChain", "LangGraph", "LangSmith", "에이전트 프레임워크", "AI 에이전트 메모리", "AX 엔지니어링"] },
  "multi-agent": { title: "멀티 에이전트 설계: 나눌 때와 나누지 않을 때", keywords: ["멀티 에이전트", "서브에이전트", "핸드오프", "에이전트 오케스트레이션", "AX 엔지니어링"] },
  agents: { title: "AI 에이전트와 MCP 도구 연결", keywords: ["AI 에이전트", "MCP", "도구 호출", "에이전트 설계", "AX 엔지니어링"] },
  workflow: { title: "AI 워크플로우와 승인·예외 처리", keywords: ["AI 워크플로우", "휴먼 인 더 루프", "승인 절차", "AX 엔지니어링"] },
  enterprise: { title: "기업 환경 AI 보안과 개인정보 보호", keywords: ["기업 AI 보안", "개인정보 비식별", "사내 AI 거버넌스", "AX 엔지니어링"] },
  operations: { title: "AI 시스템 운영 검증과 장애 복구", keywords: ["AI 운영", "LLMOps", "모니터링", "장애 복구", "AX 엔지니어링"] },
};

export async function generateMetadata({params}: Props): Promise<Metadata> {
  const lesson = find((await params).slug);
  const seo = AX_SEO[lesson.slug];
  // 다루는 내용은 설명 길이에 들어가는 만큼만 앞에서부터 적어요
  const topics = lesson.adds.split(" · ");
  const lists = topics.map((_, i) => `다루는 내용: ${topics.slice(0, topics.length - i).join(", ")}`);
  const tail = lists.find((x) => lesson.summary.length + x.length + 3 <= 160);
  return pageMeta({
    path: `/ax/${lesson.slug}/`,
    title: `${seo?.title ?? lesson.title} · AX 엔지니어링`,
    description: joinDescription([lesson.summary, tail]),
    modifiedTime: changed(lesson.slug),
    image: coverOf(lesson),
    imageAlt: `${lesson.title} 커버 일러스트`,
    type: "article",
    section: "AX 엔지니어링",
    keywords: seo?.keywords ?? [lesson.title, "AX 엔지니어링", "AI 업무 자동화", "AX 로드맵"],
  });
}

export default async function Lesson({params}: Props) {
  const lesson = find((await params).slug);
  const i = lessons.indexOf(lesson);
  const no = axNumber(i);
  const [intro, theoryHtml, practiceHtml] = await lessonText(lesson.slug);
  const slides = axSlides[lesson.slug] ?? [];
  const project = projects.find(p => p.slug === lesson.project);
  const part = parts.find(p => p.id === lesson.part)!;
  const extra = advanced.find(h => h.slug === lesson.extra);
  const to = (n: number) => ({href: `/ax/${lessons[n].slug}/`, title: `${axNumber(n)} · ${lessons[n].title}`});
  // 강의 사이에 끼는 실습 페이지: local 다음에 설계 시뮬레이터, evidence 앞에 캡스톤 워크벤치
  const between: Record<string, {href: string; title: string}> = {
    "local>cost-control": {href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기"},
    "org-model>evidence": {href: "/ax/workbench/", title: "계약 전에 입찰 서류 검토하기"},
  };
  const stopBefore = i ? between[`${lessons[i - 1].slug}>${lesson.slug}`] : undefined;
  const stopAfter = i + 1 < lessons.length ? between[`${lesson.slug}>${lessons[i + 1].slug}`] : undefined;
  const prev = stopBefore ? {label: "이전 실습", ...stopBefore}
    : i ? {label: "이전 강의", ...to(i - 1)} : {label: "이전", href: "/ax/", title: "강의 목록"};
  const next = stopAfter ? {label: "다음 실습", ...stopAfter}
    : i + 1 < lessons.length ? {label: "다음 강의", ...to(i + 1)} : {label: "다음", href: "/ax/", title: "AX 엔지니어링 허브"};
  const practiceLinks = [
    ...(["local", "enterprise"].includes(lesson.slug) ? [{href: "/ax/lab/", title: "우리 회사에 맞는 AI 설계하기", meta: "설계 시뮬레이터"}] : []),
    ...(project ? [{href: `/ax/projects/${project.slug}/`, title: project.title, meta: "브라우저 실무 실습"}] : []),
    ...(extra ? [{href: `/tips/harness/${extra.slug}/`, title: extra.title, meta: "실전 심화"}] : []),
  ];

  const tabs: ChapterTab[] = [
    { id: "theory", label: "이론 정리", hash: "theory", matchHashes: ["theory", "lesson"] },
    { id: "practice", label: "실무 · 실습", hash: "practice", matchHashes: ["practice", "practice-next"] },
    { id: "quiz", label: "확인 문제", hash: "check", count: lesson.quizzes.length, matchHashes: ["check", "quiz"] },
  ];

  return (
    <div className="ax-study">
      <JsonLd
        data={[
          breadcrumbJsonLd([
            ["AX 엔지니어링", "/ax/"],
            [`${no}강 · ${lesson.title}`, `/ax/${lesson.slug}/`],
          ]),
          learningResourceJsonLd({
            name: `AX 엔지니어링 ${no}강 · ${lesson.title}`,
            description: lesson.summary,
            path: `/ax/${lesson.slug}/`,
            image: coverOf(lesson),
            teaches: lesson.adds,
            dateModified: changed(lesson.slug),
            isPartOfName: `AX 엔지니어링 ${lessons.length}강`,
            isPartOfPath: "/ax/",
            keywords: [lesson.title, "AX 엔지니어링", "AI 실무"],
          }),
        ]}
      />
      <PageHead
        crumb={[["AX 엔지니어링", `/ax/#part-${part.id}`], [`${no}강`]]}
        title={lesson.title}
        lede={lesson.summary}
      />

      {slides.length > 0 && (
        <More label={`슬라이드 ${slides.length}장으로 먼저 훑어보기`}>
          <AxSlideDeck slug={lesson.slug} title={lesson.title} slides={slides} />
        </More>
      )}

      <ChapterTabs tabs={tabs} />

      <div id="panel-theory" role="tabpanel" aria-labelledby="tab-theory">
        <article className="ax-reading" id="theory">
          <div className="ax-intro" dangerouslySetInnerHTML={{ __html: intro }}/>
          <LessonGraphic slug={lesson.slug} />
          <div className="prose" dangerouslySetInnerHTML={{ __html: theoryHtml }}/>
        </article>
      </div>

      <div id="panel-practice" role="tabpanel" aria-labelledby="tab-practice">
        <section className="sec ax-practice-panel" id="practice-next">
          <SecHead title="바로 해 보는 실무 실습" />
          {(practiceLinks.length > 0 || lesson.lab) && <nav className="rows" aria-label="이어서 실습하기">
            {practiceLinks.map(p => (
              <Link className="row" key={p.href} href={p.href}>
                <span className="tx"><strong>{p.title}</strong><span>{p.meta}</span></span>
                <ChevronRight className="go" aria-hidden />
              </Link>
            ))}
            {lesson.lab && (
              <a className="row" href={`${REPO_URL}/tree/main/labs/${lesson.lab}`} target="_blank" rel="noopener">
                <span className="tx">
                  <strong>GitHub Python 코드 랩 · <code>labs/{lesson.lab}</code></strong>
                  <span>로컬 실행 · <code>cd labs &amp;&amp; pytest {lesson.lab}/tests</code></span>
                </span>
                <ChevronRight className="go" aria-hidden />
              </a>
            )}
          </nav>}
          {practiceHtml && (
            <div className="prose ax-practice-prose" dangerouslySetInnerHTML={{ __html: practiceHtml }} />
          )}
        </section>
      </div>

      <div id="panel-quiz" role="tabpanel" aria-labelledby="tab-quiz">
        <AxQuiz key={lesson.slug} quizzes={lesson.quizzes}/>
      </div>

      <nav className="pn ax-pager" aria-label="이전, 다음 강의">
        <Link href={prev.href}><span><small>{prev.label}</small><b>{prev.title}</b></span></Link>
        <Link className="r" href={next.href}><span><small>{next.label}</small><b>{next.title}</b></span></Link>
      </nav>
    </div>
  );
}
