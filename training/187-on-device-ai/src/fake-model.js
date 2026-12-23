// 내장 모델이 없는 브라우저에서 화면 흐름을 보려고 만든 흉내예요. 진짜 모델이 아니라서 답은 늘 "배송"이에요.
// 개발자 도구의 콘솔에 전부 붙여 넣고 Enter를 친 다음, 화면의 버튼을 눌러요. 새로고침하면 사라져요.
window.fakeStatus = "available"; // "unavailable", "downloadable", "downloading", "available" 중 하나로 바꿔 봐요

window.LanguageModel = {
  async availability() {
    return window.fakeStatus;
  },
  async create(options = {}) {
    if (options.monitor) {
      const target = new EventTarget();
      options.monitor(target);
      for (const loaded of [0, 0.5, 1]) {
        target.dispatchEvent(Object.assign(new Event("downloadprogress"), { loaded }));
        await new Promise((resolve) => setTimeout(resolve, 500));
      }
      window.fakeStatus = "available";
    }
    return {
      async prompt() {
        return '{"label":"배송"}';
      },
      destroy() {},
    };
  },
};
