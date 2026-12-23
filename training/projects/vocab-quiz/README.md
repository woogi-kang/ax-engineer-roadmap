# 영단어 퀴즈 카드

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 자바스크립트 | 기초 | 3시간 | 자바스크립트 1~12강 |

<!-- /curriculum:top -->

> 단어 배열로 퀴즈 카드를 그리고, 칸에 적은 답을 채점해 점수를 매기는 페이지를 만들어요. 단어장은 느린 서버를 흉내 낸 Promise로 받아 와요. 자바스크립트 과목에서 배운 배열 메서드, JSON과 파일, DOM, 이벤트, 예외 처리, 펼치기와 `?.` `??`, 비동기를 프로젝트 하나에서 다시 써요.

## 완성하면

결과물은 두 가지예요. 터미널에서 도는 연습 파일 `practice.js`가 단어 배열을 다루고 채점 함수를 시험해 봐요. 브라우저에서 도는 퀴즈 페이지는 `index.html`이 `words.js`와 `main.js`를 차례로 읽고, `main.js`가 1초 뒤에 받은 `WORDS`로 카드를 그려 채점해요.

![완성 화면: 퀴즈 카드의 기본, 맞음(초록), 틀림(빨강), 점수 네 상태](./img/vocab-quiz-card-states.png)

**기대 결과**
- `node practice.js`의 출력이 아래 블록과 같아요. 한 번 더 치면 마지막 줄만 `오답 노트 2개: river, river`로 바뀌어요.
- 페이지를 열면 `단어장을 불러오는 중이에요...`가 1초 보이다가 `단어 8개 중 4개로 퀴즈를 내요`로 바뀌고, `1 / 4`, `도서관`, `예문: 아직 없어요`가 든 첫 카드가 나와요. 예시 답안의 설정 `{ count: 4, level: 2 }` 기준이에요.
- 맞게 적고 확인을 누르면(Enter도 돼요) 카드가 초록이 되고 `맞았어요!`가 나와요. 틀리면 빨강이 되고 `아쉬워요. 정답은 library이에요`처럼 정답이 나와요.
- 네 번째 카드 뒤에 다음 카드를 누르면 `점수: 2 / 4`, `잘했어요`, `다시 볼 단어: library, weather`처럼 점수와 틀린 단어가 나와요(두 장 틀렸을 때). 다 맞히면 `점수: 4 / 4`, `만점이에요!`, `틀린 단어가 없어요`예요.
- 뜻이 없는 `zebra`는 `뜻 준비 중`, 예문이 없는 `book`과 `library`는 `예문: 아직 없어요`로 보여요. 어느 카드에도 `undefined`가 없어요.
- `failLoad`를 `true`로 바꾸면 페이지가 멈추지 않고 `단어장을 불러오지 못했어요. 새로고침해서 다시 해 봐요`가 떠요.

**결과물**
| 파일 | 자리 | 내용 |
| --- | --- | --- |
| `practice.js` | `~/vocab-quiz/practice.js` | 1~2단계 연습 코드. 단어 배열 다루기, 채점 함수, JSON 파일 저장 |
| `words.json` | `~/vocab-quiz/words.json` | `practice.js`를 실행하면 생기는 단어장 파일 |
| `wrong.json` | `~/vocab-quiz/wrong.json` | `practice.js`를 실행할 때마다 틀린 단어가 쌓이는 오답 노트 |
| `index.html`, `style.css` | `~/vocab-quiz/` | 시작 파일 그대로인 퀴즈 페이지 뼈대와 모양 |
| `words.js` | `~/vocab-quiz/words.js` | 시작 파일 그대로인 브라우저용 단어장(`WORDS` 8개) |
| `main.js` | `~/vocab-quiz/main.js` | 3~6단계에서 채우는 퀴즈 코드 |

`node practice.js`를 처음 치면 이렇게 나와요. 이 출력과 똑같이 만드는 게 목표예요.

