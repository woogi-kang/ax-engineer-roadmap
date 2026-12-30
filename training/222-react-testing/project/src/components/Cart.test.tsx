import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test, vi } from "vitest";
import Cart from "./Cart";

const items = [
  { id: 1, name: "아메리카노", price: 4500, qty: 2 },
  { id: 3, name: "모카", price: 5500, qty: 1 },
];

test("합계는 가격과 수량을 곱해 더해요", () => {
  render(<Cart items={items} onRemove={() => {}} onClear={() => {}} />);
  expect(screen.getByText("합계 14500원")).toBeInTheDocument();
});

test("빼기를 누르면 그 메뉴 번호를 알려 줘요", async () => {
  const onRemove = vi.fn();
  render(<Cart items={items} onRemove={onRemove} onClear={() => {}} />);
  await userEvent.click(screen.getAllByRole("button", { name: "빼기" })[1]);
  expect(onRemove).toHaveBeenCalledWith(3);
});
