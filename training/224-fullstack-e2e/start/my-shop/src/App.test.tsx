import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, expect, test, vi } from "vitest";
import App from "./App";

const products = [
  { id: 1, name: "스프링노트", price: 4500, soldOut: false, category: "문구" },
  { id: 2, name: "볼펜", price: 5000, soldOut: true, category: "문구" },
  { id: 4, name: "가위", price: 4800, soldOut: false, category: "소품" },
];
const saved = { id: 1, productId: 1, qty: 1, status: "접수" };
const ask = vi.fn();

beforeEach(() => {
  ask.mockReset();
  ask.mockImplementation(async (url) =>
    url === "/api/products"
      ? Response.json(products)
      : Response.json(saved, { status: 201 }),
  );
  vi.stubGlobal("fetch", ask);
});

test("같은 상품을 두 번 주문하면 한 줄에 두 개예요", async () => {
  render(<App />);
  const [note] = await screen.findAllByRole("button", { name: "주문" });
  await userEvent.click(note);
  await userEvent.click(note);
  expect(screen.getByText("장바구니 2개")).toBeInTheDocument();
  expect(screen.getByText(/스프링노트 × 2/)).toBeInTheDocument();
});

test("품절 상품에는 주문 버튼이 없어요", async () => {
  render(<App />);
  const buttons = await screen.findAllByRole("button", { name: "주문" });
  expect(buttons).toHaveLength(2);
});

test("주문하면 주문 번호가 나와요", async () => {
  render(<App />);
  const [note] = await screen.findAllByRole("button", { name: "주문" });
  await userEvent.click(note);
  expect(await screen.findByText("1번 주문을 받았어요")).toBeInTheDocument();
});

test("이름으로 찾으면 맞는 상품만 남아요", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "가위" });
  await userEvent.type(screen.getByPlaceholderText("상품 찾기"), "가");
  expect(screen.getByRole("heading", { name: "가위" })).toBeInTheDocument();
  const note = screen.queryByRole("heading", { name: "스프링노트" });
  expect(note).not.toBeInTheDocument();
});

test("서버가 500이면 안내와 다시 시도가 나와요", async () => {
  ask.mockResolvedValueOnce(
    Response.json({ detail: "서버 오류" }, { status: 500 }),
  );
  render(<App />);
  const retry = await screen.findByRole("button", { name: "다시 시도" });
  expect(screen.getByText("상품을 불러오지 못했어요")).toBeInTheDocument();
  await userEvent.click(retry);
  const scissors = await screen.findByRole("heading", { name: "가위" });
  expect(scissors).toBeInTheDocument();
});

test("조건 지우기를 누르면 처음 목록으로 돌아가요", async () => {
  render(<App />);
  await screen.findByRole("heading", { name: "가위" });
  await userEvent.click(screen.getByRole("button", { name: "소품" }));
  expect(screen.getByText("1개")).toBeInTheDocument();
  await userEvent.click(screen.getByRole("button", { name: "조건 지우기" }));
  expect(screen.getByText("3개")).toBeInTheDocument();
});