```text
== 단어장 ==
모두 8개
apple, book, river, window, library, promise, zebra, weather
쉬운 단어 4개: apple, book, river, window
promise의 뜻: 약속
banana 찾기: undefined
뜻이 빠진 단어가 있나요? true
모든 단어에 레벨이 있나요? true
짧은 단어부터: book, apple, river, zebra, window, library, promise, weather
원래 순서 그대로: apple, book

== 채점 ==
apple ← Apple 맞음
river ← rivr 틀림
promise ← promise 맞음
점수: 2 / 3 잘했어요
한 번 더 해 봐요 / 만점이에요!

== 파일 ==
읽은 값: string [
되살린 값: object 8개
{
  en: 'zebra',
  level: 2,
  example: { sentence: 'A _____ has black and white stripes.' }
}
오답 노트 1개: river
```

한 번 더 치면 마지막 줄만 바뀌어요. 틀린 단어가 오답 노트 파일에 쌓이기 때문이에요.

```text
오답 노트 2개: river, river
```

## 준비

- Node.js: [자바스크립트 시작하기](../../66-js-values)에서 설치했어요. `node -v`가 `v22` 이상이면 돼요.
- VS Code와 Live Preview, Prettier: [HTML 문서 구조](../../54-html-basics)에서 설치하고 설정한 그대로 써요.
- 폴더: `mkdir ~/vocab-quiz`로 만들고 VS Code에서 File > Open Folder로 열어요.
- [시작 파일](./starter/) 다섯 개를 받아 폴더에 넣어요.
  - [practice.js](./starter/practice.js): 1~2단계에서 터미널로 돌리는 연습 파일이에요. 단어 배열과 할 일 주석이 들어 있어요.
  - [words.js](./starter/words.js): 브라우저에서 쓰는 단어장이에요. 고치지 않아요.
  - [index.html](./starter/index.html), [style.css](./starter/style.css): 퀴즈 페이지의 뼈대와 모양이에요. 고치지 않아도 돼요.
  - [main.js](./starter/main.js): 3~6단계에서 채울 파일이에요. 할 일 순서만 주석으로 적어 뒀어요.
- 단어 하나는 `{ en: "apple", ko: "사과", level: 1, example: { sentence: "I eat an _____ every morning." } }` 모양이에요. 순서는 `apple, book, river, window, library, promise, zebra, weather`이고, 앞의 네 개가 level 1, 뒤의 네 개가 level 2예요. `zebra`는 뜻(`ko`)이 없고, `book`과 `library`는 예문(`example`)이 없어요. 일부러 비워 둔 거예요.

## 단계

### 1. 터미널에서 단어 배열을 다루고 점수 함수를 만들어요

**목표**: `node practice.js`가 `== 단어장 ==`과 `== 채점 ==` 두 묶음을 완성 화면과 똑같이 찍어요.

**할 일**
1. `practice.js`의 주석을 위에서부터 코드로 바꿔요.
2. 단어 수, 영어 철자 목록, level 1 단어를 찍어요. 철자 목록은 `map`으로 뽑아 `join(", ")`으로 이어요.
3. `find`로 `promise`의 뜻을 찍고, 없는 `banana`도 찾아서 찍어요.
4. `some`으로 뜻이 빠진 단어가 있는지, `every`로 모든 단어에 레벨이 있는지 물어요.
5. 철자가 짧은 단어부터 줄 세워 찍어요. 다 찍은 뒤 `WORDS[0]`, `WORDS[1]`을 찍어요.
6. `checkAnswer(word, given)`, `grade(results)`, `scoreMessage(right, total)` 세 함수를 만들고 `answers` 세 개를 채점해요.
7. `node practice.js`로 실행해요.

**꼭 지킬 것**
- 함수 이름은 `checkAnswer`, `grade`, `scoreMessage`예요. 4단계에서 `main.js`로 그대로 옮겨 써요.
- `checkAnswer`는 `Apple`처럼 대문자로 적어도 맞게 채점해요.
- `scoreMessage`는 다 맞히면 `만점이에요!`, 절반 이상이면 `잘했어요`, 그 밑이면 `한 번 더 해 봐요`를 돌려줘요.

**완료 기준**
- `banana 찾기: undefined`, `뜻이 빠진 단어가 있나요? true`, `모든 단어에 레벨이 있나요? true`가 나와요.
- `짧은 단어부터: book, apple, river, zebra, window, library, promise, weather` 다음 줄이 `원래 순서 그대로: apple, book`이에요.
- `== 채점 ==` 아래가 `apple ← Apple 맞음`, `river ← rivr 틀림`, `promise ← promise 맞음`, `점수: 2 / 3 잘했어요`, `한 번 더 해 봐요 / 만점이에요!` 다섯 줄이에요.

