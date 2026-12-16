import "server-only";
import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { cacheLife, cacheTag } from "next/cache";
import { pool } from "@/lib/db";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

const FILE = path.join(process.cwd(), "data", "menus.json");

async function readMenus(): Promise<Menu[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("DB에서 메뉴를 읽어요");
  const { rows } = await pool.query<Menu>(
    "select id, name, price, sold_out, image from menus order by id",
  );
  return rows;
}

export async function addMenu(name: string, price: number): Promise<Menu> {
  const menus = await readMenus();
  const id = Math.max(0, ...menus.map((m) => m.id)) + 1;
  const menu = { id, name, price, soldOut: false, image: "/images/new.jpg" };
  await writeFile(FILE, JSON.stringify([...menus, menu], null, 2));
  return menu;
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  const menus = await readMenus();
  const menu = menus.find((m) => m.id === id);
  if (!menu) {
    throw new Error(`없는 메뉴예요: ${id}`);
  }
  menu.soldOut = !menu.soldOut;
  await writeFile(FILE, JSON.stringify(menus, null, 2));
  return menu;
}
