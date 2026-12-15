import Image from "next/image";
import { notFound } from "next/navigation";
import Link from "next/link";
import { getMenus } from "@/data/menus";
import type { Metadata } from "next";

type Props = {
  params: Promise<{ id: string }>;
};

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const menus = await getMenus();
  const menu = menus.find((m) => m.id === Number(id));

  if (!menu) {
    return { title: "없는 메뉴" };
  }

  return {
    title: menu.name,
    description: `${menu.name} ${menu.price}원이에요`,
  };
}

export default async function MenuDetail({ params }: Props) {
  const { id } = await params;
  const menus = await getMenus();
  const menu = menus.find((m) => m.id === Number(id));

  if (!menu) {
    notFound();
  }

  const next = menus.find((m) => m.id === menu.id + 1);

  return (
    <main className="p-10">
      <Image
        src={menu.image}
        alt={menu.name}
        width={480}
        height={360}
        preload
        className="mb-6 rounded-xl"
      />
      <h1 className="text-4xl font-bold text-amber-900">{menu.name}</h1>
      <p className="mt-2 text-2xl text-amber-700">{menu.price}원</p>
      {menu.soldOut && (
        <p className="mt-2 font-bold text-red-700">오늘은 품절이에요</p>
      )}
      <div className="mt-6 flex gap-6 text-amber-800 underline">
        <Link href="/menu">← 메뉴 목록</Link>
        {next && <Link href={`/menu/${next.id}`}>다음: {next.name} →</Link>}
      </div>
    </main>
  );
}