<details><summary>힌트</summary>

`원래 순서 그대로` 줄이 `book, apple`로 나오면 `sort`가 원본을 바꾼 거예요. 가격 배열이라면 `prices.slice().sort((a, b) => a - b)`처럼 복사본을 줄 세워요. 단어는 객체라서 `a`와 `b`에서 무엇을 꺼내 빼야 짧은 순서가 될지 생각해 봐요.

맞힌 수는 `reduce`로 세요. 가격 합계는 `prices.reduce((sum, p) => sum + p, 0)`이에요. 여기서는 맞은 답일 때만 1을 더하고, 틀린 답이면 `sum`을 그대로 돌려줘요. 처음 값 `0`을 빼면 첫 칸의 객체에 1을 더해서 점수에 `[object Object]1`이 나와요.

</details>

다시 볼 강의: [배열과 객체](../../70-js-arrays-objects), [배열 메서드](../../71-js-arrays-2), [함수](../../69-js-functions), [연산자와 조건문](../../67-js-conditions)

### 2. 단어장과 오답 노트를 JSON 파일로 남겨요

**목표**: `practice.js`가 `words.json`을 쓰고 다시 읽으며, 실행할 때마다 `wrong.json`에 틀린 단어를 쌓아요.

**할 일**
1. 파일 맨 위의 `const fs = require("fs");`는 그대로 두고, 1단계 코드 아래에 이어 적어요.
2. `WORDS`를 `JSON.stringify(WORDS, null, 2)`로 바꿔 `words.json`에 저장해요.
3. 저장한 파일을 다시 읽어 `typeof`와 첫 글자를 찍어요.
4. `JSON.parse`로 되살려 `typeof`, 개수, 7번째 칸(`loaded[6]`)을 찍어요.
5. 이번에 틀린 단어를 `wrong.json`에 쌓아요. 파일이 있으면 읽어서 이어 붙이고, 없으면 빈 배열로 시작해요.
6. `node practice.js`를 두 번 실행해요.

**꼭 지킬 것**
- 파일 이름은 `words.json`, `wrong.json`이에요.

**완료 기준**
- VS Code 파일 목록에 `words.json`과 `wrong.json`이 생겨요.
- `== 파일 ==` 아래에 `읽은 값: string [`, `되살린 값: object 8개`, 그리고 `en: 'zebra'`가 든 객체가 찍혀요.
- 첫 실행의 마지막 줄은 `오답 노트 1개: river`, 두 번째 실행은 `오답 노트 2개: river, river`예요.

<details><summary>힌트</summary>

`fs.existsSync("wrong.json")`으로 파일이 있는지 먼저 물어요. 이어 붙일 때는 `[...saved, ...wrongNow]`처럼 펼치기를 써요. 처음부터 다시 해 보고 싶으면 `wrong.json`을 지우고 실행해요.

</details>

다시 볼 강의: [JSON 다루기](../../72-js-json)

### 3. 브라우저에 첫 카드를 그려요

**목표**: Live Preview로 연 `index.html`에 `WORDS`의 첫 단어로 만든 카드 한 장이 보여요.

**할 일**
1. Live Preview로 `index.html`을 열어요. 맨 아래 `script` 두 줄 중 위의 `words.js`가 먼저 읽혀서, `main.js`에서는 `WORDS`를 그냥 쓰면 돼요.
2. `main.js`에서 `querySelector`로 `#status`, `#card`, `#answer-form`, `#answer`, `#result`, `#next`를 찾아 둬요.
3. 몇 번째 카드인지 셀 `index`(처음 값 `0`), 퀴즈에 낼 단어를 담을 `quizWords`를 만들어요. 이 단계에서는 `quizWords = WORDS.slice(0, 4);`로 시작해요.
4. `showCard(word)` 함수를 만들어요. 카드 안을 `card.textContent = "";`로 비우고, `createElement`로 세 줄을 만들어 `append`해요.
   - 번호 `p`: `${index + 1} / ${quizWords.length}`
   - 뜻 `h2`: `word.ko`
   - 예문 `p`: `예문: ` 뒤에 `word.example.sentence`
