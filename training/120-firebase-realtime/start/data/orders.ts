import "server-only";
import { adminDb } from "@/lib/firebase/admin";
import { getMenus } from "./menus";

export type OrderItem = {
  menuId: number;
  name: string;
  price: number;
  qty: number;
};

export type OrderStatus = "준비 중" | "완료";

export type Order = {
  id: number;
  userId: string;
  customer: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  createdAt: string;
};

// 메뉴처럼 문서 ID는 주문 번호를 글자로 바꾼 값이에요
const ordersRef = adminDb.collection("orders");

export async function getOrders(): Promise<OrderSummary[]> {
  const snap = await ordersRef.orderBy("id").get();
  return snap.docs.map((doc) => toSummary(doc.data() as Order));
}

export class OrderError extends Error {}

export async function addOrder(
  user: { uid: string; name: string },
  lines: { menuId: number; qty: number }[],
): Promise<Order> {
  const menus = await getMenus();
  const items: OrderItem[] = lines.map(({ menuId, qty }) => {
    const menu = menus.find((m) => m.id === menuId);
    if (!menu) {
      throw new OrderError(`${menuId}번 메뉴는 없어요`);
    }
    if (menu.soldOut) {
      throw new OrderError(`${menu.name}는 지금 품절이에요`);
    }
    return { menuId, name: menu.name, price: menu.price, qty };
  });

  return adminDb.runTransaction(async (tx) => {
    const last = await tx.get(ordersRef.orderBy("id", "desc").limit(1));
    const order: Order = {
      id: (last.docs[0]?.get("id") ?? 0) + 1,
      // 누구 주문인지는 폼이 아니라 서버가 확인한 세션에서 가져와요
      userId: user.uid,
      customer: user.name,
      items,
      total: items.reduce((sum, i) => sum + i.price * i.qty, 0),
      status: "준비 중",
      createdAt: new Date().toISOString(),
    };
    tx.create(ordersRef.doc(String(order.id)), order);
    return order;
  });
}

export async function updateOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<OrderSummary | undefined> {
  const ref = ordersRef.doc(String(id));
  return adminDb.runTransaction(async (tx) => {
    const snap = await tx.get(ref);
    if (!snap.exists) {
      return undefined;
    }
    const order = snap.data() as Order;
    order.status = status;
    tx.update(ref, { status });
    return toSummary(order);
  });
}

export async function deleteOrder(id: number): Promise<boolean> {
  const ref = ordersRef.doc(String(id));
  const snap = await ref.get();
  if (!snap.exists) {
    return false;
  }
  await ref.delete();
  return true;
}

// 화면과 API로 내보내는 모양이에요. 누구 주문인지(userId, customer)는 넣지 않아요
export type OrderSummary = Omit<Order, "userId" | "customer">;

function toSummary({ id, items, total, status, createdAt }: Order): OrderSummary {
  return { id, items, total, status, createdAt };
}
