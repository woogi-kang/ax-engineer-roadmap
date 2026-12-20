import { useEffect, useState } from "react";
import Header from "./components/Header";
import BookList from "./components/BookList";

function App() {
  const [doneIds, setDoneIds] = useState<number[]>(() => {
    try {
      const saved = localStorage.getItem("doneIds");
      return saved ? JSON.parse(saved) : [];
    } catch (error) {
      console.error(error);
      return [];
    }
  });

  useEffect(() => {
    localStorage.setItem("doneIds", JSON.stringify(doneIds));
  }, [doneIds]);

  function handleToggle(id: number) {
    if (doneIds.includes(id)) {
      setDoneIds(doneIds.filter((d) => d !== id));
      return;
    }
    setDoneIds([...doneIds, id]);
  }

  return (
    <main className="min-h-screen bg-sky-50 p-10">
      <Header doneCount={doneIds.length} />
      <BookList doneIds={doneIds} onToggle={handleToggle} />
    </main>
  );
}

export default App;
