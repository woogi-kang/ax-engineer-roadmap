// 파이썬 1강 본문. 글 대신 그림으로 네 가지를 보여 줘요. 원문(README)의 설명은 "더 보기"에 접어 두어요.
import CodeTrace from "@/components/CodeTrace";
import { Inline } from "./Inline";

const TYPES = [
  { k: "int", name: "정수", hint: "숫자만", v: <em>25</em> },
  { k: "float", name: "실수", hint: "점이 있으면", v: <>172<em>.5</em></> },
  { k: "str", name: "글자", hint: "따옴표가 있으면", v: <><em>&quot;</em>kim<em>&quot;</em></> },
  { k: "bool", name: "불리언", hint: "참과 거짓", v: "False" },
];
const CONVERT = [
  { from: ["str", '"3"'], by: "int()", to: ["int", "3"], note: "숫자로 바꿔 계산해요" },
  { from: ["int", "3"], by: "str()", to: ["str", '"3"'], note: "글자로 바꿔 이어 붙여요" },
  { from: ["float", "3.9"], by: "int()", to: ["int", "3"], note: "소수점 아래는 버려요" },
];
const STEPS = [["( )", "괄호"], ["**", "거듭제곱"], ["* / // %", "곱하기와 나누기"], ["+ -", "더하기와 빼기"]];

export default function PythonBasics() {
  return (
    <>
      <h2 id="변수에-값-넣기">변수에 값 넣기</h2>
      <p>변수에는 식이 아니라 계산한 값이 들어가요.</p>
      <CodeTrace wide />

      <h2 id="값의-모양과-타입">변수 타입</h2>
      <p>값의 모양을 보면 타입을 알 수 있어요.</p>
      <ul className="lb-types" aria-label="값의 모양으로 타입 구분하기">
        {TYPES.map((t) => (
          <li key={t.k} data-t={t.k}>
            <span>{t.hint}</span>
            <b>{t.v}</b>
            <span className="lb-type"><code>{t.k}</code> {t.name}</span>
          </li>
        ))}
      </ul>
      <ul className="lb-conv" aria-label="타입을 바꾸면 값이 어떻게 되는지">
        {CONVERT.map((c) => (
          <li key={c.from[1] + c.by}>
            <code data-t={c.from[0]}>{c.from[1]}</code>
            <span className="lb-by">
              <code>{c.by}</code>
              <svg className="lb-arrow" viewBox="0 0 120 12" preserveAspectRatio="xMaxYMid slice" aria-hidden="true"><path d="M2 6h114M110 1l6 5l-6 5" /></svg>
            </span>
            <code data-t={c.to[0]}>{c.to[1]}</code>
            <span>{c.note}</span>
          </li>
        ))}
      </ul>

      <h2 id="몫과-나머지" className="lb-gap">몫과 나머지</h2>
      <figure className="lb-divide">
        <div className="lb-groups" role="img" aria-label="7을 3개씩 묶으면 두 묶음이 되고 하나가 남아요">
          <span className="g"><i /><i /><i /></span>
          <span className="g"><i /><i /><i /></span>
          <i className="left" />
          <b className="a" aria-hidden="true">두 묶음</b>
          <b className="b" aria-hidden="true">하나 남음</b>
        </div>
        <dl>
          <div><dt>7 // 3</dt><dd><b>2</b>몫</dd></div>
          <div className="left"><dt>7 % 3</dt><dd><b>1</b>나머지</dd></div>
        </dl>
      </figure>

      <h2 id="먼저-계산하는-순서">계산 순서</h2>
      <p><Inline>{"높은 계단부터 풀고, 같은 계단은 왼쪽부터 풀어요. `**`끼리만 오른쪽부터예요."}</Inline></p>
      <ol className="lb-stairs" aria-label="높은 계단부터 먼저 계산해요">
        {STEPS.map(([sign, name]) => (
          <li key={sign}><code>{sign}</code><span>{name.split("와 ").map((x, i) => (i ? <span key={x}><span className="w">와</span> {x}</span> : x))}</span><i aria-hidden="true" /></li>
        ))}
      </ol>
    </>
  );
}
