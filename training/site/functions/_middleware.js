// 운영 도메인(axroadmap.com) 외의 프리뷰/스테이징 환경(dev.axroadmap.com, *.pages.dev)은
// 검색 엔진 중복 색인을 막기 위해 모든 응답에 X-Robots-Tag: noindex, nofollow를 붙인다.
// 번외에 있던 협업 교안 8개는 도구와 협업의 121~128강으로 옮겼어요. 옛 주소로 오면 새 주소로 보내요.
const MOVED_EXTRAS = {
  "team-repo-setup": "121-team-repo-setup",
  "pr-review": "122-pr-review",
  "issue-planning": "123-issue-planning",
  "after-pull": "124-after-pull",
  "secrets-sharing": "125-secrets-sharing",
  "undo-after-push": "126-undo-after-push",
  "history-search": "127-history-search",
  "mixed-os-team": "128-mixed-os-team",
};

function movedLocation(pathname) {
  // 에이전트 심화 목록은 /tips/로 합쳤어요
  if (/^\/tips\/harness\/?$/.test(pathname)) return "/tips/#harness";
  const page = pathname.match(/^\/extras\/([^/]+)\/?$/);
  if (page && MOVED_EXTRAS[page[1]]) return `/chapters/${MOVED_EXTRAS[page[1]]}/`;
  const deck = pathname.match(/^\/decks\/extras\/([^/]+)\/(.*)$/);
  if (deck && MOVED_EXTRAS[deck[1]]) return `/decks/${MOVED_EXTRAS[deck[1]]}/${deck[2]}`;
  return null;
}

/** 옮긴 주소에 원래 검색어(?…)를 그대로 붙여요. # 뒤에 붙지 않게 URL로 다뤄요. */
function movedUrl(location, from) {
  const to = new URL(location, from.origin);
  to.search = from.search;
  return to;
}

export async function onRequest(context) {
  const url = new URL(context.request.url);
  // www로 들어와도 같은 화면이 열려서 주소가 둘로 나뉘어요. 대표 주소 하나로 모아요.
  if (url.hostname.toLowerCase() === "www.axroadmap.com") {
    const target = new URL(url);
    target.hostname = "axroadmap.com";
    const movedPath = movedLocation(url.pathname);
    return Response.redirect(movedPath ? movedUrl(movedPath, target).toString() : target.toString(), 301);
  }
  const moved = movedLocation(url.pathname);
  if (moved) return Response.redirect(movedUrl(moved, url).toString(), 301);

  const response = await context.next();
  const hostname = new URL(context.request.url).hostname.toLowerCase();

  if (hostname === "axroadmap.com") {
    return response;
  }

  const nextResponse = new Response(response.body, response);
  nextResponse.headers.set("X-Robots-Tag", "noindex, nofollow");
  nextResponse.headers.set("X-Environment", "staging");
  return nextResponse;
}
