import { cacheLife, cacheTag } from "next/cache";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("파이썬 서버에 메뉴를 물어요");
  const res = await fetch(`${process.env.MENU_API_URL}/api/menus.json`);
  if (!res.ok) {
    throw new Error(`메뉴 서버 응답 오류: ${res.status}`);
  }
  return res.json();
}
