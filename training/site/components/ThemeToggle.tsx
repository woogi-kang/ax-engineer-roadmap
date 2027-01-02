"use client";
import { useEffect, useState } from "react";
import { Sun, SunMoon } from "lucide-react";

/** 밝은 화면과 어두운 화면을 바꿔요. 바닥글, 휴대폰 메뉴, 강의 띠에 있어요. 메뉴에서는 켜고 끄는 단추(knob)로, 강의 띠에서는 그림만(icon) 보여요. 처음에는 밝은 화면이고, 고른 것은 이 브라우저에 남겨요. */
export default function ThemeToggle({ knob = false, icon = false }: { knob?: boolean; icon?: boolean }) {
  const [dark, setDark] = useState(false);
  useEffect(() => {
    // 바닥글과 메뉴에서 바꾼 값이 서로 맞게, 화면에 적힌 값을 따라가요.
    const root = document.documentElement;
    const sync = () => setDark(root.dataset.theme === "dark");
    sync();
    const watch = new MutationObserver(sync);
    watch.observe(root, { attributeFilter: ["data-theme"] });
    return () => watch.disconnect();
  }, []);
  const toggle = () => {
    const next = dark ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    try {
      localStorage.setItem("theme", next);
    } catch {}
  };
  if (knob)
    return (
      <button className="th-tg" type="button" role="switch" aria-checked={dark} onClick={toggle}>
        <SunMoon aria-hidden="true" />
        <span>어두운 화면</span>
        <i aria-hidden="true" />
      </button>
    );
  const label = dark ? "밝은 화면으로 바꾸기" : "어두운 화면으로 바꾸기";
  return (
    <button className={icon ? undefined : "th-tg"} type="button" onClick={toggle} aria-label={label} title={icon ? label : undefined}>
      {dark ? <Sun aria-hidden="true" /> : <SunMoon aria-hidden="true" />}
      {!icon && (dark ? "밝은 화면" : "어두운 화면")}
    </button>
  );
}
