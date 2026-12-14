// 눌러 보는 검수: 찾기, 거르기, 플레이어, 실습 칸(파이썬, SQL, 재생형), 확인 문제, 테마, 휴대폰 목차를 PC와 휴대폰 폭에서 실제로 눌러 봐요.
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
    const p = await ctx.newPage();
    const errs = [];
    p.on("pageerror", (e) => errs.push(e.message));

    // 1. 찾기
    await p.goto(BASE + "/", { waitUntil: "networkidle" });
    ok(w, "학습 메뉴", await p.locator(".tn a:visible").count() === 6);
    await p.click('.tn a[href="/cases/"]');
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
    await p.goto(BASE + "/", { waitUntil: "networkidle" });
    await p.keyboard.press("/");
    await p.waitForTimeout(300);
    ok(w, "찾기: / 키로 열기", !!(await p.$(".dlg input")));
    await p.keyboard.press("Escape");
    await p.waitForTimeout(200);
    ok(w, "찾기: Esc로 닫기", !(await p.$(".dlg")));
    await p.click(".mtg");
    await p.waitForSelector(".side:visible");
    await p.keyboard.press("Tab");
    const inMenu = await p.locator(".side :focus").count();
    const covered = await p.locator(".shell > .body[inert]").count();
    await p.keyboard.press("Escape");
    await p.waitForSelector(".side", { state: "hidden" });
    ok(w, "목차를 닫으면 버튼으로 초점 복귀", inMenu === 1 && covered === 1 &&
      await p.locator(".mtg:focus").count() === 1 && !(await p.locator(".shell > .body[inert]").count()));
    await p.click(".mtg");
    await p.waitForSelector(".side:visible");
    await p.keyboard.press("/");
    await p.waitForSelector(".dlg input:focus");
    await p.waitForSelector(".side", { state: "hidden" });
    for (const [term, href] of [["업무 사례", "/library/"], ["이용 안내", "/legal/"]]) {
      await p.fill(".dlg input", term);
      await p.waitForSelector(`.dlg-item.on[href="${href}"]`);
    }
    await p.keyboard.press("Tab");
    const onResult = await p.locator(".dlg-item:focus").count();
    await p.keyboard.press("Escape");
    await p.waitForSelector(".dlg", { state: "hidden" });
    ok(w, "검색 결과에서 Esc로 닫기", onResult === 1 && !(await p.locator(".side:visible").count()));

    // 2. 거르기. 목차에 숨겨 둔 링크는 세지 않아요.
    for (const [u, rows] of [
      ["/lectures/", "#lec-list .ch-row"], ["/library/", "#case-list [data-item]"],
      ["/library/public/", "#pub-list [data-item]"], ["/library/failures/", "#fail-list [data-item]"],
      ["/updates/", "#news-list [data-f]"], ["/glossary/", "#glo [data-g]"],
      ["/library/jobs/", "#job-list li[data-id]"],
    ]) {
      await p.goto(BASE + u, { waitUntil: "networkidle" });
      const groups = await p.$$('main .fchips, main .catalog-topics, main [aria-label="수집 월"]');
      const count = () => p.locator(rows + ":visible").count();
      let n = 0;
      const bad = [];
      for (const g of groups) {
        const btns = await g.$$("button");
        for (const bt of btns) {
          const label = (await bt.textContent()).trim();
          await bt.click();
          const vis = await count();
          const expected = label.match(/(\d+)건$/);
          if (await bt.getAttribute("aria-pressed") !== "true" || !vis || (expected && vis !== Number(expected[1]))) bad.push(label);
          if (u === "/library/jobs/" && Number(await p.locator(".lb-tabs a[aria-current] .lb-tn").textContent()) !== vis)
            bad.push("채용 탭 " + label);
          n++;
        }
        if (btns.length) await btns[0].click();
      }
      for (const select of await p.$$("main select")) {
        const options = await select.$$eval("option", (xs) => xs.map((x) => ({ value: x.value, label: x.textContent })));
        for (const { value, label } of options.slice(1)) {
          await select.selectOption(value);
          const expected = label.match(/(\d+)건$/);
          const vis = await count();
          if (expected ? vis !== Number(expected[1]) : !vis) bad.push(label);
          n++;
        }
        await select.selectOption(options[0].value);
      }
      ok(w, `거르기 ${u}`, n > 0 && !bad.length, `조건 ${n}개 ${bad.join(", ")}`);
    }
    await p.locator("main details > summary").first().click();
    await p.locator('main a[href="/roadmap/#stage-1"]').click();
    await p.waitForURL(BASE + "/roadmap/#stage-1");
    ok(w, "채용 화면에서 로드맵 1단계로 이동", await p.locator("#stage-1 h3").isVisible());
    await p.goto(BASE + "/roadmap/08-standardization-and-scale/", { waitUntil: "networkidle" });
    const revealed = await p.locator(".sibs a[aria-current]").evaluate((a) => {
      const row = a.parentElement.getBoundingClientRect(), link = a.getBoundingClientRect();
      return link.left >= row.left - 1 && link.right <= row.right + 1;
    });
    ok(w, "현재 주제가 목록 안에 보임", revealed);
    await p.goto(BASE + "/library/templates/", { waitUntil: "networkidle" });
    const template = p.locator("main a.lb-tplc").first();
    const dest = await template.getAttribute("href");
    await template.click();
    await p.waitForURL(BASE + dest);
    ok(w, "실무 템플릿 열기", await p.locator("main h1").isVisible());

    // 3. 슬라이드는 처음부터 보여요. 목차와 교안에서 고른 쪽은 덱 내부 주소로 확인해요.
    await p.goto(BASE + "/chapters/36-sql-basics/", { waitUntil: "networkidle" });
    const sheet = p.frameLocator("#player iframe");
    const sections = await sheet.locator("section").count();
    const beforeLesson = await p.evaluate(() => document.querySelector("#player").getBoundingClientRect().bottom <= document.querySelector("#lesson").getBoundingClientRect().top);
    ok(w, "교안 위에 슬라이드 표시", beforeLesson && sections > 10 && sections === await p.locator(".slide-index [data-n]").count(), `${sections}장`);
    ok(w, "플레이어: 덱 첫 화면에 옛 과정 이름이 없어요", !(await sheet.locator("body").innerText()).includes("K" + "ANT"));
    const checkPage = async (button, page, label) => {
      await button.click();
      const opened = await p.waitForFunction((n) => document.querySelector("#player iframe").contentWindow.location.hash === "#" + n,
        page, { timeout: 5000 }).then(() => true, () => false);
      ok(w, label, opened, `${page}쪽`);
    };
    await p.click(".slide-index summary");
    await checkPage(p.locator('.slide-index [data-n="4"]'), "4", "슬라이드 목차에서 이동");
    const part = p.locator('#lesson .slide-ranges a[href^="#slide-"]').nth(1);
    await checkPage(part, (await part.getAttribute("href")).slice(7), "교안에서 해당 쪽으로 이동");

    // 4. 실습 칸: 파이썬(13), SQL(36)
    for (const [u, name] of [["/chapters/13-python-strings-lists/", "파이썬"], ["/chapters/36-sql-basics/", "SQL"]]) {
      await p.goto(BASE + u, { waitUntil: "networkidle" });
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
    await p.goto(BASE + "/chapters/02-git-basics/", { waitUntil: "networkidle" });
    const rin = await p.$(".rp-in input");
    if (rin) {
      await rin.scrollIntoViewIfNeeded();
      await rin.fill("git wrong");
      await rin.press("Enter");
      await p.waitForTimeout(300);
      const t1 = await rin.evaluate((e) => e.closest(".pc").querySelector(".pc-note")?.innerText ?? "");
      await rin.fill('git config --global user.name "홍길동"');
      await rin.press("Enter");
      await p.waitForTimeout(400);
      const t2 = await p.$eval(".rp-term", (e) => e.innerText);
      ok(w, "재생형 칸(02): 맞는 명령을 치면 다음으로", t2.includes('user.name "홍길동"'), "");
      ok(w, "재생형 칸(02): 틀린 명령에 안내", t1.length > 0 && !t1.includes("Initialized"), t1.split("\n").slice(-2).join(" ").slice(0, 60));
    } else ok(w, "재생형 칸(02)", false, "입력 칸이 없어요");

    // HTML 실습 미리보기
    await p.goto(BASE + "/chapters/56-html-links-images/#practice", { waitUntil: "networkidle" });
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
      await html.locator("iframe").getAttribute("sandbox") === "" && await preview.locator("#sample").innerText() === "예제");
    await html.getByRole("button", { name: "처음 코드로" }).click();
    await preview.locator("#sample").waitFor({ state: "detached" });
    ok(w, "HTML 처음 코드로", (await htmlEditor.innerText()) === original);

    // 5. 확인 문제
    await p.goto(BASE + "/chapters/13-python-strings-lists/", { waitUntil: "networkidle" });
    const q = await p.$(".qz-q");
    if (q) {
      await q.scrollIntoViewIfNeeded();
      await (await q.$$(".qz-c"))[0].click();
      await p.waitForTimeout(200);
      const fb = await q.$eval(".qz-fb", (e) => e.textContent).catch(() => "");
      ok(w, "확인 문제: 고르면 해설", /맞았어요|아쉬워요/.test(fb), fb.slice(0, 24));
      const goBtn = await q.waitForSelector(".qz-fb button");
      await checkPage(goBtn, parseInt(await goBtn.textContent(), 10), "확인 문제에서 해당 쪽으로 이동");
      const tabs = await p.$$(".qz-tabs button");
      if (tabs.length > 1) {
        await tabs[1].scrollIntoViewIfNeeded();
        await tabs[1].click();
        await p.waitForTimeout(200);
        ok(w, "확인 문제: 파트 바꾸기", (await tabs[1].getAttribute("aria-selected")) === "true");
      }
    } else ok(w, "확인 문제", false, "문제가 없어요");

    // 6. 테마와 휴대폰 목차
    await p.goto(BASE + "/", { waitUntil: "networkidle" });
    await p.click('button[aria-label*="어두운"]');
    await p.waitForTimeout(150);
    ok(w, "테마: 어두운 화면으로", (await p.evaluate(() => document.documentElement.dataset.theme)) === "dark");
    await p.reload({ waitUntil: "networkidle" });
    ok(w, "테마: 새로 열어도 남아요", (await p.evaluate(() => document.documentElement.dataset.theme)) === "dark");
    await p.click('button[aria-label*="밝은"]');
    if (w < 500) {
      await p.click(".mtg");
      await p.waitForTimeout(300);
      const open = await p.evaluate(() => document.documentElement.dataset.nav);
      await p.click('.side a[href="/library/"]');
      await p.waitForTimeout(900);
      const closed = await p.evaluate(() => document.documentElement.dataset.nav);
      ok(w, "휴대폰 목차: 열고, 누르면 이동하고 닫혀요", open === "open" && !closed && p.url().endsWith("/library/"));
    }
    ok(w, "화면 오류 없음", errs.length === 0, errs.slice(0, 2).join(" / "));
    await ctx.close();
  }
  const bad = results.filter((r) => !r.pass);
  console.log(`\n눌러 보기 검수: ${results.length}개 중 실패 ${bad.length}개`);
  await b.close();
  process.exit(bad.length ? 1 : 0);
})();
