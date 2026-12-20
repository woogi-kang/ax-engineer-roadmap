"use server";

import { updateTag } from "next/cache";
import { redirect } from "next/navigation";
import { z } from "zod";
import { addPost, togglePostClosed } from "@/data/posts";
import { createClient } from "@/lib/supabase/server";

const PostSchema = z.object({
  title: z
    .string()
    .trim()
    .min(1, "제목을 적어 주세요")
    .max(40, "제목은 40자까지 적을 수 있어요"),
  topic: z.string().trim().min(1, "주제를 적어 주세요"),
  place: z.string().trim().min(1, "모일 곳을 적어 주세요"),
  capacity: z.coerce
    .number({ error: "인원은 숫자로 적어 주세요" })
    .int("인원은 정수로 적어 주세요")
    .min(2, "인원은 2명 이상이어야 해요")
    .max(20, "인원은 20명까지 받을 수 있어요"),
  body: z.string().trim().min(10, "소개는 10자 이상 적어 주세요"),
});

export type PostFormState = {
  message: string;
  errors?: {
    title?: string[];
    topic?: string[];
    place?: string[];
    capacity?: string[];
    body?: string[];
  };
  values?: {
    title: string;
    topic: string;
    place: string;
    capacity: string;
    body: string;
  };
};

export async function createPost(
  prevState: PostFormState,
  formData: FormData,
): Promise<PostFormState> {
  const values = {
    title: String(formData.get("title") ?? ""),
    topic: String(formData.get("topic") ?? ""),
    place: String(formData.get("place") ?? ""),
    capacity: String(formData.get("capacity") ?? ""),
    body: String(formData.get("body") ?? ""),
  };
  const result = PostSchema.safeParse(values);

  if (!result.success) {
    return {
      message: "입력한 내용을 확인해 주세요",
      errors: z.flattenError(result.error).fieldErrors,
      values,
    };
  }

  // 글쓴이는 폼이 아니라 로그인 토큰에서 꺼내요
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    return { message: "로그인하고 글을 써 주세요", values };
  }

  // 사진은 골랐을 때만 올려요. 파일 이름은 코드가 정해요(올린 시각 + 원래 확장자).
  let image: string | null = null;
  const photo = formData.get("photo");
  if (photo instanceof File && photo.size > 0) {
    const ext = photo.name.split(".").pop();
    const path = `${Date.now()}.${ext}`;
    const { error } = await supabase.storage
      .from("post-images")
      .upload(path, photo);
    if (error) {
      return { message: `사진을 못 올렸어요: ${error.message}`, values };
    }
    image = supabase.storage.from("post-images").getPublicUrl(path).data
      .publicUrl;
  }

  const { title, topic, place, capacity, body } = result.data;
  const post = await addPost(title, topic, place, capacity, body, userId, image);
  updateTag("posts");
  redirect(`/posts/${post.id}`);
}

export async function toggleClosed(id: string) {
  const supabase = await createClient();
  const { data } = await supabase.auth.getClaims();
  const userId = data?.claims?.sub;
  if (!userId) {
    throw new Error("로그인하고 마감해 주세요");
  }
  await togglePostClosed(id, userId);
  updateTag("posts");
}
