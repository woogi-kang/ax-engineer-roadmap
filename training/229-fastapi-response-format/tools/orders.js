// Drives orders.html against the real server in jsdom (no browser) and prints what the page says after each step.
// Usage: BASE=http://localhost:8000 node orders.js
const { JSDOM } = require("jsdom");
const BASE = process.env.BASE;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const html = await (await fetch(BASE + "/my-orders")).text();
  const asked = [];
  const dom = new JSDOM(html, {
    url: BASE + "/my-orders", runScripts: "dangerously",
    beforeParse(w) {
      w.fetch = async (url, opt = {}) => {
        const o = { ...opt };
        if (o.body && typeof o.body !== "string") { o.body = o.body.toString(); o.headers = { "Content-Type": "application/x-www-form-urlencoded" }; }
        asked.push(`${o.method ?? "GET"} ${url}`);
        return fetch(new URL(url, BASE), o);
      };
    },
  });
  const { window } = dom, $ = (q) => window.document.querySelector(q);
  const report = (step) => console.log(JSON.stringify({ step, asked: asked.splice(0), state: $("#state").textContent, lines: $("#list").children.length, last: $("#list").lastElementChild?.textContent ?? null, more: !$("#more").hidden }));
  $("[name=password]").value = "shop-pass-1";
  $("#login").dispatchEvent(new window.Event("submit", { cancelable: true }));
  await sleep(900);
  report("login");
  if (!$("#more").hidden) { $("#more").click(); await sleep(500); report("more"); }
  dom.window.close();
})();
