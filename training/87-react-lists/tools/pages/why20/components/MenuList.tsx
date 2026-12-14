import MenuCard from "./MenuCard";

function MenuList() {
  return (
    <section>
      <MenuCard name="아메리카노" price={4500} />
      <MenuCard name="라떼" price={5000} />
      <MenuCard name="모카" price={5500} />
      <MenuCard name="녹차" price={4800} />
      <MenuCard name="카푸치노" price={5000} />
      <MenuCard name="바닐라라떼" price={5500} />
      <MenuCard name="카라멜마키아토" price={5800} />
      <MenuCard name="콜드브루" price={5000} />
      <MenuCard name="에스프레소" price={4000} />
      <MenuCard name="플랫화이트" price={5500} />
      <MenuCard name="아인슈페너" price={6000} />
      <MenuCard name="흑당라떼" price={5800} />
      <MenuCard name="말차라떼" price={5500} />
      <MenuCard name="고구마라떼" price={5500} />
      <MenuCard name="딸기라떼" price={6000} />
      <MenuCard name="레몬에이드" price={5500} />
      <MenuCard name="자몽에이드" price={5500} />
      <MenuCard name="유자차" price={5000} />
      <MenuCard name="캐모마일" price={4500} />
      <MenuCard name="핫초코" price={5000} />
    </section>
  );
}

export default MenuList;
