import MenuCard from "@/components/MenuCard";
import { menus } from "@/data/menu";

export default function Home() {
  return (
    <main className="min-h-screen bg-amber-50 p-10">
      <h1 className="text-center text-4xl font-bold text-amber-900">
        우리 카페 메뉴
      </h1>
      {menus.map((m) => (
        <MenuCard
          key={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
        />
      ))}
    </main>
  );
}
