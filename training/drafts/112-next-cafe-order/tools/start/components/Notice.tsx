import { cacheLife, cacheTag } from "next/cache";

export default async function Notice() {
  "use cache";
  cacheLife("days");
  cacheTag("notice");
  console.log("파이썬 서버에 공지를 물어요");
  const res = await fetch(`${process.env.MENU_API_URL}/api/notice.json`);
  const notice: { text: string } = await res.json();

  return (
    <p className="mt-4 rounded-xl bg-amber-100 p-4 text-amber-900">
      {notice.text}
    </p>
  );
}
