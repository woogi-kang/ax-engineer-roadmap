import Image from "next/image";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { getMenus } from "@/data/menus";
import PhotoForm from "./PhotoForm";

export default async function AdminMenusPage() {
  const supabase = await createClient();
  const { data: auth } = await supabase.auth.getClaims();
  if (!auth) {
    redirect("/login");
  }
  const menus = await getMenus();

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴 사진</h1>
      <ul className="mt-6 space-y-4">
        {menus.map((m) => (
          <li
            key={m.id}
            className="flex items-center gap-4 rounded-xl border border-amber-200 bg-white p-4"
          >
            {m.image_url ? (
              <Image src={m.image_url} alt={m.name} width={80} height={60} />
            ) : (
              <div className="h-[60px] w-[80px] rounded bg-amber-100" />
            )}
            <span className="w-28 text-lg font-bold">{m.name}</span>
            <PhotoForm id={m.id} />
          </li>
        ))}
      </ul>
    </main>
  );
}
