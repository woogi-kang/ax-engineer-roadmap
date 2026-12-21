# 영단어 퀴즈 카드

<!-- curriculum:top -->

| 과&#8288;목 | 난&#8288;이&#8288;도 | 예상 시간 | 복습 강의 |
| --- | --- | --- | --- |
| 자바스크립트 | 기초 | 3시간 | 자바스크립트 1~12강 |

<!-- /curriculum:top -->

> 단어 배열로 퀴즈 카드를 그리고, 칸에 적은 답을 채점해 점수를 매기는 페이지를 만들어요. 단어장은 느린 서버를 흉내 낸 Promise로 받아 와요. 자바스크립트 과목에서 배운 배열 메서드, JSON과 파일, DOM, 이벤트, 예외 처리, 펼치기와 `?.` `??`, 비동기를 프로젝트 하나에서 다시 써요.

## 완성하면

결과물은 두 가지예요. 터미널에서 도는 연습 파일 `practice.js`, 그리고 브라우저에서 도는 퀴즈 페이지(`index.html`, `style.css`, `words.js`, `main.js`)예요.

`node practice.js`를 치면 이렇게 나와요. 이 출력과 똑같이 만드는 게 목표예요.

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

퀴즈 페이지는 이렇게 움직이면 돼요.

- 페이지를 열면 1초 동안 "단어장을 불러오는 중이에요..."가 보이다가 첫 카드가 나와요.
- 카드에는 몇 번째 카드인지, 한국어 뜻, 빈칸이 뚫린 영어 예문이 있어요. 뜻이나 예문이 없는 단어는 `undefined` 대신 "뜻 준비 중", "아직 없어요"가 보여요.
- 칸에 영어 단어를 적고 확인을 누르면(Enter도 돼요) 맞으면 카드가 초록, 틀리면 빨강이 되고 아래에 정답이 나와요.
- 다음 카드를 누르면 새 카드가 나오고, 마지막 카드 뒤에는 점수와 다시 볼 단어가 나와요.
- 단어장을 못 받아 오면 페이지가 멈추지 않고 안내 문구가 떠요.

## 준비

- [자바스크립트 시작하기](../../66-js-values)에서 설치한 Node.js(`node -v`가 v22 이상)와 VS Code를 써요. 브라우저 쪽은 [HTML과 CSS 1강](../../54-html-basics)의 Live Preview와 Prettier를 그대로 써요.
- `mkdir ~/vocab-quiz`로 폴더를 만들고 VS Code에서 File > Open Folder로 열어요.
- 시작 파일 다섯 개를 받아 폴더에 넣어요.
  - [practice.js](./starter/practice.js): 1~2단계에서 터미널로 돌리는 연습 파일이에요. 단어 배열과 할 일 주석이 들어 있어요.
  - [words.js](./starter/words.js): 브라우저에서 쓰는 단어장이에요. 고치지 않아요.
  - [index.html](./starter/index.html), [style.css](./starter/style.css): 퀴즈 페이지의 뼈대와 모양이에요. 고치지 않아도 돼요.
  - [main.js](./starter/main.js): 3~6단계에서 채울 파일이에요. 할 일 순서만 주석으로 적어 뒀어요.
- 단어 하나는 `{ en: "apple", ko: "사과", level: 1, example: { sentence: "I eat an _____ every morning." } }` 모양이에요. `zebra`는 뜻(`ko`)이 없고, `book`과 `library`는 예문(`example`)이 없어요. 일부러 비워 둔 거예요.

## 단계

### 1. 터미널에서 단어 배열을 다루고 점수 함수를 만들어요

`practice.js`의 주석을 위에서부터 코드로 바꾸고 `node practice.js`로 확인해요.

- 단어 수, 영어 철자 목록, level 1 단어를 찍어요. 철자 목록은 `map`으로 뽑아 `join(", ")`으로 이어요.
- `find`로 `promise`의 뜻을 찍고, 없는 `banana`도 찾아서 `undefined`가 오는 걸 봐요.
- `some`으로 뜻이 빠진 단어가 있는지, `every`로 모든 단어에 레벨이 있는지 물어요.
- 철자가 짧은 단어부터 줄 세워요. 다 찍은 뒤 `WORDS[0]`, `WORDS[1]`을 찍어 원래 순서가 그대로인지 봐요.
- `checkAnswer(word, given)`, `grade(results)`, `scoreMessage(right, total)` 세 함수를 만들고 `answers` 세 개를 채점해요. `Apple`처럼 대문자로 적어도 맞게 해요.

