import "server-only";
import { cacheLife, cacheTag } from "next/cache";
import { pool } from "@/lib/db";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

// DB의 열 이름은 sold_out, 앱의 이름은 soldOut이에요.
type MenuRow = {
  id: number;
  name: string;
  price: number;
  sold_out: boolean;
  image: string;
};

function toMenu(row: MenuRow): Menu {
  return {
    id: row.id,
    name: row.name,
    price: row.price,
    soldOut: row.sold_out,
    image: row.image,
  };
}

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("DB에서 메뉴를 읽어요");
  const { rows } = await pool.query<MenuRow>(
    "select id, name, price, sold_out, image from menus order by id",
  );
  return rows.map(toMenu);
}

export async function addMenu(
  name: string,
  price: number,
  image = "/images/new.jpg",
): Promise<Menu> {
  const { rows } = await pool.query<MenuRow>(
    "insert into menus (name, price, image) values ($1, $2, $3) returning id, name, price, sold_out, image",
    [name, price, image],
  );
  return toMenu(rows[0]);
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  const { rows } = await pool.query<MenuRow>(
    "update menus set sold_out = not sold_out where id = $1 returning id, name, price, sold_out, image",
    [id],
  );
  if (rows.length === 0) {
    throw new Error(`없는 메뉴예요: ${id}`);
  }
  return toMenu(rows[0]);
}

export async function deleteMenu(id: number): Promise<void> {
  const { rowCount } = await pool.query("delete from menus where id = $1", [
    id,
  ]);
  if (rowCount === 0) {
    throw new Error(`없는 메뉴예요: ${id}`);
  }
}
