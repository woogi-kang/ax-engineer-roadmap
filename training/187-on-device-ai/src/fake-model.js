// 내장 모델이 없는 브라우저에서 화면이 바뀌는 순서를 확인하려고 만든 가짜 모델이에요. 어떤 문의에도 "배송"이라고 답해요.
// 개발자 도구의 콘솔에 모두 붙여 넣고 Enter를 누른 다음, 화면에서 분류하기를 눌러요. 새로고침하면 사라져요.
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
