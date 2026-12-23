import "server-only";
import { pool } from "@/lib/db";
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

type OrderRow = {
  id: number;
  customer: string;
  items: OrderItem[];
  total: number;
  status: OrderStatus;
  created_at: Date;
};

const COLUMNS = "id, customer, items, total, status, created_at";

function toOrder(row: OrderRow): Order {
  return {
    id: row.id,
    customer: row.customer,
    items: row.items,
    total: row.total,
    status: row.status,
    createdAt: row.created_at.toISOString(),
  };
}

export async function getOrders(): Promise<Order[]> {
  const { rows } = await pool.query<OrderRow>(
    `select ${COLUMNS} from orders order by id`,
  );
  return rows.map(toOrder);
}

// userId는 폼이 아니라 로그인 토큰(getClaims의 sub)에서 꺼낸 값만 넘겨요.
export async function getMyOrders(userId: string): Promise<Order[]> {
  const { rows } = await pool.query<OrderRow>(
    `select ${COLUMNS} from orders where user_id = $1 order by id desc`,
    [userId],
  );
  return rows.map(toOrder);
}

export class OrderError extends Error {}

export async function addOrder(
  customer: string,
  lines: { menuId: number; qty: number }[],
  userId: string | null = null,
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
  const total = items.reduce((sum, i) => sum + i.price * i.qty, 0);

  const { rows } = await pool.query<OrderRow>(
    `insert into orders (user_id, customer, items, total)
     values ($1, $2, $3, $4)
     returning ${COLUMNS}`,
    [userId, customer, JSON.stringify(items), total],
  );
  return toOrder(rows[0]);
}

export async function updateOrderStatus(
  id: number,
  status: OrderStatus,
): Promise<Order | undefined> {
  const { rows } = await pool.query<OrderRow>(
    `update orders set status = $2 where id = $1 returning ${COLUMNS}`,
    [id, status],
  );
  return rows[0] ? toOrder(rows[0]) : undefined;
}

export async function deleteOrder(id: number): Promise<boolean> {
  const { rowCount } = await pool.query("delete from orders where id = $1", [id]);
  return (rowCount ?? 0) > 0;
}
