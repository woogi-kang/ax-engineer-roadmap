import type { Metadata } from "next";
import Image from "next/image";
import Link from "next/link";
import { notFound } from "next/navigation";
import CloseButton from "@/components/CloseButton";
import JoinButton from "@/components/JoinButton";
import { getPosts } from "@/data/posts";
import { createClient } from "@/lib/supabase/server";

type Props = {
  params: Promise<{ id: string }>;
};

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { id } = await params;
  const posts = await getPosts();
  const post = posts.find((p) => p.id === id);

  if (!post) {
    return { title: "없는 글" };
  }

  return {
    title: post.title,
    description: `${post.topic} 스터디 · ${post.place} · ${post.capacity}명`,
  };
}

export default async function PostPage({ params }: Props) {
  const { id } = await params;
  const posts = await getPosts();
  const post = posts.find((p) => p.id === id);

  if (!post) {
    notFound();
  }

  // 지금 로그인한 사람이 이 글을 썼는지 봐요
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const isMine = !!data?.claims?.sub && data.claims.sub === post.userId;

  return (
    <main className="p-10">
      {post.image && (
        <Image
          src={post.image}
          alt={post.title}
          width={640}
          height={360}
          className="mb-6 rounded-xl"
        />
      )}
      <p className="text-indigo-700">
        {post.topic} · {post.place} · {post.createdAt}
      </p>
      <h1 className="mt-2 text-4xl font-bold text-indigo-900">{post.title}</h1>
      <p className="mt-6 max-w-xl text-lg">{post.body}</p>
      <div className="mt-6">
        <JoinButton
          capacity={post.capacity}
          joined={post.joined}
          closed={post.closed}
        />
      </div>
      {isMine && (
        <div className="mt-6 flex items-center gap-3">
          <span className="text-gray-600">글쓴이 메뉴</span>
          <CloseButton id={post.id} closed={post.closed} />
        </div>
      )}
      <Link href="/" className="mt-8 inline-block text-indigo-700 underline">
        ← 모집 글 목록
      </Link>
    </main>
  );
}
