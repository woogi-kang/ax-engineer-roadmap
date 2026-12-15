import MenuCard from "@/components/MenuCard";
import Notice from "@/components/Notice";
import { createClient } from "@/lib/supabase/server";

export default async function MenuPage() {
  const supabase = await createClient();
  const { data: menus, error } = await supabase.from("menus").select();
  if (error) {
    throw new Error(error.message);
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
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
