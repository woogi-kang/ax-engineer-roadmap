export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
};

export async function getMenus(): Promise<Menu[]> {
  const res = await fetch("http://localhost:8000/api/menus.json");
  if (!res.ok) {
    throw new Error(`메뉴 서버 응답 오류: ${res.status}`);
  }
  return res.json();
}
