"use server";

import { updateTag } from "next/cache";
import { redirect } from "next/navigation";
import { z } from "zod";
import { addPost, togglePostClosed } from "@/data/posts";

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

  const { title, topic, place, capacity, body } = result.data;
  const post = await addPost(title, topic, place, capacity, body);
  updateTag("posts");
  redirect(`/posts/${post.id}`);
}

export async function toggleClosed(id: string) {
  await togglePostClosed(id);
  updateTag("posts");
}