<details><summary>힌트</summary>

`sort`는 원본을 바꿔요. `WORDS.slice().sort((a, b) => a.en.length - b.en.length)`처럼 복사본을 줄 세워요. 맞힌 수는 `reduce((sum, r) => (r.correct ? sum + 1 : sum), 0)`으로 세요. 처음 값 `0`을 빼면 빈 배열에서 오류가 나요.

</details>

다시 볼 강의: [배열과 객체](../../70-js-arrays-objects), [배열 메서드](../../71-js-arrays-2), [함수](../../69-js-functions), [연산자와 조건문](../../67-js-conditions)

### 2. 단어장과 오답 노트를 JSON 파일로 남겨요

- `const fs = require("fs");`는 파일 맨 위에 이미 있어요.
- `WORDS`를 `JSON.stringify(WORDS, null, 2)`로 바꿔 `words.json`에 저장해요. VS Code 파일 목록에 생겼는지 봐요.
- 다시 읽은 값의 `typeof`가 `string`인 걸 확인하고, `JSON.parse`로 되살려 개수와 7번째 칸(`zebra`)을 찍어요.
- 이번에 틀린 단어를 `wrong.json`에 쌓아요. 파일이 있으면 읽어서 이어 붙이고, 없으면 빈 배열로 시작해요. 두 번 실행해서 늘어나는지 봐요.

<details><summary>힌트</summary>

`fs.existsSync("wrong.json")`으로 파일이 있는지 먼저 물어요. 이어 붙일 때는 `[...saved, ...wrongNow]`처럼 펼치기를 써요. 처음부터 다시 해 보고 싶으면 `wrong.json`을 지우고 실행해요.

</details>

다시 볼 강의: [JSON 다루기](../../72-js-json)

### 3. 브라우저에 첫 카드를 그려요

이제부터는 `main.js`를 채우고 Live Preview로 `index.html`을 열어 봐요. `index.html` 맨 아래에 `script`가 두 줄 있어요. 위의 `words.js`가 먼저 읽혀서, `main.js`에서는 `WORDS`를 그냥 쓰면 돼요.

- `querySelector`로 `#status`, `#card`, `#answer-form`, `#answer`, `#result`, `#next`를 찾아 둬요.
- 몇 번째 카드인지 셀 `index`, 퀴즈에 낼 단어를 담을 `quizWords`를 만들어요. 이 단계에서는 `quizWords = WORDS.slice(0, 4);`로 시작해요.
- `showCard(word)` 함수를 만들어요. 카드 안을 `card.textContent = "";`로 비우고, `createElement`로 번호(`1 / 4`), 뜻(`h2`), 예문(`p`)을 만들어 `append`해요.
- 맨 아래에서 `showCard(quizWords[0]);`을 불러 첫 카드가 보이는지 확인해요.

<details><summary>힌트</summary>

`node main.js`로 돌리면 `ReferenceError: document is not defined`가 나요. `main.js`는 브라우저에서만 돌아요. 화면이 비면 F12 Console에서 빨간 줄을 먼저 보고, Elements에서 `#card` 안에 태그가 붙었는지 봐요.

</details>

다시 볼 강의: [DOM 조작](../../74-js-dom)

### 4. 답을 받아 채점하고 맞힘과 틀림을 칠해요

- 1단계의 세 함수를 `main.js`로 옮겨 와요.
- form에 `submit` 이벤트를 걸어요. 첫 줄은 `event.preventDefault();`예요. 칸의 `value`를 `checkAnswer`로 채점하고, 결과를 `{ en, given, correct }` 모양으로 `results`에 `push`해요.
- 맞으면 카드에 `right`, 틀리면 `wrong` class를 붙이고 `#result`에 안내를 적어요. 틀렸을 때는 정답도 보여 줘요.
- 다음 카드 버튼에 `click`을 걸어요. 마지막 카드가 아니면 `index`를 1 올려 `showCard`를 부르고, 마지막이면 카드 자리에 점수와 다시 볼 단어를 보여 줘요.
- 같은 카드에서 확인을 두 번 눌러도 한 번만 채점되게 `answered` 변수로 막아요. 답을 안 내고 다음 카드를 누르면 안내만 띄워요.

<details><summary>힌트</summary>

