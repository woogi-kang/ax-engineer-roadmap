import { useState } from "react";
import { createRoot } from "react-dom/client";

type Menu = { name: string; price: number };
const menus: Menu[] = [
  { name: "아메리카노", price: 4500 },
  { name: "라떼", price: 5000 },
  { name: "모카", price: 5500 },
];

function App() {
  const [cart, setCart] = useState<Menu[]>([]);
  const total = cart.reduce((s, m) => s + m.price, 0);

  return (
    <>
      <header>
        <h1>우리 카페</h1>
        <span id="badge">{cart.length}잔</span>
      </header>
      <main>
        <div className="menus">
          {menus.map((m) => (
            <button key={m.name} onClick={() => setCart([...cart, m])}>
              {m.name} 담기
            </button>
          ))}
        </div>
        <h2>장바구니</h2>
        <ul>
          {cart.map((m, i) => (
            <li key={i}>
              {m.name} {m.price}원
            </li>
          ))}
        </ul>
        <div className="row">
          <span id="total">합계 {total}원</span>
          <button id="remove" onClick={() => setCart(cart.slice(0, -1))}>
            마지막 잔 빼기
          </button>
        </div>
      </main>
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
