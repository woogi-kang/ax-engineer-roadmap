import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import App from "./App";

const menus = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false, category: "커피" },
  { id: 2, name: "라떼", price: 5000, soldOut: true, category: "커피" },
  { id: 4, name: "녹차", price: 4800, soldOut: false, category: "차" },
];
const saved = { id: 1, menuId: 1, qty: 1, status: "접수" };
const ask = vi.fn();

beforeEach(() => {
  ask.mockReset();
  ask.mockImplementation(async (url) =>
    url === "/api/menus"
      ? Response.json(menus)
      : Response.json(saved, { status: 201 }),
  );
  vi.stubGlobal("fetch", ask);
});

test("같은 메뉴를 두 번 주문하면 한 줄에 두 잔이에요", async () => {
  render(<App />);
  const [americano] = await screen.findAllByRole("button", { name: "주문" });
  await userEvent.click(americano);
  await userEvent.click(americano);
  expect(screen.getByText("장바구니 2잔")).toBeInTheDocument();
  expect(screen.getByText(/아메리카노 × 2/)).toBeInTheDocument();
});

test("품절 메뉴에는 주문 버튼이 없어요", async () => {
  render(<App />);
  const buttons = await screen.findAllByRole("button", { name: "주문" });
  expect(buttons).toHaveLength(2);
});

test("주문하면 주문 번호가 나와요", async () => {
  render(<App />);
  const [americano] = await screen.findAllByRole("button", { name: "주문" });
  await userEvent.click(americano);
  expect(await screen.findByText("1번 주문을 받았어요")).toBeInTheDocument();
});

test("이름으로 찾으면 맞는 메뉴만 남아요", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "녹차" });
  await userEvent.type(screen.getByPlaceholderText("메뉴 찾기"), "녹");
  expect(screen.getByRole("heading", { name: "녹차" })).toBeInTheDocument();
  const americano = screen.queryByRole("heading", { name: "아메리카노" });
  expect(americano).not.toBeInTheDocument();
});

test("서버가 500이면 안내와 다시 시도가 나와요", async () => {
  ask.mockResolvedValueOnce(
    Response.json({ detail: "서버 오류" }, { status: 500 }),
  );
  render(<App />);
  const retry = await screen.findByRole("button", { name: "다시 시도" });
  expect(screen.getByText("메뉴를 불러오지 못했어요")).toBeInTheDocument();
  await userEvent.click(retry);
  const tea = await screen.findByRole("heading", { name: "녹차" });
  expect(tea).toBeInTheDocument();
});

test("조건 지우기를 누르면 처음 목록으로 돌아가요", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "녹차" });
  await userEvent.click(screen.getByRole("button", { name: "차" }));
  expect(screen.getByText("1개")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "조건 지우기" }));
  expect(screen.getByText("3개")).toBeInTheDocument();
});
