import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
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
  customer: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  createdAt: string;
};

const FILE = path.join(
  process.cwd(),
  "data",
  process.env.ORDERS_FILE ?? "orders.json",
);

export async function getOrders(): Promise<Order[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

async function saveOrders(orders: Order[]) {
  await writeFile(FILE, JSON.stringify(orders, null, 2));
}

export class OrderError extends Error {}

export async function addOrder(
  customer: string,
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

  const orders = await getOrders();
  const order: Order = {
    id: Math.max(0, ...orders.map((o) => o.id)) + 1,
    customer,
    items,
    total: items.reduce((sum, i) => sum + i.price * i.qty, 0),
    status: "준비 중",
    createdAt: new Date().toISOString(),
  };
  await saveOrders([...orders, order]);
  return order;
}

export async function updateOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<Order | undefined> {
  const orders = await getOrders();
  const order = orders.find((o) => o.id === id);
  if (!order) {
    return undefined;
  }
  order.status = status;
  await saveOrders(orders);
  return order;
}

export async function deleteOrder(id: number): Promise<boolean> {
  const orders = await getOrders();
  const rest = orders.filter((o) => o.id !== id);
  if (rest.length === orders.length) {
    return false;
  }
  await saveOrders(rest);
  return true;
}
