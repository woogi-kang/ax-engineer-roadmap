import MenuCard from "./MenuCard";

function MenuList() {
  const menus = [
    { id: 1, name: "아메리카노", price: 4500 },
    { id: 2, name: "라떼", price: 5000 },
    { id: 3, name: "모카", price: 5500 },
  ];

  return (
    <section>
      {menus.map((m) => (
        <MenuCard key={m.id} name={m.name} price={m.price} />
      ))}
    </section>
  );
}

export default MenuList;
