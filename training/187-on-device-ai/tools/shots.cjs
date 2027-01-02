/* 187강의 화면을 실제 Chromium에서 받아요. gen_responses.py가 서버를 켠 뒤 불러요.
   쓰는 법: node tools/shots.cjs http://127.0.0.1:8000 (경우 이름…)
   none은 LanguageModel이 없는 Firefox, unavailable은 Chromium이 실제로 준 값이에요.
   available과 downloadable만 가짜 모델을 써요.
   이 두 경우에는 src/fake-model.js를 페이지에 먼저 넣고 window.fakeStatus만 바꿔요. */
const fs = require("fs");
const path = require("path");
const { chromium, firefox } = require("playwright");
const HERE = __dirname;
const FAKE = fs.readFileSync(path.join(HERE, "..", "src", "fake-model.js"), "utf8");
const [base, ...want] = process.argv.slice(2);

const CASES = {
  none: { fake: null, firefox: true },
  available: { fake: "available" },
  unavailable: { fake: null },
  downloadable: { fake: "downloadable", download: true },
  error: { fake: null },
  file: { fake: null, file: true },
};

(async () => {
  for (const name of want) {
    const c = CASES[name] ?? {};
    const browser = await (c.firefox ? firefox : chromium).launch();
    const page = await browser.newPage({ viewport: { width: 760, height: 520 }, deviceScaleFactor: 2 });
    if (name === "languages") {
      // 묻기만 하고 create()는 부르지 않아서 모델을 받지 않아요
      await page.goto(base);
      const out = await page.evaluate(async () => {
        const one = (l) => ({ expectedInputs: [{ type: "text", languages: [l] }], expectedOutputs: [{ type: "text", languages: [l] }] });
        return { "옵션 없이": await LanguageModel.availability(), en: await LanguageModel.availability(one("en")), ko: await LanguageModel.availability(one("ko")) };
      });
      fs.writeFileSync(path.join(HERE, "out", "187-languages.json"), JSON.stringify({ browser: "Chromium " + browser.version(), ...out }, null, 1) + "\n");
      console.log(name, JSON.stringify(out));
      await browser.close();
      continue;
    }
    const posts = [];
    page.on("request", (r) => r.method() === "POST" && posts.push(new URL(r.url()).pathname));
    if (c.fake) await page.addInitScript(FAKE + `\nwindow.fakeStatus = "${c.fake}";`);
    await page.goto(c.file ? "file://" + path.join(HERE, "..", "src", "static", "index.html") : base);
    await page.waitForFunction(() => !document.querySelector("#status").textContent.includes("확인하고"));
    const read = () => page.evaluate(() => Object.fromEntries(["status", "result", "place"].map((k) => [k, document.getElementById(k).textContent])));
    const log = [];
    const shot = async (tag) => {
      await page.screenshot({ path: path.join(HERE, "out", `187-${name}${tag}.png`) });
      log.push(await read());
    };
    if (c.download) {
      await shot("-1");
      await page.click("#download");
      await page.waitForFunction(() => document.querySelector("#status").textContent.includes("50%"));
      await shot("-2");
      await page.waitForFunction(() => document.querySelector("#status").textContent.includes("준비됐어요"));
      log.push(await read());
    }
    await page.click("#ask");
    await page.waitForFunction(() => document.querySelector("#place").textContent !== "묻고 있어요", null, { timeout: 120000 });
    await shot("");
    fs.writeFileSync(path.join(HERE, "out", `187-${name}.json`), JSON.stringify({ browser: (c.firefox ? "Firefox " : "Chromium ") + browser.version(), fake: c.fake, serverRequests: posts, steps: log }, null, 1) + "\n");
    console.log(name, JSON.stringify({ posts, last: log.at(-1) }));
    await browser.close();
  }
})();