5. 예문 줄은 `if (word.example)`로 감싸서 예문이 있는 단어에만 붙여요. 예문이 없는 `book`에서 오류가 나지 않게 하려는 거예요. 6단계에서 `?.`와 `??`로 바꿔요.
6. 맨 아래에서 `showCard(quizWords[0]);`을 불러요.

**꼭 지킬 것**
- `index.html`, `words.js`는 고치지 않아요. 태그 `id`는 위 여섯 개를 그대로 써요.

**완료 기준**
- 카드에 `1 / 4`, `사과`, `예문: I eat an _____ every morning.` 세 줄이 보여요.
- F12 Console에 빨간 줄이 없어요. `favicon.ico` 404 한 줄은 떠도 괜찮아요. Chrome이 탭에 그릴 작은 그림을 찾다가 못 찾은 거예요.

![index.html이 words.js 다음 main.js를 읽어 WORDS를 나눠 쓰는 구조](./img/vocab-quiz-scripts.png)

<details><summary>힌트</summary>

`node main.js`로 돌리면 `ReferenceError: document is not defined`가 나요. `main.js`는 브라우저에서만 돌아요. 화면이 비면 F12 Console에서 빨간 줄을 먼저 보고, Elements에서 `#card` 안에 태그가 붙었는지 봐요.

</details>

다시 볼 강의: [DOM 조작](../../74-js-dom)

### 4. 답을 받아 채점하고 맞힘과 틀림을 칠해요

**목표**: 카드 네 장을 차례로 풀면 맞힘은 초록, 틀림은 빨강으로 칠해지고 마지막에 점수가 나와요.

**할 일**
1. 1단계의 세 함수를 `main.js`로 옮겨 와요.
2. 채점 결과를 모을 `results` 배열과, 이번 카드에 답을 냈는지 기억할 `answered` 변수(처음 값 `false`)를 만들어요.
3. form에 `submit` 이벤트를 걸어요. 첫 줄은 `event.preventDefault();`예요.
4. 칸의 `value`를 `checkAnswer`로 채점하고, 결과를 `{ en, given, correct }` 모양으로 `results`에 `push`해요. `answered`를 `true`로 바꿔요.
5. 맞으면 카드에 `right` class를 붙이고 `#result`에 `맞았어요!`를 적어요. 틀리면 `wrong` class를 붙이고 `` `아쉬워요. 정답은 ${word.en}이에요` ``를 적어요.
6. `answered`가 이미 `true`면 submit에서 바로 `return`해서 두 번 채점하지 않게 해요.
7. 다음 카드 버튼에 `click`을 걸어요. 답을 안 냈으면 `#result`에 `먼저 답을 적고 확인을 눌러요`만 적고 끝내요.
8. 답을 냈고 마지막 카드가 아니면 `index`를 1 올려 `showCard`를 불러요. `showCard` 안에서 `right`와 `wrong` class를 떼고, `#result`와 칸을 비우고, `answered`를 `false`로 돌려요.
9. 마지막 카드면 `right`와 `wrong` class를 떼고, 카드 자리에 `점수: 맞힌 수 / 전체`와 `scoreMessage`의 글을 그려요. 그리고 `#result`에 `다시 볼 단어: ...`를 적어요. 다 맞혔으면 `틀린 단어가 없어요`예요.

**꼭 지킬 것**
- 색은 `style.css`에 있는 `right`, `wrong` class로만 칠해요.

**완료 기준**
- 첫 카드에 `apple`을 적고 확인을 누르면 카드가 초록이 되고 `맞았어요!`가 나와요. 확인을 한 번 더 눌러도 그대로예요.
- 두 번째 카드 `2 / 4` `책`에 `boook`을 적으면 카드가 빨강이 되고 `아쉬워요. 정답은 book이에요`가 나와요.
- 답을 안 내고 다음 카드를 누르면 `먼저 답을 적고 확인을 눌러요`만 나오고 카드는 그대로예요.
- `apple`, `book`, `river`, `window` 중 `book`과 `window`를 틀리면 마지막에 `점수: 2 / 4`, `잘했어요`, `다시 볼 단어: book, window`가 나와요.

<details><summary>힌트</summary>

