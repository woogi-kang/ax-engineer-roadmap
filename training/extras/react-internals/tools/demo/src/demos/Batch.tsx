import { useState } from "react";

export default function Batch() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  function addValue() {
    setCount(count + 1);
    setCount(count + 1);
    setCount(count + 1);
  }

  function addFn() {
    setCount((c) => c + 1);
    setCount((c) => c + 1);
    setCount((c) => c + 1);
  }

  return (
    <div>
      <p>{count}잔</p>
      <button id="v" onClick={addValue}>값으로 +3</button>
      <button id="f" onClick={addFn}>함수로 +3</button>
    </div>
  );
}
