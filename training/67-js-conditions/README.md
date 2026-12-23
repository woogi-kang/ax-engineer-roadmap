# 자바스크립트 2강 · 연산자와 조건문

> 1강에서 만든 `~/js-basics`의 `main.js`로 계산하고 비교해요. 비교 결과(true, false)에 따라 카페 주문마다 다른 금액을 내는 `if`, `else if`, 삼항 연산자, `switch`를 파이썬 프로그래밍 6강과 나란히 봐요. 결과는 VS Code 터미널에서 `node main.js`로 확인해요.

<!-- curriculum:top -->

| 슬&#8288;라&#8288;이&#8288;드 | 이전 챕터 | 다음 챕터 |
| --- | --- | --- |
| [브라우저로 열기](https://axroadmap.com/decks/67-js-conditions/js-conditions-slides.html) · [PDF 받기](https://axroadmap.com/decks/67-js-conditions/js-conditions-slides.pdf) | [자바스크립트 1강 · 자바스크립트 시작하기](../66-js-values) | [자바스크립트 3강 · 반복문](../68-js-loops) |

<!-- /curriculum:top -->

## 학습 목표

- 산술 연산자(`+ - * / % **`)와 `+=`, `++`로 주문 금액을 계산할 수 있어요.
- `"1" + 1`이 `"11"`이 되는 이유를 말하고, `Number()`와 `String()`으로 타입을 직접 바꿀 수 있어요.
- `===`와 `==`의 차이를 말하고, 비교할 때는 늘 `===`와 `!==`를 써요.
- `&&` `||` `!`를 파이썬의 `and` `or` `not`과 짝지어 조건을 묶을 수 있어요.
- `if` 안에서 false로 보는 값 여섯 개를 알고, 빈 배열 `[]`이 true라는 것을 기억해요.
- `if`, `else if`, `else`, 삼항 연산자, `switch`를 상황에 맞게 골라 쓸 수 있어요.
- 오류 없이 틀린 답을 내는 함정(`if` 안의 `=`, `9 <= hour < 18`, 빠진 `break`)을 알아봐요.

## 시작하기 전에

- 1강에서 Node.js를 설치하고 만든 `~/js-basics` 폴더를 VS Code로 열어요(File > Open Folder). 고칠 파일은 `main.js` 하나예요.
- Terminal > New Terminal(Windows `Ctrl+` 뒤에 `` ` ``, Mac `control+` 뒤에 `` ` ``)로 VS Code 아래쪽에 터미널을 열어요.
- `main.js`를 고쳐 저장한 뒤 터미널에 `node main.js`를 치면 `console.log` 결과가 찍혀요. 고칠 때마다 저장하고 다시 쳐요.
- `7 + 2` 같은 짧은 식은 터미널에 `node`만 쳐서 `>`가 나오면 바로 쳐요. 나올 때는 `.exit`를 쳐요(1강).
- 파이썬 프로그래밍 6강(`if` `elif` `else`, 한 줄 `if else`, `and` `or` `not`)과 비교하면서 봐요.

## 구성

| 파트 | 쪽 | 내용 |
| --- | --- | --- |
| 들어가기 | 1~3 | 표지, 순서, `js-basics` 폴더와 터미널에서 `node main.js` 치기 |
| 1 · 왜 필요한가와 큰 그림 | 4~6 | 한 잔에도 붙는 단체 할인, 계산·비교·갈림길 그림, 가장 작은 `if` |
| 2 · 연산과 형 변환 | 7~10 | 산술 연산과 없는 `//`, `+=` `++`, `"1" + 1`과 파이썬의 `TypeError`, `Number()` `String()`과 `NaN` |
| 3 · 비교와 논리 | 11~14 | 비교 연산과 소문자 `true`, `===`와 `==`, `&&` `||` `!`, 참 같은 값과 거짓 같은 값 |
| 4 · if와 switch | 15~22 | `if`와 `else`, `else if`, 삼항 연산자, `switch`, `switch`와 `else if` 비교, 빠진 `break`, case 겹쳐 쓰기, 파이썬과 비교표 |
| 5 · 오류와 함정 | 23~27 | `if` 안의 `=`, `9 <= hour < 18`, `"10" > "9"`, 파이썬 습관 세 가지, `switch`의 `===` |
| 6 · 실제 상황 | 28~30 | 주문 금액, 영업 시간, 폼에서 온 수량 검사 |
| 정리 | 31~33 | 막힐 때, 언제 무엇을 쓰는지, 한 장 요약 |

## 핵심 개념

```
값과 연산      price * qty            54000
비교           qty >= 10              true
갈림길         if (qty >= 10) { }     true면 중괄호 안을 실행
```

- 산술 연산자의 기호는 파이썬과 같아요. 0보다 큰 수를 계산할 때는 값도 같아요. 나누어떨어질 때 `6 / 2`를 파이썬은 `3.0`, JS는 `3`으로 찍어요.
- 음수의 나머지는 달라요. `-7 % 3`이 파이썬에서는 `2`, JS에서는 `-1`이에요. 0으로 나누면 파이썬은 `ZeroDivisionError`로 멈추고 JS는 `Infinity`가 나와요.
- 몫 `//`는 없어요. JS에서 `//` 뒤는 주석이라 `7 // 2`는 오류 없이 `7`이에요.
- `+`에 글자가 하나라도 끼면 이어 붙여요(`"1" + 1`은 `"11"`). `-` `*` `/`는 글자를 숫자로 바꿔 계산하고, 못 바꾸면 `NaN`이에요.
- 파이썬은 `"1" + 1`, `"3" - 1`, `"3" / 2`에서 `TypeError`로 멈춰요. `*`만 달라요. `"3" * 2`가 JS에서는 `6`이고, 파이썬에서는 글자를 두 번 반복한 `'33'`이에요.
- 폼이나 주소에서 온 값은 늘 글자예요. 계산하거나 비교하기 전에 `Number()`로 바꿔요. `Number("")`는 `0`이에요.
- `===`는 타입과 값이 모두 같아야 true예요. `==`는 타입을 바꿔서 비교해서 `1 == "1"`도 true예요. 늘 `===`, `!==`를 써요.
- `if` 안에서 false로 보는 값은 `false` `0` `""` `null` `undefined` `NaN` 여섯 개예요. 나머지는 모두 true이고, 빈 배열 `[]`도 true예요(파이썬은 False).
- `else if`는 위에서부터 처음 true인 블록 하나만 실행해요. 좁은 조건을 위에 써요.
- 삼항 연산자는 `조건 ? 참일 때 값 : 거짓일 때 값` 순서예요. 파이썬은 `값1 if 조건 else 값2`로 값이 먼저예요.
- `switch`는 값 하나를 `case`와 `===`로 견줘요. `case`마다 끝에 `break`를 붙여요. 빠뜨리면 아래 `case`까지 이어서 실행돼요.

## 실습

과제: `main.js`에 카페 주문 금액을 계산하는 코드를 써요. 단계마다 저장하고 터미널에서 `node main.js`를 쳐서 결과를 확인해요. 출력은 실제 Node.js 22(v22.23.5)로 실행한 결과예요.

1. 조건 없이 계산하면 한 잔에도 할인이 붙는 것을 봐요. `qty`를 12와 1로 바꿔 저장하고 실행해 봐요.

   ```javascript
   const price = 4500;
   const qty = 12;
   let total = price * qty;
   total = total * 0.9; // 단체 할인
   console.log("합계", total);
   ```

   ```bash
   node main.js
   ```

   ```
   합계 48600
   ```

   `qty`가 1이면 `합계 4050`이 찍혀요. 한 잔은 4500원이어야 해요.

2. 터미널에 `node`를 쳐서 `>`가 나오면 아래 식을 하나씩 쳐서 결과를 봐요. 다 보면 `.exit`로 나와요.

   ```javascript
   "1" + 1
   Number("3") + 1
   1 === "1"
   1 == "1"
   "10" > "9"
   Boolean([])
   ```

   ```
   '11'
   4
   false
   true
   false
   true
   ```

3. 1단계 코드에서 10잔 이상일 때만 할인하도록 `if`를 넣어요. 할인 줄을 아래처럼 중괄호로 감싸요.

   ```javascript
   if (qty >= 10) {
     total = total * 0.9; // 단체 할인
   }
   ```

   `qty`가 12면 `합계 48600`, 1이면 `합계 4500`이 나와야 해요. 두 값을 모두 넣어 확인해요.

   도장 개수에 따라 다른 혜택은 `else if`로 써요. `main.js` 내용을 지우고 새로 적어요.

   ```javascript
   const stamp = 7;
   if (stamp >= 10) {
     console.log("음료 한 잔 무료");
   } else if (stamp >= 5) {
     console.log("사이즈 업 무료");
   } else {
     console.log("도장을 더 모아요");
   }
   ```

   ```
   사이즈 업 무료
   ```

4. 사이즈별 추가 요금을 `switch`로 써요.

   ```javascript
   const size = "M";
   switch (size) {
     case "S":
       console.log("추가 요금 0원");
       break;
     case "M":
       console.log("추가 요금 500원");
       break;
     case "L":
       console.log("추가 요금 1000원");
       break;
     default:
       console.log("없는 사이즈예요");
   }
   ```

   ```
   추가 요금 500원
   ```

   이번에는 `break;` 세 줄을 모두 지워요. 몇 줄이 찍힐지 먼저 적어 보고 실행해요. `추가 요금 500원`부터 `없는 사이즈예요`까지 세 줄이 찍혀요. `case "M"` 아래의 `break;` 하나만 지우면 두 줄이에요.

5. 사이즈, 단체 할인, 쿠폰을 한 코드에서 계산해요. 아래 네 가지를 위에서부터 차례로 옮겨요.

   - 4500원짜리 음료를 12잔 주문해요.
   - 사이즈가 M이면 한 잔에 500원, L이면 한 잔에 1000원을 더해요. 이번 주문은 L이에요.
   - 10잔 이상이면 사이즈 요금까지 더한 금액에서 10%를 빼요.
   - 쿠폰이 있으면 마지막에 1000원을 빼요. 쿠폰 칸에는 `"WELCOME"`을 넣어요.

   ```
   합계 58400
   ```

   <details>
   <summary>답 보기</summary>

   ```javascript
   const price = 4500;
   const qty = 12;
   const size = "L";
   const coupon = "WELCOME";
   let total = price * qty;
   switch (size) {
     case "M":
       total += 500 * qty;
       break;
     case "L":
       total += 1000 * qty;
       break;
   }
   if (qty >= 10) {
     total *= 0.9;
   }
   if (coupon) {
     total -= 1000;
   }
   console.log("합계", total);
   ```

   </details>

6. 더 해 보기: 폼 수량 검사 [form.js](examples/js-basics/form.js)를 `main.js`에 붙여 넣어요. `qtyText`를 `"3"`, `""`, `"3잔"`, `"0"`으로 바꾸며 어느 블록이 실행되는지 봐요.

7. 더 해 보기: 영업 시간 검사 [hours.js](examples/js-basics/hours.js)를 붙여 넣고 `day`를 `"일"`, `hour`를 `23`으로 바꿔요. `지금은 문을 닫았어요 10시에 열어요`가 나와요. 그런데 다음 날인 월요일은 8시에 열어요. 밤 10시부터는 `내일 다시 와 주세요`를 찍도록 조건을 하나 더해 봐요.

   <details>
   <summary>답 보기</summary>

   마지막 `else` 앞에 `else if`를 하나 넣어요.

   ```javascript
   if (hour >= open && hour < 22) {
     console.log("지금 주문할 수 있어요");
   } else if (hour >= 22) {
     console.log("지금은 문을 닫았어요", "내일 다시 와 주세요");
   } else {
     console.log("지금은 문을 닫았어요", open + "시에 열어요");
   }
   ```

   </details>

## 명령어 요약

| 명령 | 하는 일 |
| --- | --- |
| `total += 1000;` | 더해서 다시 담기. `-=` `*=` `/=`도 같아요 |
| `count++;` | 1 더하기. `count--;`는 1 빼기 |
| `Number("3")` | 글자를 숫자로 바꿔요 |
| `String(3)` | 숫자를 글자로 바꿔요 |
| `qty === 10` | 타입과 값이 같은지 비교해요 |
| `qty !== 10` | 다른지 비교해요 |
| `hour >= 9 && hour < 18` | 둘 다 true일 때 true |
| `member \|\| qty >= 10` | 하나만 true여도 true |
| `!member` | true와 false를 뒤집어요 |
| `Boolean(값)` | 값을 true나 false로 봐요 |
| `if (조건) { } else if (조건) { } else { }` | 조건에 따라 블록 하나를 실행해요 |
| `member ? 500 : 0` | 둘 중 하나를 골라요 |
| `switch (size) { case "M": ... break; default: ... }` | 값 하나를 여러 경우와 견줘요 |

## 문제 해결

| 증상 | 원인 | 해결 |
| --- | --- | --- |
| 1을 더했는데 `31`이 나와요 | 글자에 숫자를 더하면 이어 붙여요 | `Number(값) + 1` |
| 같은 값인데 `false`예요 | `===`는 타입까지 견줘요 | `Number()`로 타입을 맞춰요 |
| `if`가 늘 실행되고 값이 바뀌어요 | 조건에 `=` 하나를 썼어요 | `===`로 고쳐요 |
| 저녁인데 영업 중이래요 | `9 <= hour < 18`을 썼어요 | `hour >= 9 && hour < 18` |
| `switch`가 여러 줄을 찍어요 | `break`를 빼먹었어요 | `case`마다 `break;` |
| `switch`가 늘 `default`로 가요 | 숫자 `2`와 글자 `"2"`를 견줬어요 | 타입을 맞추거나 `Number()`로 바꿔요 |
| `SyntaxError: Unexpected identifier 'qty'` | `if` 조건에 괄호가 없어요 | `if (qty > 3) {` |
| `SyntaxError: Unexpected token '{'` | `elif`를 썼거나 `else` 뒤에 `if`를 빼먹었어요 | `} else if (조건) {` |
| `SyntaxError: Unexpected end of input` | 닫는 중괄호 `}`가 모자라요 | `{`마다 짝이 되는 `}`를 찾아 닫아요 |
| `ReferenceError: True is not defined` | 대문자 `True`를 썼어요 | 소문자 `true` |

## 강사용

<details>
<summary>파일 구조와 다시 만드는 법</summary>

```
examples/
  js-basics/     실제 상황 세 가지(order.js, hours.js, form.js), main.js는 order.js와 같아요
slides/
  deck.json      슬라이드 순서와 파트 구분
  *.html         한 장에 한 파일 (1920×1080, 발표자 노트는 <aside>)
tools/
  cases.json     슬라이드에 나오는 main.js와 REPL 식
  demo_node.js   cases.json을 실제 Node.js로 실행해 터미널 출력을 색까지 모아요
  gen.py         이 챕터의 장 생성
  out/           node.json (Node.js 버전 포함)
js-conditions-slides.html   배포용 HTML
js-conditions-slides.pdf    슬라이드 PDF
```

- 터미널 줄은 `tools/demo_node.js`가 `main.js`를 `/Users/haneul/js-basics`에 두고 가상 터미널(`script`)에서 `node main.js`로 실행한 출력이에요. 그래서 숫자와 `true`가 노랗게 찍히는 Node의 색이 그대로예요. `>` 뒤의 식은 Node의 REPL에 하나씩 넣어 받은 결과예요. 실행은 리눅스의 Node.js 22.23.5로 했고, VS Code 창과 터미널 창은 그 출력을 옮겨 그린 그림이에요.
- Node 오류 아래의 `at ...` 스택 줄(8개)은 슬라이드에서 회색 한 줄로 줄였어요.
- 파이썬 비교 칸은 python3 3.13으로 실제로 실행한 출력이에요.
- 이 챕터는 `++`와 `--`를 `count++;`처럼 한 줄에 혼자 쓰는 모양만 보여 줘요. 3강 반복문에서 `i++`를 이어서 써요.

검사, HTML, PDF를 만드는 공용 도구(`check.js`, `boxcheck.js`, `playshots.js`, `build_player.js`, `export.js`)는 맨 위 [tools/](../tools)에 한 벌만 있어요. 명령은 이 폴더에서 쳐요.

```bash
node tools/demo_node.js
python3 tools/gen.py slides
node ../tools/check.js slides shots
node ../tools/boxcheck.js slides
node ../tools/build_player.js slides js-conditions-slides.html
node ../tools/export.js slides js-conditions-slides.pdf
```

</details>

---

<!-- curriculum:nav -->

[← 이전: 자바스크립트 1강 · 자바스크립트 시작하기](../66-js-values) · [커리큘럼](../README.md) · [다음: 자바스크립트 3강 · 반복문 →](../68-js-loops)

<!-- /curriculum:nav -->
