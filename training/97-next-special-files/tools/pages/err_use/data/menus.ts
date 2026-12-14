export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false },
  { id: 2, name: "라떼", price: 5000, soldOut: true },
  { id: 3, name: "모카", price: 5500, soldOut: false },
  { id: 4, name: "녹차", price: 4800, soldOut: false },
];

const serverOn = false;

export async function getMenus() {
  await new Promise((resolve) => setTimeout(resolve, 2000));
  if (!serverOn) {
    throw new Error("메뉴 서버가 꺼져 있어요");
  }
  return menus;
}
