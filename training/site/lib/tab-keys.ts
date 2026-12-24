import type { KeyboardEvent } from "react";

/** 탭 줄에서 좌우 화살표, Home, End로 옆 탭에 옮겨 가요. role="tab"인 버튼만 돌아요. */
export function tabKeys(e: KeyboardEvent<HTMLElement>) {
  const list = [...e.currentTarget.querySelectorAll<HTMLElement>('[role="tab"]')];
  const i = list.indexOf(document.activeElement as HTMLElement);
  if (i < 0) return;
  const to = { ArrowRight: (i + 1) % list.length, ArrowLeft: (i - 1 + list.length) % list.length, Home: 0, End: list.length - 1 }[e.key];
  if (to === undefined) return;
  e.preventDefault();
  list[to].focus();
  list[to].click();
}
