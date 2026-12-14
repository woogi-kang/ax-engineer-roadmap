import MenuCard from "./MenuCard";
import MenuSection from "./MenuSection";

function MenuList() {
  return (
    <>
      <MenuSection title="커피">
        <MenuCard name="아메리카노" price={4500} />
        <MenuCard name="라떼" price={5000} />
        <MenuCard name="모카" price={5500} />
      </MenuSection>
      <MenuSection title="디저트">
        <MenuCard name="치즈케이크" price={6000} buttonText="예약" />
        <MenuCard name="쿠키" price={3000} buttonText="예약" />
      </MenuSection>
    </>
  );
}

export default MenuList;