새 카드를 그릴 때는 `classList.remove("right")`와 `classList.remove("wrong")`로 지난 색을 떼요. 칸을 비울 때는 `answerInput.value = "";`처럼 `textContent`와 같은 방법으로 `value`에 빈 글자를 넣어요.

</details>

다시 볼 강의: [이벤트 처리](../../75-js-events), [DOM 조작](../../74-js-dom)

### 5. 느린 서버에서 단어장을 받아 와요

**목표**: 페이지를 열면 1초 동안 불러오는 중 안내가 보이고, 단어장이 오면 첫 카드가, 실패하면 안내 문구가 나와요.

**할 일**
1. `loadWords()`를 만들어요. `new Promise`를 돌려주고, 안에서 `setTimeout`으로 1초(`1000`)를 기다린 뒤 `resolve(WORDS)`해요.
2. 맨 위에 `const failLoad = false;`를 두고, `true`면 `reject(new Error("단어장을 불러오지 못했어요"))`하게 해요.
3. 3단계의 `quizWords = WORDS.slice(0, 4);`와 맨 아래 `showCard(quizWords[0]);`을 지우고, `quizWords`는 빈 배열 `[]`로 시작해요.
4. `async function start()`를 만들어요. 먼저 `#status`에 `단어장을 불러오는 중이에요...`를 적어요.
5. `await loadWords()`로 받은 단어에서 앞의 네 개로 `quizWords`를 채우고, `#status`에 `` `단어 ${words.length}개 중 ${quizWords.length}개로 퀴즈를 내요` ``를 적은 뒤 첫 카드를 그려요.
6. 4~5번을 `try`와 `catch`로 감싸요. 실패하면 `#status`에 `` `${error.message}. 새로고침해서 다시 해 봐요` ``를 적어요.
7. submit에서 `quizWords.length === 0`이면 바로 `return`해서, 단어장이 오기 전에 확인을 눌러도 아무 일도 안 일어나게 해요.
8. 맨 아래에서 `start();`를 불러요.
9. `failLoad`를 `true`로 바꿔 저장하고 확인한 뒤 다시 `false`로 돌려요.

**완료 기준**
- 새로고침하면 `단어장을 불러오는 중이에요...`가 1초 보이다가 `단어 8개 중 4개로 퀴즈를 내요`로 바뀌고 `1 / 4` `사과` 카드가 나와요.
- 불러오는 1초 안에 칸에 글을 적고 확인을 눌러도 카드는 비어 있고 Console에 `favicon.ico` 404 말고는 빨간 줄이 없어요.
- `failLoad`가 `true`면 1초 뒤 `단어장을 불러오지 못했어요. 새로고침해서 다시 해 봐요`가 나오고 카드는 그려지지 않아요.

![start()가 1초 기다린 뒤 첫 카드나 실패 안내로 갈리는 흐름](./img/vocab-quiz-loading.png)

<details><summary>힌트</summary>

`const words = loadWords();`처럼 `await`를 빼면 단어장이 아니라 Promise가 담겨요. `await`는 `async`를 붙인 함수 안에서만 써요. 맨 아래에서 `start();`를 불러야 시작돼요.

</details>

다시 볼 강의: [동기와 비동기](../../78-js-async), [예외 처리](../../76-js-try-catch)

### 6. 빠진 값은 기본값으로, 설정은 펼치기로 덮어써요

**목표**: 뜻이나 예문이 없는 카드에도 `undefined`가 안 보이고, 문제 수와 레벨을 `mySettings` 한 곳에서 바꿔요.

**할 일**
1. 뜻은 `word.ko ?? "뜻 준비 중"`, 예문은 `word.example?.sentence ?? "아직 없어요"`로 바꿔요. 3단계의 `if (word.example)`는 이제 지워요.
2. 흩어진 설정을 `defaultSettings` 객체 하나로 모아요. 문제 수 `count: 5`, 레벨 `level: "all"`, 예문 보이기 `showExample: true`, 기다리는 시간 `delay: 1000`, 실패 흉내 `failLoad: false`예요.
3. 바꾸고 싶은 것만 적은 `mySettings`를 만들어 `const settings = { ...defaultSettings, ...mySettings };`로 합쳐요.
4. 5단계의 `failLoad`, `1000`, 앞의 네 개 자르기를 `settings.failLoad`, `settings.delay`, `settings.count`로 바꿔요. 예문 줄은 `settings.showExample`이 `true`일 때만 붙여요.
5. 레벨이 `"all"`이 아니면 `filter`로 그 레벨만 골라요. 고른 단어가 하나도 없으면 `throw new Error("고른 레벨에 단어가 없어요")`로 알려서 5단계의 `catch`가 받게 해요.
6. `mySettings`를 아래 세 가지로 바꿔 가며 저장하고 새로고침해요.

