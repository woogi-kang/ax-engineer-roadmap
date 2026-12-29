// 블로그 목록과 글 화면이 같이 쓰는 조각이에요. 서버에서 그려요.
import { BookOpen, ChevronRight, Rss } from "lucide-react";
import { Ic, Logo } from "@/components/ui";
import { BLOG_FEED, CATEGORIES, GUIDE_URL, KIND_IC, PROPOSE_URL, coverSrc, postIcon, postLogo, shortDate, type BlogPost } from "@/lib/blog";

/** 분류와 날짜 */
export function KindDate({ p }: { p: BlogPost }) {
  return (
    <span className="bl-kd">
      <b>{p.category}</b>
      <time dateTime={p.date}>{shortDate(p.date)}</time>
    </span>
  );
}

/** 로고가 있으면 로고, 없으면 선 아이콘 하나 */
export function Mark({ p, size }: { p: BlogPost; size: number }) {
  const logo = postLogo(p);
  return logo ? <Logo k={logo} size={size} /> : <Ic n={postIcon(p)} />;
}

/** 목록 맨 위 글의 큰 그림. 그림이 없는 글은 로고나 아이콘을 크게 보여 줘요. */
export function Cover({ p }: { p: BlogPost }) {
  const src = coverSrc(p);
  return (
    <span className="bl-cover" aria-hidden="true">
      {p.cover === "kinds" ? (
        CATEGORIES.map((c) => <span className="bl-sheet" key={c}><Ic n={KIND_IC[c]} /><b>{c}</b><i /><i /></span>)
      ) : src ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={src} alt="" />
      ) : (
        <Mark p={p} size={96} />
      )}
    </span>
  );
}

/** 함께 쓰기. 글이 한 편일 때는 화면 폭을 다 쓰는 한 줄로 놓아요. */
export function Together({ wide }: { wide?: boolean }) {
  return (
    <section className={wide ? "bl-join is-wide" : "bl-join"} aria-labelledby="join">
      <div>
        <h2 id="join">함께 쓰기</h2>
        <p>다뤘으면 하는 주제를 알려 주세요.</p>
      </div>
      <a className="btn pri" href={PROPOSE_URL} target="_blank" rel="noopener noreferrer">글감 제안하기</a>
      <ul>
        <li><a href={GUIDE_URL} target="_blank" rel="noopener noreferrer"><BookOpen aria-hidden="true" />글 쓰는 법<ChevronRight aria-hidden="true" /></a></li>
        <li className="bl-feed"><a href={BLOG_FEED}><Rss aria-hidden="true" />새 글 받아 보기<ChevronRight aria-hidden="true" /></a></li>
      </ul>
    </section>
  );
}
