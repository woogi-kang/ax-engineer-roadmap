// 운영 도메인(axroadmap.com) 외의 프리뷰/스테이징 환경(dev.axroadmap.com, *.pages.dev)은
// 검색 엔진 중복 색인을 막기 위해 모든 응답에 X-Robots-Tag: noindex, nofollow를 붙인다.
export async function onRequest(context) {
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
