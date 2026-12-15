import MenuCard from "@/components/MenuCard";
import Notice from "@/components/Notice";
import { getMenus } from "@/data/menus";

export default async function MenuPage({
  searchParams,
}: {
  searchParams: Promise<{ q?: string }>;
}) {
  const { q = "" } = await searchParams;
  const menus = await getMenus(q);

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <form action="/menu" className="mt-6">
        <input
          name="q"
          defaultValue={q}
          placeholder="메뉴 이름으로 찾기"
          className="w-full rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
      </form>
      <div className="mt-6 space-y-3">
        <Notice />
        {menus.map((m) => (
          <MenuCard
            key={m.id}
            id={m.id}
            name={m.name}
            price={m.price}
            soldOut={m.sold_out}
          />
        ))}
      </div>
    </main>
  );
}
