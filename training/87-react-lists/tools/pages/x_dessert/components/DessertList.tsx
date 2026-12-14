import MenuCard from "./MenuCard";
import { desserts } from "../data/menu";

function DessertList() {
  return (
    <section>
      <h2 className="mt-10 text-center text-3xl font-bold text-amber-900">디저트</h2>
      {desserts.map((m) => (
        <MenuCard
          key={m.id}
          name={m.name}
          price={m.price}
          soldOut={m.soldOut}
        />
      ))}
    </section>
  );
}

export default DessertList;
