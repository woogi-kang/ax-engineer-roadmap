import { LOGOS, logoSrc, type LogoKey } from "@/lib/logos";
import styles from "./TechnologyMark.module.css";

/** 과목 선택, 강의 목록, 교안 머리에서 같은 로고를 써요. */
export default function TechnologyMark({ tools, decorative = false }: { tools: LogoKey[]; decorative?: boolean }) {
  const names = tools.map((key) => LOGOS[key].title).join(" · ");
  return (
    <span className={styles.mark} title={names} aria-hidden={decorative || undefined}>
      {tools.map((key) => (
        <img key={key} data-tool={key} src={logoSrc(key)} alt={decorative ? "" : LOGOS[key].title} width={32} height={32} />
      ))}
    </span>
  );
}
