import "server-only";
import { cacheLife, cacheTag } from "next/cache";
import { adminDb } from "@/lib/firebase/admin";

export type Menu = {
  id: number;
  name: string;
  price: number;
  soldOut: boolean;
  image: string;
};

// 메뉴 사진은 Storage 대신 public/images 폴더에 두고, Firestore에는 경로만 적어요
export const MENU_IMAGES = [
  "/images/americano.jpg",
  "/images/latte.jpg",
  "/images/mocha.jpg",
  "/images/greentea.jpg",
  "/images/new.jpg",
] as const;

// 문서 ID는 메뉴 번호를 글자로 바꾼 값이에요 ("1", "2", ...)
const menusRef = adminDb.collection("menus");

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("menus");
  console.log("Firestore에서 메뉴를 읽어요");
  const snap = await menusRef.orderBy("id").get();
  return snap.docs.map((doc) => doc.data() as Menu);
}

export async function addMenu(
  name: string,
  price: number,
  image: string,
): Promise<Menu> {
  // 마지막 번호를 읽고 새 번호로 쓰는 일을 한 번에 해요
  return adminDb.runTransaction(async (tx) => {
    const last = await tx.get(menusRef.orderBy("id", "desc").limit(1));
    const id = (last.docs[0]?.get("id") ?? 0) + 1;
    const menu = { id, name, price, soldOut: false, image };
    tx.create(menusRef.doc(String(id)), menu);
    return menu;
  });
}

export async function toggleMenuSoldOut(id: number): Promise<Menu> {
  const ref = menusRef.doc(String(id));
  return adminDb.runTransaction(async (tx) => {
    const snap = await tx.get(ref);
    if (!snap.exists) {
      throw new Error(`없는 메뉴예요: ${id}`);
    }
    const menu = snap.data() as Menu;
    menu.soldOut = !menu.soldOut;
    tx.update(ref, { soldOut: menu.soldOut });
    return menu;
  });
}

export async function deleteMenu(id: number): Promise<void> {
  await menusRef.doc(String(id)).delete();
}
