// 눌러 보는 검수: 찾기, 거르기, 플레이어, 탭, 실습 칸(파이썬, SQL, 재생형, HTML, React 폼), 확인 문제, 파일 받기, 테마를 PC와 휴대폰 폭에서 실제로 눌러 봐요.
// npm run build 뒤 out/을 띄우고(cd out && python3 -m http.server 8766) node scripts/qa-interact.cjs
const { chromium } = require("playwright");
const BASE = process.env.BASE || "http://localhost:8766";
const results = [];
const ok = (w, name, pass, info = "") => {
  results.push({ w, name, pass, info });
  console.log(`${pass ? "통과" : "실패"} [${w}] ${name}${info ? " · " + info : ""}`);
};

(async () => {
  const b = await chromium.launch();
  for (const [w, h] of [[1440, 900], [390, 844]]) {
    const ctx = await b.newContext({ viewport: { width: w, height: h } });
    // 방문자 집계처럼 바깥으로 가는 요청은 막아요. 그 서버가 느리면 화면이 다 열린 줄 모르고 기다려요.
    await ctx.route((url) => /^https?:$/.test(url.protocol) && url.origin !== new URL(BASE).origin, (route) => route.abort());
    const p = await ctx.newPage();
    p.setDefaultTimeout(60000);
    const errs = [];
    p.on("pageerror", (e) => errs.push(e.message));
    try {
      await walk(p, w, errs);
    } catch (e) {
      // 누를 것이 없어지면 여기서 멈춰요. 이 폭의 남은 검사는 하지 못한 거예요.
      ok(w, "끝까지 눌러 보기", false, e.message.split("\n").slice(0, 3).join(" "));
    }
    await ctx.close();
  }
  const bad = results.filter((r) => !r.pass);
  console.log(`\n눌러 보기 검수: ${results.length}개 중 실패 ${bad.length}개`);
  await b.close();
  process.exit(bad.length ? 1 : 0);
})();

