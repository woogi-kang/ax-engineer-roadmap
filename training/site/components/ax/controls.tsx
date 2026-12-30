"use client";
import { ChevronDown } from "lucide-react";
import s from "./lab.module.css";

/** 이름이 왼쪽, 고르는 칸이 오른쪽 */
export function Field<T extends string | number>({ label, value, options, onChange, wide }: {
  label: string; value: T; options: readonly (readonly [value: T, text: string])[]; onChange: (v: T) => void; wide?: boolean;
}) {
  return (
    <label className={wide ? `${s.field} ${s.wide}` : s.field}>
      <span>{label}</span>
      <span className={s.sel}>
        <select value={value} onChange={(e) => onChange(options[e.target.selectedIndex][0])}>
          {options.map(([v, text]) => <option key={v} value={v}>{text}</option>)}
        </select>
        <ChevronDown aria-hidden="true" />
      </span>
    </label>
  );
}

/** 켜고 끄는 줄 */
export function Switch({ label, on, onChange, disabled }: { label: React.ReactNode; on: boolean; onChange: (v: boolean) => void; disabled?: boolean }) {
  return (
    <label className={s.sw}>
      <span>{label}</span>
      <input type="checkbox" role="switch" checked={on} disabled={disabled} onChange={(e) => onChange(e.target.checked)} />
      <i aria-hidden="true" />
    </label>
  );
}

export { s as labStyles };
