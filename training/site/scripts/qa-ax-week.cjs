// npm run build 뒤 out/을 띄우고 BASE=http://localhost:8766 node scripts/qa-ax-week.cjs
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const { readFile } = require("node:fs/promises");
const BASE = process.env.BASE || "http://localhost:8766";

const teams = [
  { name: "마케팅팀", change: "미출시 제품", blocked: "신상품 사진을 올려요" },
  { name: "운영팀", change: "취소 기준이 다르", blocked: "ERP에 바로 반영해요" },
  { name: "개발팀", change: "테스트 코드를 쓰는 데", blocked: "비공개 저장소를 외부 코딩 도구에 연결해요" },
];

async function run(page) {
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  page.on("console", m => { if (m.type() === "error") errors.push(m.text()); });
  await page.goto(new URL("/ax/first-week/", BASE).href, { waitUntil: "networkidle" });
  const lab = page.getByRole("region", { name: "입사 첫 주 실습" });
  const next = lab.locator("button.pri");
  const back = lab.getByRole("button", { name: "이전", exact: true });
  const radios = lab.getByRole("radio");
  const fields = lab.getByRole("textbox");

  async function at(day) {
    await lab.locator(".eyebrow").filter({ hasText: day }).waitFor();
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth + 1),
      day + " 화면이 가로로 넘쳐요.");
  }

  await at("월요일");
  assert.ok(await next.isDisabled());
  await lab.getByRole("radio", { name: /개발팀/ }).check();
  await next.click();
  await at("화요일");
  const questions = lab.locator("summary");
  assert.equal(await questions.count(), 6);
  assert.match(await questions.first().innerText(), /개발팀 리드/);
  for (let i = 0; i < 6; i++) {
    assert.ok(await next.isDisabled(), "면담을 모두 확인하기 전이에요.");
    await questions.nth(i).click();
    await lab.getByRole("status").filter({ hasText: `${i + 1} / 6` }).waitFor();
  }
  await next.click();

  for (const { name, change, blocked } of teams) {
    await at("수요일");
    await lab.getByRole("radio", { name: new RegExp(name) }).check();
    await next.click();
    await at("목요일");
    assert.ok((await lab.locator(".callout").innerText()).includes(change), name);
    assert.ok(await next.isDisabled(), "이전 팀의 선택이 남았어요.");
    assert.equal(await radios.count(), 3);
    await lab.getByRole("radio", { name: new RegExp(blocked) }).check();
    await lab.getByRole("status").filter({ hasText: "보류해요" }).waitFor();
    assert.ok(await next.isDisabled(), name + " 보류한 방법으로 진행할 수 있어요.");

    const allowed = lab.locator("label").filter({ hasNotText: blocked });
    assert.equal(await allowed.count(), 2);
    const chosen = (await allowed.first().innerText()).trim();
    const answers = [`${name}의 대기 시간을 확인했어요.`, "담당자가 원본과 대조해요.", "오류가 나면 멈춰요."];
    await allowed.first().click();
    await next.click();
    await at("금요일");
    assert.equal(await fields.count(), answers.length);
    for (const [i, answer] of answers.entries()) {
      assert.ok(await next.isDisabled());
      await fields.nth(i).fill(answer);
    }
    await back.click();
    await at("목요일");
    assert.ok(await allowed.first().getByRole("radio").isChecked());
    await allowed.last().click();
    await next.click();
    await at("금요일");
    assert.equal(await fields.first().inputValue(), "", "다른 방법에 초안이 섞였어요.");
    await back.click();
    await at("목요일");
    await allowed.first().click();
    await next.click();
    await at("금요일");
    for (const [i, answer] of answers.entries()) assert.equal(await fields.nth(i).inputValue(), answer);
    const [file] = await Promise.all([page.waitForEvent("download"), next.click()]);
    assert.equal(file.suggestedFilename(), "ax-first-week.md");
    const md = await readFile(await file.path(), "utf8");
    for (const line of [`# 첫 실험 제안서 | ${name}`, "첫 면담 팀: 개발팀", change, chosen, ...answers,
      "디자이너", "운영 담당자", "개발팀 리드", "IT 관리자", "보안 담당자", "ERP 관리자"]) {
      assert.ok(md.includes(line), `${name} 제안서에 빠진 내용: ${line}`);
    }
    assert.ok(!md.includes(blocked), name + " 제안서에 보류한 선택이 남았어요.");
    await file.delete();
    await back.click();
    await at("목요일");
    await back.click();
    await at("수요일");
    assert.ok(await lab.getByRole("radio", { name: new RegExp(name) }).isChecked());
    console.log(`통과 [${page.viewportSize().width}] ${name} · 선택 범위, 초안 복원, 제안서 내용`);
  }
  assert.deepEqual(errors, []);
}

(async () => {
  const browser = await chromium.launch();
  try {
    for (const [width, height] of [[1440, 900], [390, 844]]) {
      const ctx = await browser.newContext({ viewport: { width, height }, acceptDownloads: true });
      if (process.env.THEME === "dark") await ctx.addInitScript(() => { if (location.protocol.startsWith("http")) localStorage.setItem("theme", "dark"); });
      await run(await ctx.newPage());
      await ctx.close();
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