새 카드를 그릴 때는 `classList.remove("right")`와 `classList.remove("wrong")`로 지난 색을 떼요. 칸을 비울 때는 `answerInput.value = "";`처럼 `textContent`와 같은 방법으로 `value`에 빈 글자를 넣어요.

</details>

다시 볼 강의: [이벤트 처리](../../75-js-events), [DOM 조작](../../74-js-dom)

### 5. 느린 서버에서 단어장을 받아 와요

진짜 서버는 아직 없으니, 1초 뒤에 단어장을 건네는 함수로 흉내 내요.

- `loadWords()`는 `new Promise`를 돌려줘요. 안에서 `setTimeout`으로 1초를 기다린 뒤 `resolve(WORDS)`해요.
- 맨 위에 `const failLoad = false;`를 두고, `true`면 `reject(new Error("단어장을 불러오지 못했어요"))`하게 해요.
- `async function start()`를 만들어요. 먼저 `#status`에 "단어장을 불러오는 중이에요..."를 적고, `await loadWords()`로 받은 단어로 `quizWords`를 채운 뒤 첫 카드를 그려요.
- `try`와 `catch`로 감싸서, 실패하면 `error.message`로 안내를 띄워요. `failLoad`를 `true`로 바꿔 저장하고 확인한 뒤 다시 `false`로 돌려요.
- 단어장이 오기 전에 확인을 눌러도 오류가 나지 않게 막아요.

<details><summary>힌트</summary>

`const words = loadWords();`처럼 `await`를 빼면 단어장이 아니라 Promise가 담겨요. `await`는 `async`를 붙인 함수 안에서만 써요. 맨 아래에서 `start();`를 불러야 시작돼요.

</details>

다시 볼 강의: [동기와 비동기](../../78-js-async), [예외 처리](../../76-js-try-catch)

### 6. 빠진 값은 기본값으로, 설정은 펼치기로 덮어써요

- 뜻은 `word.ko ?? "뜻 준비 중"`, 예문은 `word.example?.sentence ?? "아직 없어요"`로 적어요. `zebra`, `book`, `library` 카드에 `undefined`가 보이지 않는지 봐요.
- 흩어진 설정을 `defaultSettings` 객체 하나로 모아요. 문제 수 `count: 5`, 레벨 `level: "all"`, 예문 보이기 `showExample: true`, 기다리는 시간 `delay: 1000`, 실패 흉내 `failLoad: false`예요.
- 바꾸고 싶은 것만 적은 `mySettings`를 만들어 `{ ...defaultSettings, ...mySettings }`로 합쳐요. `{ count: 4, level: 2 }`로 해 보면 어려운 단어 네 개가 나와요.
- 레벨이 `"all"`이 아니면 `filter`로 그 레벨만 골라요. 고른 단어가 하나도 없으면 `throw new Error("고른 레벨에 단어가 없어요")`로 알려서 5단계의 `catch`가 받게 해요. `level: 3`으로 확인해요.

<details><summary>힌트</summary>

펼치기는 뒤에 적은 값이 이겨요. `{ ...mySettings, ...defaultSettings }`로 순서를 바꾸면 내 설정이 모두 덮여 사라져요. 예문을 `word.example.sentence ?? "아직 없어요"`처럼 `?.` 없이 적으면, 예문 칸이 통째로 없는 `book`에서 `TypeError`가 나요.

</details>

다시 볼 강의: [전개 구문과 옵셔널 체이닝](../../77-js-spread-nullish), [예외 처리](../../76-js-try-catch)

## 마무리 체크리스트

- [ ] `node practice.js`의 출력이 완성 화면과 같고, 한 번 더 치면 오답 노트가 늘어나요
- [ ] 줄 세운 뒤에도 `WORDS`의 원래 순서는 그대로예요
- [ ] 페이지를 열면 불러오는 중 안내가 1초 보이고, `failLoad: true`면 멈추지 않고 안내 문구가 떠요
- [ ] 맞힌 카드는 초록, 틀린 카드는 빨강이 되고, 마지막 카드 뒤에 점수와 다시 볼 단어가 나와요
- [ ] 뜻이나 예문이 없는 카드에 `undefined`가 보이지 않아요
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

`main.js`는 `node --check`로 문법만 확인했어요. 브라우저 화면은 직접 Live Preview로 열어 위의 체크리스트와 비교해 보세요.

---

<!-- curriculum:nav -->

[미니 프로젝트 목록](../README.md) · [커리큘럼](../../README.md)

<!-- /curriculum:nav -->
