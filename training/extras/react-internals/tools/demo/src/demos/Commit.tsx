import { useState } from "react";

export default function Commit() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  return (
    <div>
      <h1>우리 카페</h1>
      <p>아메리카노 4500원</p>
      <button onClick={() => setCount(count + 1)}>{count}잔</button>
    </div>
  );
}
