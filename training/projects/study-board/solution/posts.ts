import { readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { cacheLife, cacheTag } from "next/cache";

export type Post = {
  id: string;
  title: string;
  topic: string;
  place: string;
  capacity: number;
  joined: number;
  closed: boolean;
  body: string;
  createdAt: string;
};

const FILE = path.join(process.cwd(), "data", "posts.json");

async function readPosts(): Promise<Post[]> {
  const text = await readFile(FILE, "utf8");
  return JSON.parse(text);
}

export async function getPosts(): Promise<Post[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("posts");
  console.log("posts.json에서 글을 읽어요");
  return readPosts();
}

export async function addPost(
  title: string,
  topic: string,
  place: string,
  capacity: number,
  body: string,
): Promise<Post> {
  const posts = await readPosts();
  const post = {
    id: `p${posts.length + 1}`,
    title,
    topic,
    place,
    capacity,
    joined: 0,
    closed: false,
    body,
    createdAt: new Date().toLocaleDateString("sv-SE", {
      timeZone: "Asia/Seoul",
    }),
  };
  await writeFile(FILE, JSON.stringify([post, ...posts], null, 2));
  return post;
}

export async function togglePostClosed(id: string): Promise<Post> {
  const posts = await readPosts();
  const post = posts.find((p) => p.id === id);
  if (!post) {
    throw new Error(`없는 글이에요: ${id}`);
  }
  post.closed = !post.closed;
  await writeFile(FILE, JSON.stringify(posts, null, 2));
  return post;
}
