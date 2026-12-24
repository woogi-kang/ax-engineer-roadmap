"use client";

import { useEffect } from "react";
import { usePathname } from "next/navigation";
import "./mermaid.css";

function isDarkMode(): boolean {
  if (typeof document === "undefined") return false;
  const attr = document.documentElement.dataset.theme;
  if (attr === "dark") return true;
  if (attr === "light") return false;
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ?? false;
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

      const dark = isDarkMode();
      mermaid.initialize({
        startOnLoad: false,
        securityLevel: "strict",
        theme: "base",
        fontFamily: "Pretendard, 'Noto Sans KR', system-ui, sans-serif",
        flowchart: { htmlLabels: true, curve: "basis", padding: 14, nodeSpacing: 36, rankSpacing: 44 },
        state: { dividerMargin: 10 },
        themeVariables: dark
          ? {
              darkMode: true,
              background: "#161b22",
              primaryColor: "#1f2937",
              primaryTextColor: "#f3f4f6",
              primaryBorderColor: "#60a5fa",
              secondaryColor: "#1e293b",
              secondaryTextColor: "#e5e7eb",
              secondaryBorderColor: "#475569",
              tertiaryColor: "#172554",
              tertiaryTextColor: "#dbeafe",
              lineColor: "#94a3b8",
              textColor: "#f3f4f6",
              mainBkg: "#1f2937",
              nodeBorder: "#60a5fa",
              clusterBkg: "#111827",
              clusterBorder: "#334155",
              edgeLabelBackground: "#0f172a",
              fontSize: "14px",
            }
          : {
              darkMode: false,
              background: "#ffffff",
              primaryColor: "#ffffff",
              primaryTextColor: "#0f172a",
              primaryBorderColor: "#111318",
              secondaryColor: "#f8fafc",
              secondaryTextColor: "#1e293b",
              secondaryBorderColor: "#94a3b8",
              tertiaryColor: "#ffffff",
              tertiaryTextColor: "#14532d",
              lineColor: "#475569",
              textColor: "#0f172a",
              mainBkg: "#ffffff",
              nodeBorder: "#111318",
              clusterBkg: "#f8fafc",
              clusterBorder: "#cbd5e1",
              edgeLabelBackground: "#ffffff",
              fontSize: "14px",
            },
      });

      for (let i = 0; i < nodes.length; i++) {
        const el = nodes[i];
        const source = el.dataset.mermaid?.trim();
        if (!source) continue;
        try {
          const id = `ax-mmd-${dep.replace(/[^a-z0-9]/gi, "")}-${i}-${Date.now()}`;
          const { svg } = await mermaid.render(id, source);
          if (cancelled) return;
          el.innerHTML = svg;
          const drawn = el.querySelector("svg");
          drawn?.style.setProperty("--natural", `${Math.round(drawn.viewBox.baseVal.width)}px`);
          el.dataset.rendered = "true";
        } catch {
          // Keep readable fallback text if Mermaid encounters an unexpected syntax issue.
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
