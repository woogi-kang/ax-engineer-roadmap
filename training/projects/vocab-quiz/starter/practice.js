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
// - 단어가 모두 몇 개인지, 영어 철자만 모아 쉼표로 이어 찍어요 (map, join)
// - level이 1인 단어만 골라 찍어요 (filter)
// - "promise"를 찾아 뜻을 찍고, 없는 "banana"도 찾아 봐요 (find)
// - 뜻이 빠진 단어가 있는지, 모든 단어에 레벨이 있는지 물어요 (some, every)
// - 철자가 짧은 단어부터 줄 세우되, WORDS 순서는 그대로 둬요 (slice, sort)

// 2. 점수 계산 함수
// - checkAnswer(word, given): 대소문자를 가리지 않고 맞으면 true
// - grade(results): 맞힌 수와 전체 수를 객체로 돌려줘요 (reduce)
// - scoreMessage(right, total): 다 맞히면 "만점이에요!", 절반 이상이면 "잘했어요", 아니면 "한 번 더 해 봐요"
// - 아래 답안 세 개를 채점해서 한 줄씩 찍고 점수를 찍어요
const answers = [
  { en: "apple", given: "Apple" },
  { en: "river", given: "rivr" },
  { en: "promise", given: "promise" },
];

// 3. 단어장을 JSON 파일로 저장하고 다시 읽기
// - WORDS를 words.json에 두 칸 들여 써서 저장해요
// - 다시 읽어 typeof를 찍고, JSON.parse로 되살려 개수를 찍어요

// 4. 틀린 단어를 오답 노트 파일에 쌓기
// - wrong.json이 있으면 읽고, 없으면 빈 배열로 시작해요
// - 이번에 틀린 단어를 뒤에 이어 붙여 다시 저장해요
