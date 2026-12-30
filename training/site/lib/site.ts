// 사이트 이름, 메뉴, 아이콘처럼 여러 화면이 같이 쓰는 값이에요. 브라우저 쪽 컴포넌트도 쓰니 node 모듈을 쓰지 않아요.
export const NAME = "AX Engineer Roadmap";
export const CONTACT = "woogi@memoriz.net";
export const COPYRIGHT = "메모리즈(강태욱)";
export const GITHUB_REPO = "woogi-kang/ax-engineer-roadmap";
export const REPO_URL = `https://github.com/${GITHUB_REPO}`;

/** 머리글 메뉴: [키, 이름, 주소] */
export const MENU = [
  ["roadmap", "로드맵", "/roadmap/"],
  ["lectures", "개발 기초", "/lectures/"],
  ["ax", "AX 엔지니어링", "/ax/"],
  ["tips", "실전 심화", "/tips/"],
  ["library", "사례·자료", "/cases/"],
  ["jobs", "채용 현황", "/library/jobs/"],
] as const;
export type MenuKey = (typeof MENU)[number][0];

/** 휴대폰 메뉴와 찾기 창에 머리글 메뉴와 함께 보이는 화면 */
export const MORE_LINKS = [
  ["시작하기", "/start/"],
  ["AX 엔지니어란?", "/ax-engineer/"],
  ["용어 사전", "/glossary/"],
  ["소식", "/updates/"],
  ["블로그", "/blog/"],
  ["이용 안내", "/legal/"],
] as const;

/** 바닥글의 배우는 순서: [키, 이름, 주소]. 키는 menuOf가 돌려주는 값과 맞춰요 */
export const FOOTER_PATH = [
  ["start", "시작하기", "/start/"],
  ["lectures", "개발 기초", "/lectures/"],
  ["ax", "AX 엔지니어링", "/ax/"],
  ["tips", "실전 심화", "/tips/"],
] as const;
export const FOOTER_FIND = [
  ["AX 엔지니어란?", "/ax-engineer/"],
  ["전체 로드맵", "/roadmap/"],
  ["사례·자료", "/cases/"],
  ["채용 현황", "/library/jobs/"],
  ["용어 사전", "/glossary/"],
  ["소식", "/updates/"],
  ["블로그", "/blog/"],
] as const;

export function menuOf(path: string): MenuKey | "" {
  const [, section, page] = path.split("/");
  if (section === "library") return page === "jobs" ? "jobs" : "library";
  if (section === "cases") return "library";
  if (section === "chapters" || section === "lectures") return "lectures";
  if (section === "extras" || section === "tips") return "tips";
  if (section === "start" || section === "ax-engineer") return "roadmap";
  if (section === "ax" || section === "roadmap") return section;
  return "";
}

/* 뜻이 있는 자리에만 쓰는 아이콘(lucide 이름) */
export const STAGE_IC: Record<number, string> = { 1: "compass", 2: "layers", 3: "workflow", 4: "flag", 5: "building" };
export const LIB_IC = { cases: "briefcase", public: "file-check", failures: "triangle-exclamation-point", templates: "clipboard-check", jobs: "chart-column" } as const;
export type LibKey = keyof typeof LIB_IC;
export const LIB_HREF: Record<LibKey, string> = { cases: "/library/", public: "/library/public/", failures: "/library/failures/", templates: "/library/templates/", jobs: "/library/jobs/" };
export const LIB_NAME: Record<LibKey, string> = { cases: "업무 사례", public: "공개 사례", failures: "실패 사례", templates: "템플릿", jobs: "채용 현황" };
/** 사례·자료 묶음(탭, /cases/ 목록, 목차). 채용 현황은 머리글 메뉴에만 둬요. */
export const LIB_GROUP = ["cases", "public", "failures", "templates"] as const satisfies readonly LibKey[];
export const CASE_IC: Record<string, string> = { "고객·매출": "messages-square", "사람·협업": "users", "재무·구매": "receipt", "데이터·운영": "database", "공통 기능·운영": "layers" };
/** 로드맵 단계 이름 줄이기: "직무 이해하기" → "직무 이해" */
const STAGE_SHORT: Record<string, string> = { "직무 이해하기": "직무 이해", "기술 기초 익히기": "기술 기초", "업무를 바꾸는 순서 익히기": "일하는 순서", "프로젝트로 결과물 만들기": "프로젝트", "사례로 적용 범위 넓히기": "사례 비교" };
export const stageShort = (t: string) => STAGE_SHORT[t] ?? t;
/** 챕터 이름의 괄호 풀이 빼기 */
export const shortTitle = (t: string) => t.replace(/\s*\(.*\)$/, "");
