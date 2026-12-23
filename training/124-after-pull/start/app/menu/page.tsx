const menus = [
  { id: 1, name: "아메리카노", price: 4500 },
  { id: 2, name: "라떼", price: 5000 },
  { id: 3, name: "모카", price: 5500 },
  { id: 4, name: "녹차", price: 4800 },
  { id: 5, name: "카푸치노", price: 5000 },
  { id: 6, name: "유자차", price: 5500 },
];

export default function MenuPage() {
  return (
    <main>
      <h1>메뉴</h1>
      <ul>
        {menus.map((menu) => (
          <li key={menu.id}>
            {menu.name} {menu.price.toLocaleString("ko-KR")}원
          </li>
        ))}
      </ul>
    </main>
  );
}
