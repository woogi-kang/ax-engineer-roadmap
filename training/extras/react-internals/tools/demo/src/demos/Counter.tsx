import { useState } from "react";

export default function Counter() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  function handleClick() {
    setCount(count + 1);
    console.log("클릭 직후", count);
  }

  return <button onClick={handleClick}>{count}잔</button>;
}
