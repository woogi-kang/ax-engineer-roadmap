// 파이썬 1강 본문. README의 "핵심 개념"을 줄여서 그림과 함께 보여 줘요. 설명 전체는 "더 보기"에 접어 두어요.
// 제목 id는 README의 제목 id와 겹치지 않게 지어요. 한 화면에 둘 다 있어요.
import CodeTrace from "@/components/CodeTrace";
import { Inline } from "./Inline";

const TYPES = [
  { k: "int", name: "정수", hint: "소수점이 없으면", v: <em>25</em> },
  { k: "float", name: "실수", hint: "소수점이 있으면", v: <>172<em>.5</em></> },
  { k: "str", name: "문자열", hint: "따옴표가 있으면", v: <><em>&quot;</em>kim<em>&quot;</em></> },
  { k: "bool", name: "불리언", hint: "참이나 거짓이면", v: "False" },
];
const CONVERT = [
  { from: ["str", '"3"'], by: "int()", to: ["int", "3"], note: "정수로 바꿔 계산해요" },
  { from: ["int", "3"], by: "str()", to: ["str", '"3"'], note: "문자열로 바꿔 이어 붙여요" },
  { from: ["float", "3.9"], by: "int()", to: ["int", "3"], note: "소수점 아래는 버려요" },
];
const STEPS = [["( )", "괄호"], ["**", "거듭제곱"], ["* / // %", "곱하기와 나누기"], ["+ -", "더하기와 빼기"]];

const COMPARE = [
  ["`>` `<`", "크다, 작다", "`age > 20`, `age < 20`", "`True`, `False`"],
  ["`==` `!=`", "같다, 다르다", "`age == 25`, `age != 25`", "`True`, `False`"],
  ["`>=` `<=`", "크거나 같다, 작거나 같다", "`age >= 25`, `age <= 24`", "`True`, `False`"],
];
const PROS = [
  ["계산기", "한 번만 계산할 때는 가장 빨라요", "식이 남지 않아서 가격이나 수량이 바뀌면 처음부터 다시 눌러야 해요"],
  ["엑셀", "가격을 바꾸면 합계가 바로 바뀌어요", "식에 `B2*C2`처럼 셀 주소만 있어서 무엇을 곱했는지 알려면 표를 찾아봐야 해요"],
  ["파이썬 변수", "`note * 2 + pen`처럼 무엇을 더했는지 식에서 읽을 수 있어요", "가격을 바꾼 뒤 합계 식을 다시 실행해야 하고, 문자열로 들어온 숫자는 `int()`로 직접 바꿔야 해요"],
];
const CHOOSE = [
  ["금액, 수량처럼 세거나 더하는 값", "`int`", "`4500`, `3`"],
  ["평균, 키처럼 소수점이 필요한 값", "`float`", "`172.5`"],
  ["이름, 계산에 쓰지 않는 번호", "`str`", "`\"kim\"`, 우편번호 `\"06236\"`"],
  ["회원인지, 쿠폰이 있는지처럼 둘 중 하나인 값", "`bool`", "`is_member = False`"],
];

