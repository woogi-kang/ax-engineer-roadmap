import assert from "node:assert/strict";
import test from "node:test";
import { fillItems, OrderError, OrderSchema, sumItems } from "./order.ts";

const menus = [
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
];

test("품절이면 막아요", () => {
  assert.throws(() => fillItems([{ menuId: 2, qty: 1 }], menus), OrderError);
});

test("가격은 메뉴에서 채워요", () => {
  assert.equal(sumItems(fillItems([{ menuId: 3, qty: 2 }], menus)), 11000);
});

test("11잔은 막아요", () => {
  const body = { customer: "하늘", items: [{ menuId: 3, qty: 11 }] };
  assert.equal(OrderSchema.safeParse(body).success, false);
});

test("모두 더해 20잔이어도 막아요", () => {
  const items = [
    { menuId: 3, qty: 10 },
    { menuId: 1, qty: 10 },
  ];
  const body = { customer: "하늘", items };
  assert.equal(OrderSchema.safeParse(body).success, false);
});
