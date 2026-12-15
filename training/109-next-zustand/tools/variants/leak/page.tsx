import type { Metadata } from "next";
import MenuCard from "@/components/MenuCard";
import MenuFilter from "@/components/MenuFilter";
import Notice from "@/components/Notice";
import ServerPeek from "@/components/ServerPeek";
import { getMenus } from "@/data/menus";

export const metadata: Metadata = {
  title: "메뉴",
  description: "우리 카페의 커피와 차 메뉴예요",
};

export default async function MenuPage({ searchParams }: PageProps<"/menu">) {
  const { q, sort, add } = await searchParams;
  const keyword = typeof q === "string" ? q : "";
  const menus = await getMenus();

  const list = menus.filter((m) => m.name.includes(keyword));
  if (sort === "price-asc") {
    list.sort((a, b) => a.price - b.price);
  } else if (sort === "price-desc") {
    list.sort((a, b) => b.price - a.price);
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <MenuFilter />
      <ServerPeek add={add === "1"} />
      <div className="mt-6 space-y-3">
        <Notice />
        {list.length === 0 && (
          <p className="text-lg text-amber-700">
            &quot;{keyword}&quot;에 맞는 메뉴가 없어요
          </p>
        )}
        {list.map((m) => (
          <MenuCard
            key={m.id}
            id={m.id}
            name={m.name}
            price={m.price}
            soldOut={m.soldOut}
            image={m.image}
          />
        ))}
      </div>
    </main>
  );
}
