import { useState } from "react";
import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";

function App() {
  const [count, setCount] = useState(0);

  function handleAdd() {
    console.log("담기를 눌렀어요");
    setCount(count + 1);
  }

  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header count={count} />
      <MenuList onAdd={handleAdd} />
      <Footer />
    </main>
  );
}

export default App;