async function walk(p, w, errs) {
  // 요청이 다 끝나면 바로 누르고, 컴퓨터가 바빠 늦으면 20초까지만 기다려요.
  const idle = () => p.waitForLoadState("networkidle", { timeout: 20000 }).catch(() => {});
  const open = async (url) => {
    await p.goto(url);
    await idle();
  };

  // 1. 찾기
  await open(BASE + "/");
  // 넓은 화면은 머리글에, 좁은 화면은 메뉴 단추 안에 같은 메뉴가 있어요.
  const phone = w <= 960;
  const menu = phone ? ".mm-main" : ".tn";
  if (phone) await p.click(".mm-open");
  ok(w, "학습 메뉴", await p.locator(menu + " a:visible").count() === 6);
  await p.click(menu + ' a[href="/cases/"]');
  await p.waitForURL(BASE + "/cases/");
  ok(w, "사례·자료 열기", await p.locator('main a[href^="/ax/projects/"]').count() >= 3);
  await p.click(".brand");
  await p.waitForURL(BASE + "/");
  await p.click(".sf");
  await p.waitForSelector(".dlg input");
  await p.fill(".dlg input", "트랜잭션");
  await p.waitForTimeout(600);
  const hits = await p.$$eval(".dlg-item", (e) => e.length);
  ok(w, "찾기: 트랜잭션", hits >= 2, `${hits}개`);
  await p.keyboard.press("ArrowDown");
  await p.keyboard.press("Enter");
  await p.waitForTimeout(900);
  ok(w, "찾기: 방향키와 Enter로 이동", p.url() !== BASE + "/", p.url().replace(BASE, ""));
  await open(BASE + "/");
  await p.keyboard.press("/");
  await p.waitForTimeout(300);
  ok(w, "찾기: / 키로 열기", !!(await p.$(".dlg input")));
  await p.keyboard.press("Escape");
  await p.waitForTimeout(200);
  ok(w, "찾기: Esc로 닫기", !(await p.$(".dlg")));
  await p.keyboard.press("/");
  await p.waitForSelector(".dlg input:focus");
  for (const [term, href] of [["업무 사례", "/library/"], ["이용 안내", "/legal/"]]) {
    await p.fill(".dlg input", term);
    await p.waitForSelector(`.dlg-item.on[href="${href}"]`);
  }
  await p.keyboard.press("Tab");
  const onResult = await p.locator(".dlg-item:focus").count();
  await p.keyboard.press("Escape");
  await p.waitForSelector(".dlg", { state: "hidden" });
  ok(w, "검색 결과에서 Esc로 닫기", onResult === 1);

  // 2. 거르기. 목차에 숨겨 둔 링크는 세지 않아요.
  for (const [u, rows] of [
    ["/library/", "#case-list [data-item]"],
    ["/library/public/", "#pub-list [data-item]"], ["/library/failures/", "#fail-list [data-item]"],
    ["/updates/", "#news-list [data-f]"], ["/glossary/", "#glo [data-g]"],
    ["/library/jobs/", "#job-list li[data-id]"],
  ]) {
    await open(BASE + u);
    const groups = await p.$$('main .fchips, main [aria-label="수집 월과 범위"]');
    const count = () => p.locator(rows + ":visible").count();
    const jobs = u === "/library/jobs/";
    let n = 0;
    const bad = [];
    const check = async (label, pressed = true) => {
      n++;
      const vis = await count();
      const expected = Number(label.match(/(\d+)건$/)?.[1] ?? NaN);
      let right = pressed && vis > 0;
      if (jobs) {
        // 채용 공고는 처음에 8건만 보여요. 위에 적힌 건수와 처음에 보이는 줄 수를 함께 봐요.
        const total = parseInt(await p.locator('main [role="status"]').innerText(), 10);
        right = right && vis === Math.min(8, total) && (Number.isNaN(expected) || total === expected);
      } else if (!Number.isNaN(expected)) right = right && vis === expected;
      if (!right) bad.push(`${label}(${vis}줄)`);
    };
    if (jobs) await check("처음 화면");
    for (const g of groups) {
      const btns = await g.$$("button");
      for (const bt of btns) {
        await bt.click();
        await check((await bt.textContent()).trim(), await bt.getAttribute("aria-pressed") === "true");
      }
      if (btns.length) await btns[0].click();
    }
    // "자세히 고르기"로 접어 둔 고르기 상자는 먼저 펼쳐요.
    for (const more of await p.$$('main .lf-more[aria-expanded="false"]')) await more.click();
    for (const select of await p.$$("main select")) {
      const options = await select.$$eval("option", (xs) => xs.map((x) => ({ value: x.value, label: x.textContent })));
      for (const { value, label } of options.slice(1)) {
        await select.selectOption(value);
        await check(label);
      }
      await select.selectOption(options[0].value);
    }
    ok(w, `거르기 ${u}`, n > 0 && !bad.length, `조건 ${n}개 ${bad.join(", ")}`);
    if (jobs) {
      const total = parseInt(await p.locator('main [role="status"]').innerText(), 10);
      await p.getByRole("button", { name: "더 보기", exact: true }).click();
      const more = await count();
      // 남은 공고가 50건보다 적으면 "더 보기" 한 번으로 모두 나와서 "전체 보기"가 없어요
      if (total > 58) await p.getByRole("button", { name: "전체 보기", exact: true }).click();
      ok(w, "채용 공고: 더 보기와 전체 보기", more === Math.min(58, total) && await count() === total, `8 → ${more} → ${await count()} / ${total}건`);
    }
  }
  await p.locator('main details:has(a[href="/roadmap/#stage-1"]) > summary').first().click();
  await p.locator('main a[href="/roadmap/#stage-1"]').click();
  await p.waitForURL(BASE + "/roadmap/#stage-1");
  ok(w, "채용 화면에서 로드맵 1단계로 이동", await p.locator("#stage-1 h2").waitFor({ timeout: 5000 }).then(() => true, () => false));
  await open(BASE + "/library/templates/");
  const template = p.locator("main a.lb-tplc").first();
  const dest = await template.getAttribute("href");
  await template.click();
  await p.waitForURL(BASE + dest);
  ok(w, "실무 템플릿 열기", await p.locator("main h1").isVisible());

  // 강의 목록: 과목을 고르면 과목 화면이 열리고, 찾으면 맞는 강의만 보여요. 미니 프로젝트 줄은 세지 않아요.
  await open(BASE + "/lectures/");
  const lessons = p.locator("#lec-list .ch-row:not(.proj-row):visible");
  ok(w, "강의 목록: 처음에는 과목만", await p.locator(".catalog-topics .course:visible").count() > 10 && await lessons.count() === 0);
  const wrongCourse = [];
  for (const [href, n] of await p.$$eval(".catalog-topics .course", (xs) => xs.map((x) => [x.getAttribute("href"), parseInt(x.querySelector("small").textContent, 10)]))) {
    await p.locator(`.catalog-topics a[href="${href}"]`).click();
    await p.waitForURL(BASE + href);
    if (await p.locator(".course-two .ch-row").count() !== n || await p.locator(".course-strip [aria-current]").count() !== 1) wrongCourse.push(href);
    await p.goBack();
    await p.waitForSelector(".catalog-topics:not([hidden])");
  }
  ok(w, "강의 목록: 과목을 고르면 과목 화면", !wrongCourse.length, wrongCourse.join(", "));
  await p.fill(".lecture-catalog .search-in input", "FastAPI");
  await p.waitForSelector("#lec-list .ch-row:visible");
  const found = await lessons.count();
  ok(w, "강의 목록: 찾은 줄 수와 적힌 강의 수가 같음", found > 5 && found === parseInt(await p.locator('.filters [role="status"]').innerText(), 10), `${found}강`);
  await p.locator(".stage-t a:visible").first().click();
  await p.waitForSelector(".course-strip");
  ok(w, "강의 목록: 결과에서 과목 열기", await p.locator(".course-strip [aria-current]").count() === 1);
  // 과목 화면이 따로 생기기 전에 퍼진 주소
  for (const [old, now] of [["/lectures/#stage-2", "/lectures/python/"], ["/lectures/#group-17", "/lectures/python/#group-17"], ["/#stage-17", "/lectures/rag/"]]) {
    await open(BASE + old);
    ok(w, `옛 주소 ${old}`, await p.waitForURL(BASE + now, { timeout: 8000 }).then(() => true, () => false), p.url());
  }
  await open(BASE + "/");
  const line = () => p.locator(".ct li[aria-current]").innerText();
  const at = await line();
  await p.locator(".ct .btn.pri").click();
  ok(w, "첫 화면: 다음 줄 실행", await line() !== at);

  // 3. 강의가 먼저 보이고 슬라이드는 탭 안에 있어요. 목차와 교안에서 고른 쪽은 덱 내부 주소로 확인해요.
  await open(BASE + "/chapters/36-sql-basics/");
  ok(w, "강의 탭부터 보임", await p.locator("#lesson").isVisible() && !(await p.locator("#player").isVisible()));
  await p.click("#tab-slides");
  const sheet = p.frameLocator("#player iframe");
  await sheet.locator("section").nth(10).waitFor({ state: "attached", timeout: 20000 }).catch(() => {});
  const sections = await sheet.locator("section").count();
  ok(w, "탭을 누르면 슬라이드 표시", await p.locator("#player").isVisible() && sections > 10, `${sections}장`);
  ok(w, "플레이어: 덱 첫 화면에 옛 과정 이름이 없어요", !(await sheet.locator("body").innerText()).includes("K" + "ANT"));
  const checkPage = async (button, page, label) => {
    await button.click();
    const opened = await p.waitForFunction((n) => document.querySelector("#player iframe").contentWindow.location.hash === "#" + n,
      page, { timeout: 5000 }).then(() => true, () => false);
    ok(w, label, opened, `${page}쪽`);
  };
  await checkPage(p.locator(".deck-toc [data-n]").nth(1), await p.locator(".deck-toc [data-n]").nth(1).getAttribute("data-n"), "슬라이드 목차에서 이동");
  const beforeNext = Number(await p.locator(".deck-nav span").innerText().then((t) => t.split(" / ")[0]));
  await checkPage(p.locator(".deck-nav .btn.pri"), String(beforeNext + 1), "다음 단추로 넘기기");
  // 탭을 누르면 그 내용만 보여요. 실습 칸과 확인 문제도 탭 안에 있어요.
  const shown = () => p.$$eval('[role="tabpanel"][id^="panel-"]', (xs) => xs.filter((x) => x.offsetParent).map((x) => x.id.slice(6)));
  const openTab = async (id) => {
    await p.click("#tab-" + id);
    await p.waitForSelector(`#panel-${id}:not([hidden])`);
  };
  const tabs = await p.$$eval('.lesson-links [role="tab"]', (xs) => xs.map((x) => x.id.slice(4)));
  const wrongTab = [];
  for (const id of tabs) {
    await openTab(id);
    if ((await shown()).join() !== id || await p.getAttribute("#tab-" + id, "aria-selected") !== "true") wrongTab.push(id);
  }
  ok(w, "탭을 누르면 그 내용만 보임", tabs.join() === "lesson,slides,steps,quiz" && !wrongTab.length, `${tabs.length}개 ${wrongTab.join(", ")}`);
  await open(BASE + "/chapters/36-sql-basics/#quiz");
  ok(w, "주소로 확인 문제 탭 열기", (await shown()).join() === "quiz");
  await open(BASE + "/chapters/36-sql-basics/#interactive");
  const scene = p.locator('#interactive a[href^="#slide-"]').first();
  ok(w, "주소로 접어 둔 칸 펼치기", await scene.isVisible());
  await checkPage(scene, (await scene.getAttribute("href")).slice(7), "한 줄씩 해 보기에서 해당 쪽으로 이동");
  await openTab("steps");
  const pg = p.locator("#panel-steps .pc-pg").first();
  await checkPage(pg, String(parseInt(await pg.textContent(), 10)), "실습 칸에서 해당 쪽으로 이동");

  // 파이썬 강의는 탭을 누르면 전체 화면이 열리고, 뒤로 가면 닫혀요.
  await open(BASE + "/chapters/12-python-basics/");
  await p.click("#tab-practice");
  const full = p.locator(".ps").first();
  ok(w, "전체 화면 실습: 전체 화면 열기", await full.isVisible() && p.url().endsWith("#practice"));
  await p.goBack();
  ok(w, "전체 화면 실습: 뒤로 가면 닫힘", !(await full.isVisible()) && await p.locator("#lesson").isVisible());

  // 4. 실습 칸: 파이썬(45), SQL(36)
  for (const [u, name] of [["/chapters/45-numpy-pandas/", "파이썬"], ["/chapters/36-sql-basics/", "SQL"]]) {
    await open(BASE + u);
    await openTab("steps");
    const cell = await p.$("article.pc:has(.pc-bar .btn.pri)");
    if (!cell) {
      ok(w, `실습 칸 ${name}`, false, "칸이 없어요");
      continue;
    }
    await cell.scrollIntoViewIfNeeded();
    const run = await cell.$(".pc-bar .btn.pri");
    await run.click();
    try {
      await p.waitForFunction((el) => el.dataset.state === "done", cell, { timeout: 120000 });
    } catch {}
    const st = await cell.evaluate((el) => ({ s: el.dataset.state, out: el.querySelector(".pc-out")?.textContent?.slice(0, 50), same: el.querySelector(".pc-st")?.textContent }));
    ok(w, `실습 칸 ${name}: 실행하면 수업 출력과 같아요`, st.s === "done" && /같아요/.test(st.same || ""), `${st.same || ""} · ${st.out || ""}`.replace(/\s+/g, " "));
    const ed = await cell.waitForSelector(".cm-content");
    if (ed) {
      await ed.click();
      await p.keyboard.press("ControlOrMeta+a");
      await p.keyboard.insertText(name === "SQL" ? "SELECT 1 AS x;" : "print('다르게')");
      await (await cell.$(".pc-bar .btn.pri")).click();
      await p.waitForTimeout(400);
      try {
        await p.waitForFunction((el) => el.dataset.state === "done", cell, { timeout: 30000 });
      } catch {}
      const st2 = await cell.$eval(".pc-st", (e) => e.textContent);
      ok(w, `실습 칸 ${name}: 고치면 "달라요"`, /달라요/.test(st2), st2);
      await (await cell.$('.pc-bar button:has-text("처음으로")')).click();
      await p.waitForTimeout(300);
      ok(w, `실습 칸 ${name}: 처음으로`, (await cell.evaluate((el) => el.dataset.state)) === "idle");
    } else ok(w, `실습 칸 ${name}: 코드 칸`, false, "입력 칸을 못 찾았어요");
  }

  // 재생형(02)
  await open(BASE + "/chapters/02-git-basics/");
  await openTab("steps");
  const rin = await p.$(".rp-in input");
  if (rin) {
    await rin.scrollIntoViewIfNeeded();
    await rin.fill("git wrong");
    await rin.press("Enter");
    await p.waitForTimeout(300);
    const t1 = await rin.evaluate((e) => e.closest(".pc").querySelector(".rp-err")?.innerText ?? "");
    await rin.fill('git config --global user.name "홍길동"');
    await rin.press("Enter");
    await p.waitForTimeout(400);
    const t2 = await p.$eval(".rp-body", (e) => e.innerText);
    ok(w, "재생형 칸(02): 맞는 명령을 치면 다음으로", t2.includes('user.name "홍길동"'), "");
    ok(w, "재생형 칸(02): 틀린 명령에 안내", t1.length > 0 && !t1.includes("Initialized"), t1.split("\n").slice(-2).join(" ").slice(0, 60));
  } else ok(w, "재생형 칸(02)", false, "입력 칸이 없어요");

  // HTML 실습 미리보기
  await open(BASE + "/chapters/56-html-links-images/#practice");
  const html = p.locator("#practice article.pc").first();
  await html.scrollIntoViewIfNeeded();
  const htmlEditor = html.locator(".cm-content");
  await htmlEditor.click();
  const original = await htmlEditor.innerText();
  await p.keyboard.press("ControlOrMeta+a");
  await p.keyboard.insertText('<a href="https://example.invalid/">링크</a><b id="sample">예제</b>');
  const preview = html.frameLocator("iframe");
  await preview.locator("#sample").waitFor();
  ok(w, "HTML 미리보기에서 외부 링크 차단", await preview.locator("a").getAttribute("href") === null &&
    await html.locator("iframe").getAttribute("sandbox") === "allow-forms" && await preview.locator("#sample").innerText() === "예제");
  await html.getByRole("button", { name: "처음 코드로" }).click();
  await preview.locator("#sample").waitFor({ state: "detached" });
  ok(w, "HTML 처음 코드로", (await htmlEditor.innerText()) === original);

  // React 실습 칸의 폼: 버튼을 누르면 submit이 돌고 새 페이지로 넘어가지 않아요.
  await open(BASE + "/chapters/105-next-action-state/#practice");
  const form = p.locator("#practice article.pc:has(iframe)").first();
  await form.scrollIntoViewIfNeeded();
  const app = form.frameLocator("iframe");
  await app.locator('form input[name="name"]').fill("수박주스");
  await app.locator("form button").click();
  const added = await app.getByText("수박주스 메뉴를 추가했어요").waitFor({ timeout: 5000 }).then(() => true, () => false);
  ok(w, "React 실습 칸의 폼 보내기", added && await app.locator("form").count() === 1);

  // 폴더 링크는 zip으로 받아요. 링크가 든 탭부터 열어요.
  await open(BASE + "/chapters/145-why-rag/");
  const zipLink = p.locator('[id^="panel-"] a[href$="/src.zip"]').first();
  await openTab(await zipLink.evaluate((e) => e.closest('[id^="panel-"]').id.slice(6)));
  await zipLink.evaluate((e) => { for (let d = e.closest("details"); d; d = d.parentElement.closest("details")) d.open = true; });
  const [file, head] = await Promise.all([p.waitForEvent("download", { timeout: 10000 }), zipLink.click()])
    .then(async ([d]) => [d.suggestedFilename(), require("fs").readFileSync(await d.path()).subarray(0, 4).toString("latin1")], () => [])
    .catch((e) => [e.message]);
  ok(w, "폴더 링크로 zip 받기", file === "145-why-rag-src.zip" && head === "PK\x03\x04", file);

  // 미니 프로젝트의 시작 파일 받기: 파일이 여럿이면 zip, 하나면 그 파일이에요.
  for (const [dir, want] of [["vocab-quiz", "vocab-quiz-starter.zip"], ["reading-log", "books.json"]]) {
    await open(BASE + `/lectures/projects/${dir}/`);
    const got = await Promise.all([p.waitForEvent("download", { timeout: 10000 }), p.locator(".proj-card").getByRole("link", { name: "시작 파일 받기" }).click()])
      .then(async ([d]) => (await d.failure()) ?? d.suggestedFilename(), (e) => e.message.split("\n")[0]);
    ok(w, `시작 파일 받기: ${dir}`, got === want, got);
  }

  // 5. 확인 문제
  await open(BASE + "/chapters/13-python-strings-lists/");
  await openTab("quiz");
  const q = await p.$(".qz-card");
  if (q) {
    await q.scrollIntoViewIfNeeded();
    await q.press("1");
    await p.waitForTimeout(200);
    const fb = await q.$eval(".qz-fb", (e) => e.textContent).catch(() => "");
    ok(w, "확인 문제: 숫자 키로 고르면 해설", /맞았어요|정답은/.test(fb), fb.slice(0, 24));
    const before = await p.$eval(".qz-count", (e) => e.textContent);
    await p.keyboard.press("Enter");
    await p.waitForTimeout(200);
    ok(w, "확인 문제: Enter로 다음 문제", (await p.$eval(".qz-count", (e) => e.textContent)) !== before);
    const goBtn = await p.waitForSelector(".qz-card .qz-meta .qz-pg");
    await checkPage(goBtn, parseInt(await goBtn.textContent(), 10), "확인 문제에서 해당 쪽으로 이동");
  } else ok(w, "확인 문제", false, "문제가 없어요");

  // 6. 테마
  await open(BASE + "/");
  // 좁은 화면에서는 바닥글 대신 메뉴 안에 있어요
  const theme = async (name) => {
    if (!phone) return p.click(`.ft button[aria-label*="${name}"]`);
    await p.click(".mm-open");
    await p.click(".mm .th-tg");
  };
  await theme("어두운");
  await p.waitForTimeout(150);
  ok(w, "테마: 어두운 화면으로", (await p.evaluate(() => document.documentElement.dataset.theme)) === "dark");
  await p.reload();
  await idle();
  ok(w, "테마: 새로 열어도 남아요", (await p.evaluate(() => document.documentElement.dataset.theme)) === "dark");
  await theme("밝은");
  ok(w, "화면 오류 없음", errs.length === 0, errs.slice(0, 2).join(" / "));
}
