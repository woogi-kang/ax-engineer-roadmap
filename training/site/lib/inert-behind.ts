/** 창(dialog)이 열린 동안 뒤 화면을 잠가요. showModal()이 눌림과 초점은 막아 주지만,
 *  뒤 화면의 글이 접근성 트리에 남는 브라우저가 있어서 inert를 직접 달아요. 돌려준 함수를 부르면 풀려요. */
export function inertBehind(box: HTMLElement) {
  const locked: HTMLElement[] = [];
  for (let el: HTMLElement | null = box; el && el !== document.body; el = el.parentElement)
    for (const x of el.parentElement?.children ?? [])
      // 이미 잠긴 것(먼저 연 창이 잠갔거나 원래 inert인 것)은 그 쪽에서 풀게 두고, 이 위에 뜰 수 있는 다른 창은 잠그지 않아요
      if (x !== el && x instanceof HTMLElement && !x.inert && !/^(DIALOG|SCRIPT|STYLE)$/.test(x.tagName)) {
        x.inert = true;
        locked.push(x);
      }
  return () => locked.forEach((x) => { x.inert = false; });
}
