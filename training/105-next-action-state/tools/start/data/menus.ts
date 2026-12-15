import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { cacheLife, cacheTag } from "next/cache";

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
  console.log("menus.json에서 메뉴를 읽어요");
  return readMenus();
}

export async function addMenu(name: string, price: number): Promise<Menu> {
  const menus = await readMenus();
  const id = Math.max(0, ...menus.map((m) => m.id)) + 1;
  const menu = { id, name, price, soldOut: false, image: "/images/new.jpg" };
  await writeFile(FILE, JSON.stringify([...menus, menu], null, 2));
  return menu;
}
