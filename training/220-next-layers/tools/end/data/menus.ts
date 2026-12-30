import { cacheLife, cacheTag } from "next/cache";
import type { components } from "@/lib/cafe-api";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

type ApiMenu = components["schemas"]["Menu"];

const IMAGES = ["americano", "latte", "mocha", "greentea"];

function toMenu(menu: ApiMenu): Menu {
  return { ...menu, image: `/images/${IMAGES[menu.id - 1] ?? "new"}.jpg` };
}

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("카페 API에 메뉴를 물어요");
  const res = await fetch(`${process.env.CAFE_API_URL}/menus`);
  if (!res.ok) {
    throw new Error(`메뉴 응답 오류: ${res.status}`);
  }
  const menus: ApiMenu[] = await res.json();
  return menus.map(toMenu);
}

export async function addMenu(name: string, price: number): Promise<Menu> {
  throw new Error(`${name}(${price}원) 추가는 카페 API에서 해요`);
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  throw new Error(`${id}번 메뉴의 품절은 카페 API에서 바꿔요`);
}
