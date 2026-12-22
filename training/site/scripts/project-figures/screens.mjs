// 완성 화면 그림. 예시 답안을 실제로 열어서 찍은 화면만 담아요.
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { figure, shot, text } from "./kit.mjs";

/** 화면을 찍어 임시 폴더에 두고 주소를 돌려줘요. */
async function snap(page, tmp, name, options = {}) {
  const file = path.join(tmp, `${name}.png`);
  await page.screenshot({ path: file, ...options });
  return pathToFileURL(file).href;
}
const open = (browser, width, height, scale = 2) => browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale, colorScheme: "light", locale: "ko-KR" });

/* 플리마켓: README의 폴더 모양대로 그림을 images/에 두고 폭 셋으로 열어요 */
async function threeWidths({ browser, tmp, projects }) {
  const from = path.join(projects, "flea-market/solution"), dir = path.join(tmp, "flea-market");
  fs.mkdirSync(path.join(dir, "images"), { recursive: true });
  for (const f of fs.readdirSync(from)) fs.copyFileSync(path.join(from, f), path.join(dir, f.endsWith(".png") ? "images" : "", f));
  const views = [[390, 24, 172], [700, 212, 262], [1280, 490, 466]], H = 540, shots = [];
  for (const [width, x, w] of views) {
    const page = await open(browser, width, Math.round((H * width) / w));
    await page.goto(pathToFileURL(path.join(dir, "index.html")).href);
    shots.push(shot(x, 62, w, H, await snap(page, tmp, `flea-${width}`)), text(x, 26, w, `<b>폭 ${width}</b>`, "c"));
    await page.close();
  }
  return figure(980, H + 86, [], shots);
}

/* 영단어 퀴즈: 첫 장은 틀리고 둘째 장은 맞힌 뒤 점수까지 가요 */
async function cardStates({ browser, tmp, projects }) {
  const page = await open(browser, 440, 510);
  await page.goto(pathToFileURL(path.join(projects, "vocab-quiz/solution/index.html")).href);
  await page.getByText("1 / 4").waitFor();
  const src = [await snap(page, tmp, "quiz-0")];
  const answer = async (word) => { await page.fill("#answer", word); await page.press("#answer", "Enter"); };
  await answer("libary");
  const wrong = await snap(page, tmp, "quiz-wrong");
  await page.click("#next");
  await answer("promise");
  src.push(await snap(page, tmp, "quiz-right"), wrong);
  for (const word of ["zebra", "whether"]) { await page.click("#next"); await answer(word); }
  await page.click("#next");
  await page.getByText("점수: 2 / 4").waitFor();
  src.push(await snap(page, tmp, "quiz-score"));
  await page.close();
  const W = 288, H = 334;
  return figure(640, 2 * (H + 46) + 20, [], ["<b>기본</b>", "<b>맞음</b> 초록", "<b>틀림</b> 빨강과 정답", "<b>점수</b> 마지막 카드 뒤"].map((t, i) => {
    const x = 24 + (i % 2) * 304, y = 16 + Math.floor(i / 2) * (H + 46);
    return [text(x, y, W, t, "c"), shot(x, y + 28, W, H, src[i])];
  }));
}

/* 독서 기록: 파이썬 서버와 npm run dev를 켠 주소에서 찍어요 */
async function readingFinal({ browser, tmp }) {
  const url = process.env.READING_LOG_URL;
  if (!url) return null;
  const page = await open(browser, 720, 760);
  await page.goto(url);
  await page.getByText("10권", { exact: true }).waitFor();
  await page.getByRole("button", { name: "다 읽었어요" }).first().click();
  await page.getByText("다 읽은 책 1권").waitFor();
  const src = await snap(page, tmp, "reading-final");
  await page.close();
  return figure(640, 684, [], [shot(12, 12, 616, 660, src, "localhost:5173")]);
}

