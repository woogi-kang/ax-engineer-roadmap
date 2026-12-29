"use client";
// 전체 화면 "직접 해 보기"를 열고 닫는 곳이에요. 주소 끝의 #practice가 열려 있다는 뜻이라, 뒤로 가기로도 닫혀요.
const HASH = "#practice";
export const PRACTICE_EVENT = "practice-screen";

let pushed = false; // 이 페이지에서 열면서 방문 기록을 하나 쌓았나요

const notify = (id?: string) => dispatchEvent(new CustomEvent(PRACTICE_EVENT, { detail: id }));
export const practiceOpened = () => location.hash === HASH;
/** 뒤로 가기로 닫혔거나 다른 화면으로 갔을 때, 쌓아 둔 기록을 잊어요. */
export const forgetPractice = () => { pushed = false; };

/** 실습 화면을 열어요. id는 practice.json의 칸 이름이고, 없으면 보던 문제나 그 강의의 첫 문제예요. */
export function openPractice(id?: string) {
  if (!practiceOpened()) {
    history.pushState(null, "", HASH);
    pushed = true;
  }
  notify(id);
}

/** 읽던 강의로 돌아가요. stay면 방문 기록을 되돌리지 않고 주소만 고쳐요(곧바로 다른 탭으로 옮겨 갈 때). */
export function closePractice(stay = false) {
  if (pushed && !stay) {
    pushed = false;
    history.back();
    return;
  }
  pushed = false;
  history.replaceState(null, "", location.pathname + location.search);
  notify();
}
