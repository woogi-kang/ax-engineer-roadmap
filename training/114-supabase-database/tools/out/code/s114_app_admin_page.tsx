import type { Metadata } from "next";
import Link from "next/link";
import { getMenus } from "@/data/menus";
import MenuForm from "@/components/MenuForm";
import SoldOutToggle from "@/components/SoldOutToggle";
import { removeMenu } from "./actions";

export const metadata: Metadata = {
  title: "가게 관리",
  robots: {
    index: false,
  },
};

export default async function AdminPage() {
  const menus = await getMenus();
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">가게 관리</h1>
      <Link
        href="/admin/orders"
        className="mt-2 inline-block text-amber-800 underline"
      >
        주문 관리로 가기
      </Link>
      <MenuForm />
      <ul className="mt-6 space-y-2">
        {menus.map((m) => (
          <li
            key={m.id}
            className="flex gap-4 border-b border-amber-200 py-2 text-lg text-amber-900"
          >
            <span className="w-40 font-bold">{m.name}</span>
            <span>{m.price}원</span>
            <SoldOutToggle id={m.id} soldOut={m.soldOut} />
            <form action={removeMenu.bind(null, m.id)}>
              <button className="text-sm text-red-700 underline">삭제</button>
            </form>
          </li>
        ))}
      </ul>
    </main>
  );
}
