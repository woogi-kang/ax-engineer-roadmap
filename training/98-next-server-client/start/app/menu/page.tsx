import Link from "next/link";
import { getMenus } from "@/data/menus";

export default async function MenuPage() {
  const list = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">메뉴</h1>
      <ul className="mt-6 space-y-3">
        {list.map((m) => (
          <li key={m.id}>
            <Link
              href={`/menu/${m.id}`}
              className="text-xl text-amber-800 underline"
            >
              {m.name} {m.price}원
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
