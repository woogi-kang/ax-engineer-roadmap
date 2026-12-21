const menus = ["아메리카노", "라떼", "모카", "녹차"];
const app = document.querySelector("#app");
let keyword = "";

function render() {
  const shown = menus.filter((m) => m.includes(keyword));
  app.innerHTML = `
    <input id="q" placeholder="메뉴 이름" value="${keyword}" />
    <ul>${shown.map((m) => `<li>${m}</li>`).join("")}</ul>
  `;
  document.querySelector("#q").addEventListener("input", (e) => {
    keyword = e.target.value;
    render();
  });
}

render();