async function readingStates({ browser, tmp }) {
  const url = process.env.READING_LOG_URL;
  if (!url) return null;
  const page = await open(browser, 430, 640);
  const api = "**/api/books.json", src = [];
  // 1) 느린 서버: 응답을 붙잡아 둔 동안 찍어요
  let release;
  await page.route(api, async (route) => { await new Promise((r) => { release = r; }); await route.continue(); });
  await page.goto(url);
  await page.getByText("책 목록을 불러오는 중이에요").waitFor();
  src.push(await snap(page, tmp, "reading-loading"));
  release();
  await page.getByText("10권", { exact: true }).waitFor();
  const list = await snap(page, tmp, "reading-list");
  // 2) 꺼진 서버: 파이썬 서버가 꺼졌을 때 Vite proxy가 돌려주는 502를 줘요
  await page.unroute(api);
  await page.route(api, (route) => route.fulfill({ status: 502, body: "" }));
  await page.reload();
  await page.getByText("책 목록을 불러오지 못했어요").waitFor();
  src.push(await snap(page, tmp, "reading-error"), list);
  await page.close();
  const W = 288;
  return figure(960, 24 + 28 + 429 + 24, [], ["<b>불러오는 중</b>", "<b>오류</b>와 다시 시도", "<b>목록</b>"].map((t, i) => [text(24 + i * 312, 18, W, t, "c"), shot(24 + i * 312, 50, W, 431, src[i])]));
}

/* 스터디 모집: 시작 파일의 글 6개로 npm run build, npm start 한 주소에서 찍어요 */
async function boardList({ browser, tmp }) {
  const url = process.env.STUDY_BOARD_URL;
  if (!url) return null;
  const page = await open(browser, 760, 470);
  await page.goto(url);
  await page.locator("main input").fill("파이썬");
  await page.waitForURL(/q=/);
  await page.locator("main select").selectOption({ label: "남은 자리 많은 순" });
  await page.waitForURL(/q=.*sort=seats/);
  await page.getByText("SQL 기초 문법 한 바퀴").waitFor({ state: "detached" });
  const src = await snap(page, tmp, "board-list");
  await page.close();
  return figure(640, 440, [], [shot(12, 12, 616, 416, src, "localhost:3000/?q=파이썬&amp;sort=seats")]);
}

async function boardErrors({ browser, tmp }) {
  const url = process.env.STUDY_BOARD_URL;
  if (!url) return null;
  const page = await open(browser, 700, 660);
  await page.goto(`${url}/new`);
  await page.fill('[name="topic"]', "React");
  await page.fill('[name="capacity"]', "1");
  await page.fill('[name="body"]', "짧아요");
  await page.getByRole("button", { name: "글 올리기" }).click();
  await page.getByText("소개는 10자 이상 적어 주세요").waitFor();
  const src = await snap(page, tmp, "board-errors");
  await page.close();
  return figure(640, 640, [], [shot(12, 12, 616, 616, src, "localhost:3000/new")]);
}

async function boardDetail({ browser, tmp }) {
  const url = process.env.STUDY_BOARD_URL;
  if (!url) return null;
  const page = await open(browser, 560, 450);
  await page.goto(`${url}/posts/p3`);
  await page.getByText("1 / 5명").waitFor();
  const before = await snap(page, tmp, "board-before");
  // 마감 요청을 서버에 닿기 전에 붙잡아 "저장하는 중"을 찍고, 저장하지 않고 끊어요
  await page.route("**/posts/p3", (route) => (route.request().method() === "POST" ? new Promise((r) => setTimeout(r, 3000)).then(() => route.abort()) : route.continue()));
  await page.getByRole("button", { name: "모집 중" }).click();
  await page.getByText("저장하는 중").waitFor();
  const saving = await snap(page, tmp, "board-saving");
  await page.close();
  const W = 440, H = 387;
  return figure(936, H + 76, [], [["<b>누르기 전</b>", before], ["<b>모집 중을 누른 직후</b> 서버 답을 기다리기 전에 먼저 바뀌어요", saving]].map(([t, src], i) => [text(20 + i * 456, 18, W, t, "c"), shot(20 + i * 456, 50, W, H, src, "localhost:3000/posts/p3")]));
}

export const screens = {
  "flea-market-three-widths": threeWidths, "vocab-quiz-card-states": cardStates,
  "reading-log-final": readingFinal, "reading-log-states": readingStates,
  "study-board-list": boardList, "study-board-form-errors": boardErrors, "study-board-detail": boardDetail,
};
