import Link from "next/link";
import PostFilter from "@/components/PostFilter";
import { getPosts } from "@/data/posts";

export default async function Home({ searchParams }: PageProps<"/">) {
  const { q, sort } = await searchParams;
  const keyword = typeof q === "string" ? q : "";
  const posts = await getPosts();

  const list = posts.filter(
    (p) => p.title.includes(keyword) || p.topic.includes(keyword),
  );
  if (sort === "seats") {
    list.sort((a, b) => b.capacity - b.joined - (a.capacity - a.joined));
  }

  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-indigo-900">스터디 모집</h1>
      <PostFilter />
      {list.length === 0 && (
        <p className="mt-6 text-lg text-indigo-700">
          &quot;{keyword}&quot;에 맞는 글이 없어요
        </p>
      )}
      <ul className="mt-6 space-y-3">
        {list.map((p) => (
          <li key={p.id} className="rounded-xl border border-indigo-200 p-4">
            <Link href={`/posts/${p.id}`} className="text-xl font-bold">
              {p.title}
            </Link>
            <p className="mt-1 text-indigo-700">
              {p.topic} · {p.place} · {p.joined}/{p.capacity}명
              {p.closed && " · 마감"}
            </p>
          </li>
        ))}
      </ul>
    </main>
  );
}