function Table({ label, head, rows }: { label: string; head: string[]; rows: string[][] }) {
  return (
    <div className="prose">
      <div className="table-wrap">
        <table>
          <caption className="sr-only">{label}</caption>
          <thead><tr>{head.map((h) => <th key={h} scope="col">{h}</th>)}</tr></thead>
          <tbody>{rows.map((r) => <tr key={r[0]}>{r.map((v, i) => <td key={i}><Inline>{v}</Inline></td>)}</tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}

function Code({ code, out }: { code: string; out: string }) {
  return (
    <div className="lb-sql cb">
      <div className="lb-sql-h"><span>파이썬</span><button type="button" className="copy copy-tx" title="코드 복사" aria-label="코드 복사"><span className="cp">복사</span><span className="ck">복사했어요</span></button></div>
      <pre><code>{code}</code></pre>
      <div className="lb-sql-out"><span>실행 결과</span><samp style={{ whiteSpace: "pre-line" }}>{out}</samp></div>
    </div>
  );
}

export default function PythonBasics() {
  return (
    <>
      <h2 id="계산기로-구하던-주문-금액">실무 상황</h2>
      <p>문구 쇼핑몰 관리자가 계산기로 구하던 주문 금액과 상품권 잔액을 파이썬으로 옮겼어요. 4,500원짜리 스프링노트 두 개와 5,000원짜리 볼펜 한 개의 합계를 구하고, 2만 원짜리 상품권에서 그 금액을 빼요. 처음에는 계산기에 누르던 숫자를 그대로 적었어요.</p>
      <Code code={"print(4500 * 2 + 5000)\nprint(20000 - (4500 * 2 + 5000))"} out={"14000\n6000"} />
      <p>스프링노트 가격이 4,800원으로 오르면 두 줄에 있는 4500을 모두 찾아 고쳐야 해요. 첫째 줄만 고치면 합계는 14,600원으로 맞지만 잔액은 여전히 6,000원으로 나와요. 실제 잔액은 5,400원이니 고객에게 600원을 더 많이 알려 주게 돼요.</p>

      <h2 id="변수와-타입과-연산자">배우는 내용</h2>
      <p><Inline>{"변수는 값에 붙인 이름이에요. `note = 4500`을 실행하고 나면 4500을 써야 할 자리에 `note`라고 적으면 돼요. 이 강의에서는 변수를 만들고, 값의 종류인 타입을 확인하고 바꾸는 방법을 먼저 배워요. 그다음에는 `+`나 `>` 같은 기호인 연산자로 금액을 계산하고 두 값을 비교해요."}</Inline></p>

      <h2 id="변수와-타입이-필요한-이유">필요한 이유</h2>
      <p><Inline>{"가격을 변수에 넣으면 스프링노트 가격은 `note = 4500` 한 줄에만 있어요. 가격이 오르면 이 줄만 고치고 셀을 다시 실행해요. 그러면 합계와 잔액이 둘 다 맞게 나와요. 타입을 확인하지 않아서 계산이 틀리기도 해요. 파일에서 읽은 12는 숫자처럼 보여도 글자로 된 값인 문자열일 때가 많은데, 그러면 `\"12\" * 3`의 결과는 36이 아니라 12를 세 번 이어 붙인 `121212`가 돼요."}</Inline></p>

      <h2 id="변수에-값-넣기">변수에 값 넣기</h2>
      <p>합계 식을 실행하면 변수에는 계산을 마친 값만 들어가고, 어떤 식으로 구했는지는 남지 않아요. 그래서 나중에 가격을 바꿔도 합계는 예전 값 그대로예요. 한 줄씩 넘기면서 합계가 언제 바뀌는지 확인해 보세요.</p>
      <CodeTrace wide />

      <h2 id="값의-모양과-타입">타입 확인하고 바꾸기</h2>
      <p><Inline>{"변수의 타입은 넣은 값에 따라 정해져요. 숫자도 따옴표로 감싸면 문자열이라서 겉모습만으로는 구분하기 어려워요. 헷갈리면 `type()`으로 확인해요."}</Inline></p>
      <ul className="lb-types" aria-label="값의 모양으로 타입 구분하기">
        {TYPES.map((t) => (
          <li key={t.k} data-t={t.k}>
            <span>{t.hint}</span>
            <b>{t.v}</b>
            <span className="lb-type"><code>{t.k}</code> {t.name}</span>
          </li>
        ))}
      </ul>
      <p><Inline>{"타입을 바꾸려면 타입 이름 뒤 괄호에 값을 넣어요. `int(\"3.5\")`처럼 정수로 바꿀 수 없는 문자열을 넣으면 `ValueError`가 나요. 소수점이 있는 문자열은 `float()`로 바꿔요."}</Inline></p>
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

      <h2 id="몫과-나머지">몫과 나머지</h2>
      <p><Inline>{"`+`, `-`, `*`, `/`로 더하고 빼고 곱하고 나눠요. `/`의 결과는 항상 실수라서 `6 / 2`도 `3.0`이에요. 금액을 여러 명이 나눠 낼 때는 `//`로 한 사람이 낼 금액을, `%`로 남는 돈을 구해요."}</Inline></p>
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
      <p><Inline>{"아래 순위대로 계산하고, 순위가 같으면 왼쪽부터 계산해요. 다만 `**`가 이어질 때는 오른쪽부터 계산해요. 순서를 바꾸려면 먼저 계산할 부분을 괄호로 묶어요."}</Inline></p>
      <ol className="lb-stairs" aria-label="먼저 계산하는 순서">
        {STEPS.map(([sign, name]) => (
          <li key={sign}><code>{sign}</code><span>{name.split("와 ").map((x, i) => (i ? <span key={x}><span className="w">와</span> {x}</span> : x))}</span><i aria-hidden="true" /></li>
        ))}
      </ol>

      <h2 id="비교와-논리연산">비교하고 조건 잇기</h2>
      <p><Inline>{"두 값을 비교하면 결과가 `True`나 `False`로 나와요. `=`는 값을 넣는 기호이고, 같은지 비교할 때는 `==`를 써요. 아래 표는 `age`에 25를 넣고 비교한 결과예요."}</Inline></p>
      <Table label="비교 연산자 여섯 가지의 뜻과 결과" head={["기호", "뜻", "예", "결과"]} rows={COMPARE} />
      <p><Inline>{"조건이 두 개 이상이면 논리연산자인 `and`나 `or`로 이어요. `and`는 양쪽이 모두 `True`일 때만 결과가 `True`이고, `or`는 한쪽만 `True`여도 `True`예요. 또 다른 논리연산자인 `not`은 바로 뒤의 값을 반대로 바꿔요. 아래 코드는 15,000원 이상이고 쿠폰이 있으면 무료로 배송하고, 회원이거나 50,000원 이상이면 할인하는 조건이에요."}</Inline></p>
      <Code code={"is_member = False\nhas_coupon = True\ntotal = 18500\nprint(\"무료 배송:\", total >= 15000 and has_coupon)\nprint(\"할인:\", is_member or total >= 50000)"} out={"무료 배송: True\n할인: False"} />

      <h2 id="계산기와-엑셀과-비교">장단점</h2>
      <Table label="계산기, 엑셀, 파이썬 변수의 장점과 단점" head={["방법", "장점", "단점"]} rows={PROS} />
      <p><Inline>{"소수점이 있는 실수로 계산하면 작은 오차가 생겨서 금액이 1원 틀리기도 해요. 10,500원에서 30%를 할인하면 7,350원인데, `int(10500 * 0.7)`로 구하면 7,349원이 나와요. `10500 * 70 // 100`처럼 정수끼리 계산하면 `7350`이 정확히 나와요."}</Inline></p>

      <h2 id="값에-맞는-타입-고르기">선택 기준</h2>
      <Table label="다루는 값에 맞는 타입" head={["다루는 값", "타입", "예"]} rows={CHOOSE} />
      <p><Inline>{"우편번호나 전화번호는 숫자로 바꾸지 마세요. `int(\"06236\")`의 결과는 맨 앞의 0이 사라진 `6236`이에요."}</Inline></p>
      <p>식에 두 번 이상 나오거나 나중에 바뀔 수 있는 값은 변수로 만들어요. 상품이 수십 개면 변수도 수십 개가 필요하니, 이때는 2강에서 배울 리스트를 써요.</p>
    </>
  );
}
