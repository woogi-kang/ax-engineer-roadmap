export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  category: string;
};

export const menus: Menu[] = [
  { id: 1, name: "아메리카노", price: 4500, soldOut: false, category: "커피" },
  { id: 2, name: "라떼", price: 5000, soldOut: true, category: "커피" },
  { id: 3, name: "모카", price: 5500, soldOut: false, category: "커피" },
  { id: 4, name: "녹차", price: 4800, soldOut: false, category: "차" },
  { id: 5, name: "유자차", price: 5200, soldOut: false, category: "차" },
  {
    id: 6,
    name: "치즈케이크",
    price: 6500,
    soldOut: false,
    category: "디저트",
  },
  { id: 7, name: "마들렌", price: 3500, soldOut: true, category: "디저트" },
  { id: 8, name: "쿠키", price: 2800, soldOut: false, category: "디저트" },
];
