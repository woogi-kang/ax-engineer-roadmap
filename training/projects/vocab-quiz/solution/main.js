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
