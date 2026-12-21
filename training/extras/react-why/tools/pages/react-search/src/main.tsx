import { useState } from "react";
import { createRoot } from "react-dom/client";

const menus = ["아메리카노", "라떼", "모카", "녹차"];

function App() {
  const [keyword, setKeyword] = useState("");
  const shown = menus.filter((m) => m.includes(keyword));
  return (
    <>
      <input
        placeholder="메뉴 이름"
        value={keyword}
        onChange={(e) => setKeyword(e.target.value)}
      />
      <ul>
        {shown.map((m) => (
          <li key={m}>{m}</li>
        ))}
      </ul>
    </>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