| `mySettings` | 나오는 카드 |
| --- | --- |
| `{}` | `apple`, `book`, `river`, `window`, `library` 5장 |
| `{ count: 4, level: 2 }` | `library`, `promise`, `zebra`, `weather` 4장 |
| `{ level: 3 }` | 없음(안내 문구) |

**꼭 지킬 것**
- 합칠 때 `defaultSettings`를 앞에, `mySettings`를 뒤에 펼쳐요.

**완료 기준**
- `{}`이면 `단어 8개 중 5개로 퀴즈를 내요`이고, `2 / 5` 카드는 `책`과 `예문: 아직 없어요`, `5 / 5` 카드는 `도서관`과 `예문: 아직 없어요`예요.
- `{ count: 4, level: 2 }`이면 `단어 8개 중 4개로 퀴즈를 내요`이고, `1 / 4` 카드는 `도서관`과 `예문: 아직 없어요`, `3 / 4` 카드는 `뜻 준비 중`과 `예문: A _____ has black and white stripes.`예요.
- `book`, `library`, `zebra` 세 카드는 한 설정으로 다 볼 수 없어서 위 두 설정으로 나눠 확인해요. 어느 카드에도 `undefined`가 없어요.
- `{ level: 3 }`이면 1초 뒤 `고른 레벨에 단어가 없어요. 새로고침해서 다시 해 봐요`가 나와요.

<details><summary>힌트</summary>

펼치기는 뒤에 적은 값이 이겨요. `{ ...mySettings, ...defaultSettings }`로 순서를 바꾸면 내 설정이 모두 덮여 사라져요. 예문을 `word.example.sentence ?? "아직 없어요"`처럼 `?.` 없이 적으면, 예문 칸이 통째로 없는 `book`에서 `TypeError`가 나요.

</details>

다시 볼 강의: [전개 구문과 옵셔널 체이닝](../../77-js-spread-nullish), [예외 처리](../../76-js-try-catch)

## 마무리 체크리스트

- [ ] `node practice.js`의 출력이 완성 화면과 같고, 한 번 더 치면 마지막 줄이 `오답 노트 2개: river, river`예요
- [ ] 줄 세운 뒤에도 `원래 순서 그대로: apple, book`이 나와요
- [ ] 페이지를 열면 `단어장을 불러오는 중이에요...`가 1초 보이고, `failLoad: true`면 멈추지 않고 `단어장을 불러오지 못했어요. 새로고침해서 다시 해 봐요`가 떠요
- [ ] 맞힌 카드는 초록, 틀린 카드는 빨강이 되고, 마지막 카드 뒤에 `점수: n / 4`와 다시 볼 단어가 나와요
- [ ] `{}`와 `{ count: 4, level: 2 }` 두 설정에서 `book`, `library`, `zebra` 카드에 `undefined`가 보이지 않아요
- [ ] 문제 수와 레벨은 `mySettings` 한 곳만 고쳐서 바꿔요

## 더 해 보기

- 오답 노트에 이미 있는 단어는 다시 넣지 않게 해 보세요. `includes`로 물어보면 돼요.
- 점수가 나온 뒤 "틀린 단어만 다시" 버튼을 만들어, 틀린 단어로만 퀴즈를 한 번 더 내 보세요.
- 카드마다 "첫 글자 보기" 버튼을 붙여 `word.en[0]`을 보여 주고, 힌트를 본 카드는 점수 화면에 따로 표시해 보세요.

## 예시 답안

다 해 본 뒤에 비교해 보세요. 이름과 줄 순서가 달라도 같은 일을 하면 괜찮아요. 파일은 [solution](./solution) 폴더에도 있어요.

`practice.js` (맨 위의 `require` 줄과 `WORDS` 배열은 시작 파일과 같아서 뺐어요)

