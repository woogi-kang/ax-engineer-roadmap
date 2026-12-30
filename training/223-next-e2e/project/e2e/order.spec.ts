import { writeFile } from "node:fs/promises";
import { expect, test } from "@playwright/test";

test.beforeEach(async () => {
  await writeFile("data/orders.e2e.json", "[]");
});

test("품절인 라떼에는 담는 버튼이 없어요", async ({ page }) => {
  await page.goto("/menu?q=라떼");
  await expect(page.getByText("오늘은 품절이에요")).toBeVisible();
  await expect(page.getByRole("button", { name: "+" })).toHaveCount(0);
});

test("아메리카노 두 잔을 주문하면 주문 현황에 떠요", async ({ page }) => {
  await page.goto("/menu");
  await page.getByPlaceholder("메뉴 이름으로 찾기").fill("아메리카노");
  const plus = page.getByRole("button", { name: "+" });
  await expect(plus).toHaveCount(1);
  await plus.click();
  await plus.click();

  await page.getByRole("link", { name: "장바구니 2잔" }).click();
  await expect(page.getByText("합계 9000원")).toBeVisible();
  await page.getByPlaceholder("주문하는 분 이름").fill("하늘");
  await page.getByRole("button", { name: "주문하기" }).click();
  await expect(page.getByText("1번 주문을 받았어요")).toBeVisible();

  await page.getByRole("link", { name: "주문 현황 보기" }).click();
  await expect(page.getByText("하늘 님 · 아메리카노 2잔")).toBeVisible();
});

test("이름을 비우면 주문이 저장되지 않아요", async ({ page, request }) => {
  await page.goto("/menu?q=모카");
  await page.getByRole("button", { name: "+" }).click();
  await page.getByRole("link", { name: "장바구니 1잔" }).click();
  await page.getByRole("button", { name: "주문하기" }).click();
  await expect(page.getByText("주문하는 분 이름을 적어 주세요")).toBeVisible();

  const res = await request.get("/api/orders");
  expect(await res.json()).toEqual([]);
});

test("사장님이 완료로 바꾸면 손님 화면도 바뀌어요", async ({
  page,
  browser,
  request,
}) => {
  await request.post("/api/orders", {
    data: { customer: "바다", items: [{ menuId: 3, qty: 1 }] },
  });
  await page.goto("/orders");
  await expect(page.getByText("준비 중")).toBeVisible();

  const owner = await browser.newPage();
  await owner.goto("/admin/orders");
  await owner.getByRole("button", { name: "완료로 바꾸기" }).click();
  await expect(page.getByText("완료", { exact: true })).toBeVisible({
    timeout: 8000,
  });
  await owner.close();
});
