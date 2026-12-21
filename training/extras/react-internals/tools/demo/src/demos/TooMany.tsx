import { useState } from "react";

export default function TooMany() {
  const [count, setCount] = useState(0);
  setCount(count + 1);
  return <p>{count}잔</p>;
}
