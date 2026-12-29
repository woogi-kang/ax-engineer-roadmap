"use client";
import { openPractice } from "./open";

/** 전체 화면 "직접 해 보기"를 여는 단추. cell을 적으면 그 문제로 바로 열어요. */
export default function PracticeOpen({ cell, children, ...rest }: { cell?: string } & Omit<React.ComponentProps<"button">, "type" | "onClick">) {
  return (
    <button type="button" {...rest} onClick={() => openPractice(cell)}>
      {children}
    </button>
  );
}
