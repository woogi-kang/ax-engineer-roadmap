import "server-only";
import { cacheLife, cacheTag } from "next/cache";
import { pool } from "@/lib/db";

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
  userId: string | null; // 글쓴이. 옮겨 온 옛 글은 null이에요
  image: string | null; // 대표 사진 주소. 사진이 없으면 null이에요
};

// DB의 열 이름은 created_at, user_id, 앱의 이름은 createdAt, userId예요.
type PostRow = {
  id: string;
  title: string;
  topic: string;
  place: string;
  capacity: number;
  joined: number;
  closed: boolean;
  body: string;
  created_at: Date;
  user_id: string | null;
  image: string | null;
};

const COLUMNS =
  "id, title, topic, place, capacity, joined, closed, body, created_at, user_id, image";

function toPost(row: PostRow): Post {
  return {
    id: row.id,
    title: row.title,
    topic: row.topic,
    place: row.place,
    capacity: row.capacity,
    joined: row.joined,
    closed: row.closed,
    body: row.body,
    createdAt: row.created_at.toLocaleDateString("sv-SE", {
      timeZone: "Asia/Seoul",
    }),
    userId: row.user_id,
    image: row.image,
  };
}

export async function getPosts(): Promise<Post[]> {
  "use cache";
  cacheLife("hours");
  cacheTag("posts");
  console.log("DB에서 글을 읽어요");
  const { rows } = await pool.query<PostRow>(
    `select ${COLUMNS} from posts order by created_at desc`,
  );
  return rows.map(toPost);
}

// userId는 폼이 아니라 로그인 토큰(getClaims의 sub)에서 꺼낸 값만 넘겨요.
export async function addPost(
  title: string,
  topic: string,
  place: string,
  capacity: number,
  body: string,
  userId: string,
  image: string | null = null,
): Promise<Post> {
  const id = `p${Date.now()}`;
  const { rows } = await pool.query<PostRow>(
    `insert into posts (id, title, topic, place, capacity, body, user_id, image)
     values ($1, $2, $3, $4, $5, $6, $7, $8)
     returning ${COLUMNS}`,
    [id, title, topic, place, capacity, body, userId, image],
  );
  return toPost(rows[0]);
}

// 글쓴이가 맞을 때만 바꿔요. 남의 글이면 바뀐 줄이 없어요.
export async function togglePostClosed(
  id: string,
  userId: string,
): Promise<Post> {
  const { rows } = await pool.query<PostRow>(
    `update posts set closed = not closed
     where id = $1 and user_id = $2
     returning ${COLUMNS}`,
    [id, userId],
  );
  if (rows.length === 0) {
    throw new Error(`내 글이 아니거나 없는 글이에요: ${id}`);
  }
  return toPost(rows[0]);
}