```javascript
// 1. 단어 배열 다루기
console.log("== 단어장 ==");
console.log(`모두 ${WORDS.length}개`);
console.log(WORDS.map((w) => w.en).join(", "));

const easy = WORDS.filter((w) => w.level === 1);
console.log(`쉬운 단어 ${easy.length}개: ${easy.map((w) => w.en).join(", ")}`);

const hit = WORDS.find((w) => w.en === "promise");
if (hit) {
  console.log(`promise의 뜻: ${hit.ko}`);
}
console.log(
  "banana 찾기:",
  WORDS.find((w) => w.en === "banana"),
);

console.log(
  "뜻이 빠진 단어가 있나요?",
  WORDS.some((w) => !w.ko),
);
console.log(
  "모든 단어에 레벨이 있나요?",
  WORDS.every((w) => w.level > 0),
);

const byLength = WORDS.slice().sort((a, b) => a.en.length - b.en.length);
console.log(`짧은 단어부터: ${byLength.map((w) => w.en).join(", ")}`);
console.log(`원래 순서 그대로: ${WORDS[0].en}, ${WORDS[1].en}`);

// 2. 점수 계산 함수
function checkAnswer(word, given) {
  return given.toLowerCase() === word.en;
}

function grade(results) {
  const right = results.reduce((sum, r) => (r.correct ? sum + 1 : sum), 0);
  return { right: right, total: results.length };
}

function scoreMessage(right, total) {
  if (right === total) {
    return "만점이에요!";
  } else if (right * 2 >= total) {
    return "잘했어요";
  } else {
    return "한 번 더 해 봐요";
  }
}

console.log();
console.log("== 채점 ==");
const answers = [
  { en: "apple", given: "Apple" },
  { en: "river", given: "rivr" },
  { en: "promise", given: "promise" },
];

const results = answers.map((a) => {
  const word = WORDS.find((w) => w.en === a.en);
  return { en: a.en, given: a.given, correct: checkAnswer(word, a.given) };
});

for (const { en, given, correct } of results) {
  console.log(`${en} ← ${given} ${correct ? "맞음" : "틀림"}`);
}

const score = grade(results);
console.log(
  `점수: ${score.right} / ${score.total} ${scoreMessage(score.right, score.total)}`,
);
console.log(scoreMessage(0, 3), "/", scoreMessage(3, 3));

// 3. 단어장을 JSON 파일로 저장하고 다시 읽기
console.log();
console.log("== 파일 ==");
fs.writeFileSync("words.json", JSON.stringify(WORDS, null, 2));
const text = fs.readFileSync("words.json", "utf8");
console.log("읽은 값:", typeof text, text[0]);

const loaded = JSON.parse(text);
console.log("되살린 값:", typeof loaded, `${loaded.length}개`);
console.log(loaded[6]);

// 4. 틀린 단어를 오답 노트 파일에 쌓기
let saved = [];
if (fs.existsSync("wrong.json")) {
  saved = JSON.parse(fs.readFileSync("wrong.json", "utf8"));
}
const wrongNow = results.filter((r) => !r.correct).map((r) => r.en);
const note = [...saved, ...wrongNow];
fs.writeFileSync("wrong.json", JSON.stringify(note));
console.log(`오답 노트 ${note.length}개: ${note.join(", ")}`);
```

출력은 Node.js v22.24.0으로 실제로 실행한 결과예요. 위의 완성 화면과 같고, 두 번째 실행에서는 마지막 줄이 `오답 노트 2개: river, river`예요.

`main.js`

