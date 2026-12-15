import Header from "./components/Header";
import Notice from "./components/Notice";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";

function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header />
      <Notice />
      <MenuList />
      <Footer />
    </main>
  );
}

export default App;
