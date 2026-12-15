import MenuCard from "./MenuCard";

function MenuList() {
  return (
    <section>
      <MenuCard name="아메리카노" price={4500} />
      <MenuCard name="라떼" price={5000} size="L" />
      <MenuCard name="모카" price={5500} />
    </section>
  );
}

export default MenuList;