```javascript
// 6. 퀴즈 설정: 기본값 위에 내 설정을 덮어써요
const defaultSettings = {
  count: 5,
  level: "all",
  showExample: true,
  delay: 1000,
  failLoad: false,
};
const mySettings = { count: 4, level: 2 };
const settings = { ...defaultSettings, ...mySettings };
console.log("퀴즈 설정:", settings);

// 3. 화면에서 쓸 태그를 찾아 둬요
const statusText = document.querySelector("#status");
const card = document.querySelector("#card");
const form = document.querySelector("#answer-form");
const answerInput = document.querySelector("#answer");
const resultText = document.querySelector("#result");
const nextButton = document.querySelector("#next");

let quizWords = [];
let index = 0;
let answered = false;
const results = [];

// 1단계에서 만든 점수 함수를 옮겨 왔어요
function checkAnswer(word, given) {
  return given.toLowerCase() === word.en;
}

function grade(results) {
  const right = results.reduce((sum, r) => (r.correct ? sum + 1 : sum), 0);
  return { right: right, total: results.length };
}

function scoreMessage(right, total) {
  if (right === total) {
    return "만점이에요!";
  } else if (right * 2 >= total) {
    return "잘했어요";
  } else {
    return "한 번 더 해 봐요";
  }
}

// 5. 느린 서버에서 단어장을 받아 오는 척해요
function loadWords() {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      if (settings.failLoad) {
        reject(new Error("단어장을 불러오지 못했어요"));
      } else {
        resolve(WORDS);
      }
    }, settings.delay);
  });
}

// 3. 카드 한 장 그리기
function showCard(word) {
  card.textContent = "";
  card.classList.remove("right");
  card.classList.remove("wrong");

  const number = document.createElement("p");
  number.textContent = `${index + 1} / ${quizWords.length}`;
  card.append(number);

  const meaning = document.createElement("h2");
  meaning.textContent = word.ko ?? "뜻 준비 중";
  card.append(meaning);

  if (settings.showExample) {
    const example = document.createElement("p");
    example.textContent = `예문: ${word.example?.sentence ?? "아직 없어요"}`;
    card.append(example);
  }

  resultText.textContent = "";
  answerInput.value = "";
  answered = false;
}

function showScore() {
  const score = grade(results);
  card.textContent = "";
  card.classList.remove("right");
  card.classList.remove("wrong");

  const total = document.createElement("h2");
  total.textContent = `점수: ${score.right} / ${score.total}`;
  card.append(total);

  const message = document.createElement("p");
  message.textContent = scoreMessage(score.right, score.total);
  card.append(message);

  const wrong = results.filter((r) => !r.correct).map((r) => r.en);
  if (wrong.length > 0) {
    resultText.textContent = `다시 볼 단어: ${wrong.join(", ")}`;
  } else {
    resultText.textContent = "틀린 단어가 없어요";
  }
}

// 4. 답을 보내면 채점해요
form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (answered || quizWords.length === 0) {
    return;
  }

  const word = quizWords[index];
  const given = answerInput.value;
  const correct = checkAnswer(word, given);
  results.push({ en: word.en, given: given, correct: correct });
  answered = true;

  if (correct) {
    card.classList.add("right");
    resultText.textContent = "맞았어요!";
  } else {
    card.classList.add("wrong");
    resultText.textContent = `아쉬워요. 정답은 ${word.en}이에요`;
  }
});

nextButton.addEventListener("click", () => {
  if (!answered) {
    resultText.textContent = "먼저 답을 적고 확인을 눌러요";
    return;
  }
  if (index < quizWords.length - 1) {
    index++;
    showCard(quizWords[index]);
  } else {
    showScore();
  }
});

// 5. 단어장을 기다렸다가 첫 카드를 그려요
async function start() {
  statusText.textContent = "단어장을 불러오는 중이에요...";
  try {
    const words = await loadWords();
    const pool =
      settings.level === "all"
        ? words
        : words.filter((w) => w.level === settings.level);
    quizWords = pool.slice(0, settings.count);
    if (quizWords.length === 0) {
      throw new Error("고른 레벨에 단어가 없어요");
    }
    statusText.textContent = `단어 ${words.length}개 중 ${quizWords.length}개로 퀴즈를 내요`;
    showCard(quizWords[0]);
  } catch (error) {
    statusText.textContent = `${error.message}. 새로고침해서 다시 해 봐요`;
  }
}

start();
```

`main.js`는 jsdom(브라우저 화면을 흉내 내는 Node.js 도구)에 `index.html`, `words.js`와 함께 올려 돌려 봤어요. 설정을 `{ count: 4, level: 2 }`, `{}`, `{ failLoad: true }`, `{ level: 3 }`으로 바꿔 가며 단계마다 적은 문구와 카드 글이 그대로 나오는 것을 확인했어요. 색과 배치는 직접 Live Preview로 열어 위의 체크리스트와 비교해 보세요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
