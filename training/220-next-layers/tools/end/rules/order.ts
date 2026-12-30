import { z } from "zod";

export const MAX_QTY = 10;

export type OrderStatus = "준비 중" | "완료";

export type OrderLine = { menuId: number; qty: number };

export type OrderItem = OrderLine & { name: string; price: number };

type MenuInfo = { id: number; name: string; price: number; soldOut: boolean };

const qtyMessage = `한 번에 1잔부터 ${MAX_QTY}잔까지예요`;

export const OrderSchema = z.object({
  customer: z.string().trim().min(1, "주문하는 분 이름을 적어 주세요"),
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().min(1, qtyMessage),
      }),
      "장바구니 내용을 읽지 못했어요",
    )
    .min(1, "장바구니가 비어 있어요")
    .refine(
      (lines) => lines.reduce((sum, i) => sum + i.qty, 0) <= MAX_QTY,
      qtyMessage,
    ),
});

export class OrderError extends Error {}

export function fillItems(lines: OrderLine[], menus: MenuInfo[]): OrderItem[] {
  return lines.map(({ menuId, qty }) => {
    const menu = menus.find((m) => m.id === menuId);
    if (!menu) {
      throw new OrderError(`${menuId}번 메뉴는 없어요`);
    }
    if (menu.soldOut) {
      throw new OrderError(`${menu.name}는 지금 품절이에요`);
    }
    return { menuId, name: menu.name, price: menu.price, qty };
  });
}

export function sumItems(items: { price: number; qty: number }[]): number {
  return items.reduce((sum, i) => sum + i.price * i.qty, 0);
}
