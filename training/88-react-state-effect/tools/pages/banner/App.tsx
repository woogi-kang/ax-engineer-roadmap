import Header from "./components/Header";
import MenuList from "./components/MenuList";
import Footer from "./components/Footer";
import TodayPick from "./components/TodayPick";

function App() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <Header />
      <TodayPick />
      <MenuList />
      <Footer />
    </main>
  );
}

export default App;
