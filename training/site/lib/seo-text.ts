// 검색 결과에 보일 제목과 설명을 만드는 글자 도우미예요. 파일을 읽지 않아서 테스트에서 바로 불러 써요.

/** 구글 PC 검색 제목이 잘리는 폭(약 600px)이에요. 공식 글자 수 한도는 없어서 어림한 값으로 써요. */
export const TITLE_WIDTH = 600;

/** 검색 결과 제목 글꼴(20px)로 그렸을 때의 폭을 어림해요. */
export function titleWidth(text: string): number {
  let width = 0;
  for (const ch of text) {
    if (/[ᄀ-ᇿ　-鿿가-힯＀-￯]/.test(ch)) width += 18.4;
    else if (/[A-Z@%MW]/.test(ch)) width += 13;
    else if (/[\s.,:;'·il|!]/.test(ch)) width += 5.2;
    else width += 10;
  }
  return Math.round(width);
}

/** 앞에서부터 폭에 맞는 첫 제목을 골라요. 모두 넘치면 마지막(가장 짧은) 제목을 써요. */
export function fitTitle(candidates: string[], max = TITLE_WIDTH): string {
  return candidates.find((c) => titleWidth(c) <= max) ?? candidates[candidates.length - 1];
}

/** 문장 끝에 마침표가 없으면 붙여요. 문장을 이어 붙일 때 앞뒤가 한 문장처럼 읽히지 않게 해요. */
export function endSentence(text: string): string {
  const t = text.replace(/\s+/g, " ").trim();
  return !t || /[.!?…]$/.test(t) ? t : `${t}.`;
}

/** 첫 문장은 꼭 넣고, 뒤 문장은 길이 안에 통째로 들어갈 때만 이어 붙여요. */
export function joinDescription(parts: Array<string | undefined | false>, maxLen = 160): string {
  const list = parts.filter((p): p is string => Boolean(p)).map(endSentence);
  let out = list[0] ?? "";
  for (const part of list.slice(1)) {
    if (out.length + 1 + part.length > maxLen) break;
    out += ` ${part}`;
  }
  return out;
}

/** 긴 글은 문장이 끝나는 곳에서 자르고, 첫 문장부터 길면 쉼표나 띄어쓰기에서 잘라요. */
export function clipText(text: string, maxLen: number): string {
  const t = text.replace(/\s+/g, " ").trim();
  if (t.length <= maxLen) return t;
  const head = t.slice(0, maxLen);
  const sentence = Math.max(head.lastIndexOf(". "), head.lastIndexOf("? "), head.endsWith(".") ? maxLen - 1 : -1);
  if (sentence >= maxLen * 0.4) return head.slice(0, sentence + 1);
  const body = head.slice(0, maxLen - 1);
  const comma = body.lastIndexOf(", ");
  const cut = comma >= maxLen * 0.6 ? comma : body.lastIndexOf(" ");
  return `${body.slice(0, cut > 0 ? cut : maxLen - 1).replace(/[,\s]+$/, "")}…`;
}

type LessonName = { title: string; dir: string; track: string; stageTitle: string };

/* 사람들이 검색할 때 쓰는 과목 이름이에요. 분류(track)는 자바스크립트도 "웹", RAG도 "AI"라서 제목에 그대로 쓰면 뜻이 흐려져요. */
const SUBJECT: Record<string, string> = {
  "머신러닝 기초": "머신러닝",
  자바스크립트: "자바스크립트",
  FastAPI: "FastAPI",
  "로컬 LLM 시작하기": "로컬 LLM",
  "로컬 모델 골라 쓰기": "로컬 LLM",
  "LLM API와 프롬프팅": "LLM",
  RAG: "RAG",
  "도구 호출과 MCP": "MCP",
  "LangChain과 LangGraph": "LangChain",
  "AI 에이전트와 하네스": "AI 에이전트",
  "LLM 운영": "LLM 운영",
  "AI 에이전트 실무": "AI 에이전트",
  "풀스택 코드 구조": "클린 아키텍처",
};

/** 강의의 과목 이름(파이썬, 자바스크립트, RAG 같은)을 정해요. */
export function lessonSubject(c: LessonName): string {
  if (c.stageTitle === "SQL" || c.dir.includes("-sql-")) return "SQL";
  if (c.stageTitle === "HTML과 CSS") return c.dir.includes("-css-") ? "CSS" : "HTML";
  if (c.dir.startsWith("129-")) return "파이썬"; // FastAPI 과목에 있지만 파이썬 문법을 다뤄요
  if (c.dir.startsWith("130-")) return "HTTP";
  if (c.dir.startsWith("153-")) return "LLM"; // MCP보다 앞선 도구 호출 강의예요
  return SUBJECT[c.stageTitle] ?? c.track;
}

/** 과목 이름이 빠진 제목에만 과목을 앞에 붙여요. "반복문"은 "자바스크립트 반복문"이 돼요. */
export function lessonName(c: LessonName): string {
  const subject = lessonSubject(c);
  const title = c.title.toLowerCase();
  if (title.includes(subject.toLowerCase())) return c.title;
  // 제목에 이미 있는 말은 되풀이하지 않아요(AI 에이전트 + 서브에이전트, LangChain + LangGraph)
  if (subject === "AI 에이전트" && title.includes("에이전트")) return `AI ${c.title}`;
  if (subject === "LangChain" && /langgraph|langsmith/.test(title)) return c.title;
  if (subject === "로컬 LLM" && /온디바이스|llm/.test(title)) return c.title;
  if (subject === "LLM" && title.includes("프롬프트")) return `AI ${c.title}`;
  return `${subject} ${c.title}`;
}
