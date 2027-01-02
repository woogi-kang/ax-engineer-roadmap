import { execSync } from "node:child_process";
import { expect, test, type Page } from "@playwright/test";

const API = "http://localhost:8000";
const PASSWORD = "shop-pass-1";

test.beforeEach(() => {
  execSync("uv run e2e_reset.py", { cwd: "../shop-api" });
});

async function login(page: Page, name: string) {
  await page.getByLabel("이름").fill(name);
  await page.getByLabel("비밀번호").fill(PASSWORD);
  await page.getByRole("button", { name: "로그인" }).click();
  await expect(page.getByText(`${name} 님, 어서 오세요`)).toBeVisible();
}

function productCard(page: Page, name: string) {
  const heading = page.getByRole("heading", { name });
  return page.locator("div").filter({ has: heading }).last();
}

test("데이터베이스의 상품 네 개가 보여요", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("4개", { exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "가위" })).toBeVisible();
  await expect(page.getByRole("button", { name: "문구" })).toHaveCount(0);
});

test("로그인하지 않고 주문하면 안내가 나와요", async ({ page }) => {
  await page.goto("/");
  await productCard(page, "스프링노트").getByRole("button").click();
  await expect(page.getByText("로그인하고 주문해 주세요")).toBeVisible();
});

test("고객의 주문이 출고에 뜨고, 완료하면 사라져요", async ({
  page,
  browser,
}) => {
  const packing = await browser.newPage();
  await packing.goto(`${API}/packing`);
  await packing.getByPlaceholder("이름").fill("boss");
  await packing.getByPlaceholder("비밀번호").fill(PASSWORD);
  await packing.getByRole("button", { name: "로그인" }).click();
  await expect(packing.getByText("새 주문을 기다려요")).toBeVisible();

  await page.goto("/");
  await login(page, "haneul");
  await productCard(page, "필통").getByRole("button").click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();

  await expect(packing.getByText("1번 주문 · 상품 3번 1개")).toBeVisible();
  await packing.getByRole("button", { name: "완료" }).click();
  await expect(packing.getByText("1번 주문")).toHaveCount(0);
  await packing.close();
});

test("보는 사이에 품절되면 이유를 알려 줘요", async ({ page, request }) => {
  await page.goto("/");
  await login(page, "haneul");

  const form = { username: "boss", password: PASSWORD };
  const token = await (await request.post(`${API}/token`, { form })).json();
  const res = await request.put(`${API}/products/1`, {
    headers: { Authorization: `Bearer ${token.access_token}` },
    data: { name: "스프링노트", price: 4500, soldOut: true },
  });
  expect(res.status()).toBe(200);

  await productCard(page, "스프링노트").getByRole("button").click();
  await expect(page.getByText("스프링노트 상품은 품절이에요")).toBeVisible();
});
