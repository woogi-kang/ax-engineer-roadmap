// AX 교안의 명령 칸 바로 뒤에 결과 칸이 오면 한 칸으로 붙여요. 위는 치는 명령, 아래는 "나오는 글"이에요.
import type { Element, ElementContent, Root } from "hast";

const has = (n: unknown, ...names: string[]): boolean => {
  const cls = ((n as Element)?.properties?.className as string[] | undefined) ?? [];
  return (n as Element)?.type === "element" && names.every((x) => cls.includes(x));
};

export function rehypeCmdOut() {
  return (tree: Root) => {
    const walk = (parent: Root | Element) => {
      const kids = parent.children as ElementContent[];
      for (let i = 0; i < kids.length; i++) {
        const cmd = kids[i];
        if (cmd.type !== "element") continue;
        if (!has(cmd, "cb", "cb-shell")) {
          if (!has(cmd, "cb")) walk(cmd);
          continue;
        }
        let j = i + 1;
        while (kids[j]?.type === "text" && !(kids[j] as { value: string }).value.trim()) j++;
        const out = kids[j];
        if (out?.type !== "element" || !has(out, "cb") || !(has(out, "out") || has(out, "term")) || has(out, "fig")) continue;
        const pre = out.children.find((c) => c.type === "element" && c.tagName === "pre");
        if (!pre) continue;
        cmd.children.push({ type: "element", tagName: "div", properties: { className: ["cb-res"] }, children: [
          { type: "element", tagName: "span", properties: {}, children: [{ type: "text", value: "나오는 글" }] },
          pre,
        ] });
        kids.splice(i + 1, j - i);
      }
    };
    walk(tree);
  };
}
