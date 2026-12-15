import { useState } from "react";

function App() {
  const [page, setPage] = useState("home");

  return (
    <div className="min-h-screen">
      <nav className="flex gap-6 bg-amber-900 px-10 py-4 text-lg font-bold text-white">
        <button onClick={() => setPage("home")}>홈</button>
        <button onClick={() => setPage("menu")}>메뉴</button>
        <button onClick={() => setPage("about")}>소개</button>
      </nav>
      <main className="p-10">
        {page === "home" && <h1 className="text-4xl font-bold text-amber-900">우리 카페</h1>}
        {page === "menu" && <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>}
        {page === "about" && <h1 className="text-4xl font-bold text-amber-900">가게 소개</h1>}
      </main>
    </div>
  );
}

export default App;
