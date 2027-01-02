// 챕터 화면의 "확인 문제" 자리예요. 챕터 화면(app/chapters/[dir]/page.tsx)이 "바로 쳐 보기" 다음, 교안 절 위에서 불러요.
// 데이터는 챕터 폴더의 quiz.json이에요. 번외는 extras/<이름>/quiz.json이고 no가 없어요. 문제가 없는 챕터는 null을 돌려줘요.
// 틀리면 "다시 보기" 버튼이 window.dispatchEvent(new CustomEvent("deck-go", { detail: 쪽 }))로 위 슬라이드를 그 쪽으로 열어요.
import type { Part } from "@/lib/chapter";
import { renderInline } from "@/lib/inline";
import { highlightCode } from "@/lib/highlight";
import { SecHead } from "@/components/ui";
import { loadQuiz, type QuizQ } from "./data";
import QuizBox, { type ViewPart, type ViewQ } from "./QuizBox";
import "./quiz.css";

/** 문제 코드의 언어를 모를 때 챕터 번호로 정해요: 파이썬 12~28·44~53, SQL 32~34·36~43, HTML 54~59, CSS 60~65, 자바스크립트 66~78, React/Next 80~, 나머지는 터미널 */
const langOfChapter = (no: number) =>
  (no >= 12 && no <= 28) || (no >= 44 && no <= 53)
    ? "python"
    : (no >= 32 && no <= 34) || (no >= 36 && no <= 43)
      ? "sql"
      : no >= 54 && no <= 59
        ? "html"
        : no >= 60 && no <= 65
          ? "css"
          : no >= 66 && no <= 78
            ? "javascript"
            : no >= 80
              ? "tsx"
              : "bash";
/** 번외는 번호가 없어서 이름으로 정해요: react-로 시작하면 tsx, 나머지는 터미널 */
const langOfExtra = (dir: string) => (dir.startsWith("extras/react-") ? "tsx" : "bash");

const viewOf = async (q: QuizQ, lang: string): Promise<ViewQ> => ({
  id: q.id,
  q: renderInline(q.q),
  code: q.code,
  codeHtml: q.code ? await highlightCode(q.code, q.verify === "py" ? "python" : lang) : undefined,
  choices: q.choices.map(renderInline),
  answer: q.answer,
  notes: q.notes?.map(renderInline),
  explain: renderInline(q.explain),
  page: q.page,
});
const langOf = (dir: string, no?: string) => (no ? langOfChapter(parseInt(no, 10)) : langOfExtra(dir));

/** 강의 본문 끝에 넣을 문제 하나. edit을 주면 그 문제에서 적은 칸만 바꾸고, 없으면 첫 문제예요. */
export async function firstQuestion(dir: string, no?: string, edit?: { id: string } & Partial<QuizQ>): Promise<ViewQ | null> {
  const all = loadQuiz(dir)?.parts.flatMap((p) => p.questions) ?? [];
  const q = edit ? all.find((x) => x.id === edit.id) : all[0];
  if (edit && !q) throw new Error(`${dir}/quiz.json에 ${edit.id} 문제가 없어요`);
  return q ? viewOf({ ...q, ...edit }, langOf(dir, no)) : null;
}

export default async function ChapterQuiz({ dir, no, parts }: { dir: string; no?: string; parts: Part[] }) {
  const quiz = loadQuiz(dir);
  if (!quiz) return null;
  const lang = langOf(dir, no);
  const view: ViewPart[] = await Promise.all(
    quiz.parts.filter((p) => p.questions.length).map(async (p) => {
      const meta = parts.find((x) => x.name === p.part);
      return {
        name: p.part,
        range: meta ? (meta.to > meta.from ? `${meta.from}–${meta.to}쪽` : `${meta.from}쪽`) : "",
        questions: await Promise.all(p.questions.map((q) => viewOf(q, lang))),
      };
    }),
  );
  const total = view.reduce((a, p) => a + p.questions.length, 0);
  if (!total) return null;
  return (
    <section className="sec quiz" id="quiz" aria-labelledby="quiz-h">
      <SecHead title={<span id="quiz-h">확인 문제</span>} right={<span className="cnt">{total}문제</span>} />
      <p className="quiz-lede">파트를 다 보면 풀어 보세요. 틀리면 그 내용이 있는 쪽으로 바로 넘어가요.</p>
      <QuizBox parts={view} />
    </section>
  );
}
