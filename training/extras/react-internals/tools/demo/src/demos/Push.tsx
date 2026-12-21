import { useState } from "react";

export default function Push() {
  const [cart, setCart] = useState<string[]>([]);
  console.log("렌더", cart.length);

  function addPush() {
    cart.push("라떼");
    setCart(cart);
  }

  function addNew() {
    setCart([...cart, "라떼"]);
  }

  return (
    <div>
      <p>{cart.length}잔</p>
      <button id="push" onClick={addPush}>push로 담기</button>
      <button id="new" onClick={addNew}>새 배열로 담기</button>
    </div>
  );
}
