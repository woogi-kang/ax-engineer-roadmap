"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { FOOTER_PATH, menuOf } from "@/lib/site";

/** 바닥글의 배우는 순서. 지금 보는 화면이 들어 있는 역을 파랗게 채워요. */
export default function FooterPath() {
  const path = usePathname();
  const here = path.startsWith("/start") ? "start" : menuOf(path);
  return (
    <nav aria-labelledby="ft-path">
      <b id="ft-path">배우는 순서</b>
      <ol className="ft-path">
        {FOOTER_PATH.map(([key, title, href]) => (
          <li key={key} className={key === here ? "on" : undefined}>
            <Link href={href} aria-current={key === here ? "true" : undefined}>{title}</Link>
          </li>
        ))}
      </ol>
    </nav>
  );
}
