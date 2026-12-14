import { useState } from "react";
import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";
import { menus, type Menu } from "./data/menu";

function App() {
  const [cart, setCart] = useState<Menu[]>([]);

  function handleAdd(id: number) {
    const menu = menus.find((m) => m.id === id);
    if (menu) {
      setCart([...cart, menu]);
    }
  }

  const total = cart.reduce((sum, m) => sum + m.price, 0);

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header count={cart.length} />
      <p className="mt-6 text-center text-xl font-bold text-amber-900">합계 {total}원</p>
      <MenuList onAdd={handleAdd} />
      <Footer />
    </main>
  );
}

export default App;
