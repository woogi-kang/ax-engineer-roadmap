import { useEffect, useState } from "react";
import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Cart, { type CartItem } from "./components/Cart";
import Footer from "./components/Footer";
import { menus } from "./data/menu";

function App() {
  const [cart, setCart] = useState<CartItem[]>(() => {
    try {
      const saved = localStorage.getItem("cart");
      return saved ? JSON.parse(saved) : [];
    } catch (error) {
      return [];
    }
  });

  useEffect(() => {
    localStorage.setItem("cart", JSON.stringify(cart));
  }, [cart]);

  function handleAdd(id: number) {
    const inCart = cart.find((c) => c.id === id);
    if (inCart) {
      setCart(cart.map((c) => (c.id === id ? { ...c, qty: c.qty + 1 } : c)));
      return;
    }
    const menu = menus.find((m) => m.id === id);
    if (menu) {
      setCart([
        ...cart,
        { id: menu.id, name: menu.name, price: menu.price, qty: 1 },
      ]);
    }
  }

  function handleRemove(id: number) {
    setCart(cart.filter((c) => c.id !== id));
  }

  function handleClear() {
    setCart([]);
  }

  const count = cart.reduce((sum, c) => sum + c.qty, 0);

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header count={count} />
      <MenuList onAdd={handleAdd} />
      <Cart items={cart} onRemove={handleRemove} onClear={handleClear} />
      <Footer />
    </main>
  );
}

export default App;
