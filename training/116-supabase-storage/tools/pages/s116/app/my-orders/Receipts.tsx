import { createClient } from "@/lib/supabase/server";

export default async function Receipts({ userId }: { userId: string }) {
  const supabase = await createClient();
  const { data: files } = await supabase.storage.from("receipts").list(userId);

  const links = await Promise.all(
    (files ?? []).map(async (f) => {
      const { data } = await supabase.storage
        .from("receipts")
        .createSignedUrl(`${userId}/${f.name}`, 60);
      return { name: f.name, url: data?.signedUrl };
    }),
  );

  return (
    <ul className="mt-4 space-y-2">
      {links.map((r) => (
        <li key={r.name}>
          <a href={r.url} className="text-amber-800 underline">
            {r.name}
          </a>
          <span className="ml-2 text-sm text-gray-500">60초 동안 열려요</span>
        </li>
      ))}
    </ul>
  );
}
