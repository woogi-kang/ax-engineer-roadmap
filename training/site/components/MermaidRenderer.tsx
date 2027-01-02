"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import "./mermaid.css";

/** 도해의 색은 사이트 색(app/tokens.css)을 그대로 써요. 어두운 화면에서는 읽는 값이 저절로 바뀌어요. */
function themeVariables() {
  const css = getComputedStyle(document.documentElement);
  const v = (name: string) => css.getPropertyValue(name).trim();
  const box = v("--surface-subtle"), edge = v("--node"), ink = v("--ink"), arrow = v("--mute"), bg = v("--bg");
  return {
    darkMode: document.documentElement.dataset.theme === "dark",
    fontSize: "15px",
    background: bg,
    textColor: ink,
    lineColor: arrow,
    primaryColor: box,
    primaryTextColor: ink,
    primaryBorderColor: edge,
    secondaryColor: box,
    secondaryTextColor: ink,
    secondaryBorderColor: edge,
    tertiaryColor: bg,
    tertiaryTextColor: ink,
    tertiaryBorderColor: edge,
    mainBkg: box,
    nodeBorder: edge,
    clusterBkg: bg,
    clusterBorder: v("--line2"),
    titleColor: v("--sub"),
    edgeLabelBackground: bg,
    actorBkg: box,
    actorBorder: edge,
    actorTextColor: ink,
    actorLineColor: edge,
    signalColor: arrow,
    signalTextColor: ink,
    labelBoxBkgColor: box,
    labelBoxBorderColor: edge,
    labelTextColor: ink,
    loopTextColor: v("--sub"),
    noteBkgColor: v("--ac-s"),
    noteBorderColor: v("--ac-line"),
    noteTextColor: ink,
  };
}

/** 가로 도해를 세로로 바꾼 원본. 바꿀 것이 없으면 그대로예요. 휴대폰처럼 좁은 칸에서만 써요. */
function upright(source: string) {
  return source.replace(/^(\s*(?:flowchart|graph)\s+)(?:LR|RL)\b/, "$1TB").replace(/^(\s*direction\s+)(?:LR|RL)\b/gm, "$1TB");
}

/** 화면에 있는 Mermaid 도해를 그려요. 어느 화면에 도해가 들어와도 빠지지 않게 app/layout.tsx에서 한 번만 불러요. */
export default function MermaidRenderer() {
  const dep = usePathname();
  useEffect(() => {
    let cancelled = false;

    async function renderAll() {
      const nodes = Array.from(
        document.querySelectorAll<HTMLElement>("figure.ax-mermaid[data-mermaid]")
      );
      if (!nodes.length) return;

      const { default: mermaid } = await import("mermaid");
      if (cancelled) return;

      // 글꼴이 늦게 오면 칸이 글자보다 좁게 그려져요
      await document.fonts?.ready;
      if (cancelled) return;

      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: "base",
        fontFamily: "'Pretendard Variable', Pretendard, 'Apple SD Gothic Neo', 'Malgun Gothic', system-ui, sans-serif",
        fontSize: 15,
        flowchart: { htmlLabels: true, curve: "linear", padding: 14, nodeSpacing: 32, rankSpacing: 48, wrappingWidth: 280, subGraphTitleMargin: { top: 10, bottom: 6 } },
        sequence: { mirrorActors: false },
        state: { dividerMargin: 10 },
        themeVariables: themeVariables(),
      });

      for (let i = 0; i < nodes.length; i++) {
        const el = nodes[i];
        const source = el.dataset.mermaid?.trim();
        if (!source) continue;
        try {
          const id = `ax-mmd-${dep.replace(/[^a-z0-9]/gi, "")}-${i}-${Date.now()}`;
          let { svg } = await mermaid.render(id, source);
          if (cancelled) return;
          // 글자를 75%로 줄여도 칸을 넘는 가로 도해는 세로로 세워요. 접힌 칸은 폭이 0이라 화면 폭으로 어림해요
          const room = (el.clientWidth || window.innerWidth - 40) - 28;
          const wide = (drawing: string) => Number(/viewBox="[-\d.]+ [-\d.]+ ([\d.]+)/.exec(drawing)?.[1] ?? 0);
          if (wide(svg) * 0.75 > room && upright(source) !== source) {
            const stood = await mermaid.render(`${id}-v`, upright(source));
            if (cancelled) return;
            if (wide(stood.svg) < wide(svg)) svg = stood.svg;
          }
          el.innerHTML = svg;
          const drawn = el.querySelector("svg");
          drawn?.style.setProperty("--natural", `${Math.round(drawn.viewBox.baseVal.width)}px`);
          el.dataset.rendered = "true";
        } catch {
          // 그리지 못하면 적어 둔 글을 보여 줘요
          el.dataset.failed = "true";
        }
      }
    }

    renderAll();

    const observer = new MutationObserver(() => {
      renderAll();
    });
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ["data-theme", "class"],
    });

    return () => {
      cancelled = true;
      observer.disconnect();
    };
  }, [dep]);

  return null;
}
