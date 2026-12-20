const fs = require("fs");

const WORDS = [
  {
    en: "apple",
    ko: "사과",
    level: 1,
    example: { sentence: "I eat an _____ every morning." },
  },
  { en: "book", ko: "책", level: 1 },
  {
    en: "river",
    ko: "강",
    level: 1,
    example: { sentence: "We swam in the _____." },
  },
  {
    en: "window",
    ko: "창문",
    level: 1,
    example: { sentence: "Please open the _____." },
  },
  { en: "library", ko: "도서관", level: 2 },
  {
    en: "promise",
    ko: "약속",
    level: 2,
    example: { sentence: "I always keep my _____." },
  },
  {
    en: "zebra",
    level: 2,
    example: { sentence: "A _____ has black and white stripes." },
  },
  {
    en: "weather",
    ko: "날씨",
    level: 2,
    example: { sentence: "The _____ is nice today." },
  },
];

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
