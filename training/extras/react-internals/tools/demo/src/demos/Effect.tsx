import { useEffect, useState } from "react";

export default function Effect() {
  const [count, setCount] = useState(0);
  console.log("렌더", count);

  useEffect(() => {
    console.log("effect", count);
    document.title = `${count}잔`;
    return () => console.log("정리", count);
  }, [count]);

  return <button onClick={() => setCount(count + 1)}>{count}잔</button>;
}
