import Header from "./components/Header";
import MenuList from "./components/MenuList";
import { Footer } from "./components/Footer";

function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header />
      <MenuList />
      <Footer />
    </main>
  );
}

export default App;
