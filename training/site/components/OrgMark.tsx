// 사례 조직의 로고예요. 로고 파일(assets/orgs/, 출처는 SOURCES.md)이 있을 때만 보여 줘요.
// 로고가 없으면 아무것도 그리지 않아요. 머리글자로 만든 가짜 로고는 쓰지 않아요(DESIGN.md 5절).
import { ORG_FULL, ORG_LOGO, ORG_NAME, ORG_WIDE } from "@/lib/library";

export default function OrgMark({ id, org, size = "sm" }: { id: string; org: string; size?: "sm" | "lg" }) {
  const f = ORG_LOGO[id];
  if (!f) return null;
  const name = ORG_NAME[f] ?? org.replace(/\s*\([^)]*\)\s*/g, "");
  return (
    <span className={`om om-${size}${ORG_WIDE.has(f) ? " om-wide" : ""}${ORG_FULL.has(f) ? " om-full" : ""}`} title={`${name} 로고`}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={`/img/orgs/${f}`} alt={`${name} 로고`} loading="lazy" decoding="async" />
    </span>
  );
}
