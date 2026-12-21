import { useState } from "react";

type Menu = { id: number; name: string };

export default function Keys() {
  const [menus, setMenus] = useState<Menu[]>([
    { id: 1, name: "아메리카노" },
    { id: 2, name: "라떼" },
  ]);
  const useId = new URLSearchParams(location.search).get("key") === "id";

  function addFirst() {
    setMenus([{ id: 3, name: "녹차" }, ...menus]);
  }

  return (
    <div>
      <button onClick={addFirst}>맨 앞에 녹차</button>
      {menus.map((m, index) => (
        <p key={useId ? m.id : index}>
          {m.name} <input placeholder="메모" />
        </p>
      ))}
    </div>
  );
}
