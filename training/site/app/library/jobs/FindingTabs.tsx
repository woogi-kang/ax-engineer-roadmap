"use client";
import { type ReactNode, useState } from "react";
import { tabKeys } from "@/lib/tab-keys";
import styles from "./findings.module.css";

/** 찾은 것을 하나씩 보여 주는 탭. 내용은 서버에서 모두 그려 두고 고른 것만 보여요. */
export default function FindingTabs({ items }: { items: { key: string; tab: string; body: ReactNode }[] }) {
  const [pick, setPick] = useState(items[0].key);
  return (
    <>
      <div className={`tabs ${styles.tabs}`} role="tablist" aria-label="공고에서 찾은 것 고르기" onKeyDown={tabKeys}>
        {items.map((x) => (
          <button
            key={x.key}
            type="button"
            role="tab"
            id={`finding-tab-${x.key}`}
            aria-controls={`finding-${x.key}`}
            aria-selected={x.key === pick}
            tabIndex={x.key === pick ? 0 : -1}
            onClick={(e) => {
              setPick(x.key);
              e.currentTarget.scrollIntoView({ block: "nearest", inline: "nearest" });
            }}
          >
            {x.tab}
          </button>
        ))}
      </div>
      {items.map((x) => (
        <div key={x.key} role="tabpanel" id={`finding-${x.key}`} aria-labelledby={`finding-tab-${x.key}`} hidden={x.key !== pick}>
          {x.body}
        </div>
      ))}
    </>
  );
}
