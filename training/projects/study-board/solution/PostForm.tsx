"use client";

import { useActionState } from "react";
import { createPost, type PostFormState } from "@/app/actions";

const initialState: PostFormState = { message: "" };

export default function PostForm() {
  const [state, formAction, pending] = useActionState(createPost, initialState);

  return (
    <form action={formAction} className="mt-6 max-w-xl space-y-4">
      <div>
        <input
          name="title"
          placeholder="제목"
          defaultValue={state.values?.title}
          className="w-full rounded-lg border border-indigo-300 bg-white px-4 py-2"
        />
        {state.errors?.title && (
          <p className="mt-1 text-sm text-red-700">{state.errors.title[0]}</p>
        )}
      </div>
      <div className="flex gap-3">
        <div className="flex-1">
          <input
            name="topic"
            placeholder="주제 (예: 파이썬)"
            defaultValue={state.values?.topic}
            className="w-full rounded-lg border border-indigo-300 bg-white px-4 py-2"
          />
          {state.errors?.topic && (
            <p className="mt-1 text-sm text-red-700">{state.errors.topic[0]}</p>
          )}
        </div>
        <div className="flex-1">
          <input
            name="place"
            placeholder="모일 곳 (예: 온라인)"
            defaultValue={state.values?.place}
            className="w-full rounded-lg border border-indigo-300 bg-white px-4 py-2"
          />
          {state.errors?.place && (
            <p className="mt-1 text-sm text-red-700">{state.errors.place[0]}</p>
          )}
        </div>
        <div className="w-28">
          <input
            name="capacity"
            placeholder="인원"
            defaultValue={state.values?.capacity}
            className="w-full rounded-lg border border-indigo-300 bg-white px-4 py-2"
          />
          {state.errors?.capacity && (
            <p className="mt-1 text-sm text-red-700">
              {state.errors.capacity[0]}
            </p>
          )}
        </div>
      </div>
      <div>
        <textarea
          name="body"
          placeholder="어떤 스터디인지 소개해 주세요"
          rows={5}
          defaultValue={state.values?.body}
          className="w-full rounded-lg border border-indigo-300 bg-white px-4 py-2"
        />
        {state.errors?.body && (
          <p className="mt-1 text-sm text-red-700">{state.errors.body[0]}</p>
        )}
      </div>
      <button
        disabled={pending}
        className="rounded-lg bg-indigo-700 px-4 py-2 font-bold text-white disabled:bg-gray-400"
      >
        {pending ? "올리는 중..." : "글 올리기"}
      </button>
      {state.message && (
        <p aria-live="polite" className="text-red-700">
          {state.message}
        </p>
      )}
    </form>
  );
}
