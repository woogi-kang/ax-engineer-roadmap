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
  const page = pathname.match(/^\/extras\/([^/]+)\/?$/);
  if (page && MOVED_EXTRAS[page[1]]) return `/chapters/${MOVED_EXTRAS[page[1]]}/`;
  const deck = pathname.match(/^\/decks\/extras\/([^/]+)\/(.*)$/);
  if (deck && MOVED_EXTRAS[deck[1]]) return `/decks/${MOVED_EXTRAS[deck[1]]}/${deck[2]}`;
  return null;
}

export async function onRequest(context) {
  const url = new URL(context.request.url);
  const moved = movedLocation(url.pathname);
  if (moved) return Response.redirect(new URL(moved + url.search, url.origin).toString(), 301);

  const response = await context.next();
  const hostname = new URL(context.request.url).hostname.toLowerCase();

  if (hostname === "axroadmap.com" || hostname === "www.axroadmap.com") {
    return response;
  }

  const nextResponse = new Response(response.body, response);
  nextResponse.headers.set("X-Robots-Tag", "noindex, nofollow");
  nextResponse.headers.set("X-Environment", "staging");
  return nextResponse;
}
