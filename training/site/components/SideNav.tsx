import { navData } from "@/lib/nav";
import { Logo } from "./ui";
import NavLink from "./NavLink";
import NavGroup from "./NavGroup";
import NavFold from "./NavFold";

/** 왼쪽 전체 목차. 좁은 화면에서는 머리글의 목차 버튼으로 열어요. */
export default function SideNav() {
  const d = navData();
  return (
    <nav className="side" id="side" aria-label="전체 목차">
      <h4>시작</h4>
      <NavLink href="/start/">
        처음 오셨나요
      </NavLink>
      <NavLink href="/glossary/">
        용어 사전
      </NavLink>

      <h4>AX 실무</h4>
      <NavLink href="/ax/" exact={false}>
        AX 엔지니어링
      </NavLink>
      <NavLink href="/tips/" exact={false}>
        실전 심화
      </NavLink>

      <h4>로드맵</h4>
      <NavLink href="/roadmap/">
        전체 단계
      </NavLink>
      {d.roadmap.map((s) => (
        <div key={s.no}>
          <NavLink href={`/roadmap/#stage-${s.no}`} exact>
            {s.title}
          </NavLink>
          {s.no < 5 && (
            <NavGroup hrefs={s.topics.map((t) => t.href)}>
              {s.topics.map((t) => (
                <NavLink key={t.href} href={t.href}>
                  {t.t}
                </NavLink>
              ))}
            </NavGroup>
          )}
        </div>
      ))}

      <h4>개발 기초</h4>
      <NavLink href="/lectures/">
        전체 강의
      </NavLink>
      {d.lectures.map((s) => (
        <div key={s.no}>
        {s.areaStart && <p className="nav-area">{s.area}</p>}
        <NavFold
          id={`lec-${s.no}`}
          href={s.chapters[0].href}
          head={
            <>
              <Logo k={s.logo} size={18} />
              {s.title}
            </>
          }
          hrefs={[...s.chapters.map((c) => c.href), ...(s.project ? [s.project.href] : [])]}
          count={s.chapters.length}
        >
          {s.chapters.map((c) => (
            <NavLink key={c.href} href={c.href}>
              <span className="n" title={c.label}>{c.seq}</span>
              {c.t}
            </NavLink>
          ))}
          {s.project && (
            <NavLink href={s.project.href}>
              <span className="n" title="미니 프로젝트">✦</span>
              미니 프로젝트
            </NavLink>
          )}
        </NavFold>
        </div>
      ))}

      <h4>사례·자료</h4>
      <NavLink href="/cases/">사례·자료 둘러보기</NavLink>
      {d.library.map((l) => (
        <NavLink key={l.key} href={l.href} exact={l.key === "cases"}>
          {l.title}
        </NavLink>
      ))}

      <h4>그 밖</h4>
      <NavLink href="/library/jobs/">채용 현황</NavLink>
      <NavLink href="/updates/" exact={false}>
        소식
      </NavLink>
      <NavLink href="/legal/">
        이 사이트에 대해
      </NavLink>
    </nav>
  );
}
