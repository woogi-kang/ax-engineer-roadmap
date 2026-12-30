import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import {
  fillItems,
  sumItems,
  type OrderItem,
  type OrderLine,
  type OrderStatus,
} from "@/rules/order";
import { getMenus } from "./menus";

export type Order = {
  id: number;
  customer: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  createdAt: string;
};

const FILE = path.join(process.cwd(), "data", "orders.json");

export async function getOrders(): Promise<Order[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

async function saveOrders(orders: Order[]) {
  await writeFile(FILE, JSON.stringify(orders, null, 2));
}

export async function addOrder(
  customer: string,
  lines: OrderLine[],
): Promise<Order> {
  const items = fillItems(lines, await getMenus());
  const orders = await getOrders();
  const order: Order = {
    id: Math.max(0, ...orders.map((o) => o.id)) + 1,
    customer,
    items,
    total: sumItems(items),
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
