import { useState } from "react";

export default function Later() {
  const [count, setCount] = useState(0);

  function handleClick() {
    setCount(count + 1);
    setTimeout(() => console.log("2초 뒤", count), 2000);
  }

  return <button onClick={handleClick}>{count}잔</button>;
}
