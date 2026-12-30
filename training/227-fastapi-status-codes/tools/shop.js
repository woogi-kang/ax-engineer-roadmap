// Drives shop.html against the real server in jsdom (no browser) and prints what the page says after each step.
// Usage: BASE=http://localhost:8000 PG_CONTAINER=my-pg node shop.js 1   (1 = also stop the database at the end)
const { execFileSync } = require("child_process");
const { JSDOM } = require("jsdom");
const BASE = process.env.BASE, PG = process.env.PG_CONTAINER;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const html = await (await fetch(BASE + "/shop")).text();
  const seen = [];
  const last = {};
  const dom = new JSDOM(html, {
    url: BASE + "/shop", runScripts: "dangerously",
    beforeParse(w) {
      w.fetch = async (url, opt = {}) => {
        const o = { ...opt };
        if (o.body && typeof o.body !== "string") { o.body = o.body.toString(); o.headers = { "Content-Type": "application/x-www-form-urlencoded" }; }
        const res = await fetch(new URL(url, BASE), o);
        if (o.method === "POST") last.status = res.status;
        return res;
      };
    },
  });
  const { window } = dom, doc = window.document, $ = (q) => doc.querySelector(q);
  const state = $("#state");
  new window.MutationObserver(() => seen.push(state.textContent)).observe(state, { childList: true });
  const submit = async (form, ms = 700) => { seen.length = 0; last.status = null; form.dispatchEvent(new window.Event("submit", { cancelable: true })); await sleep(ms); };
  const report = (step) => console.log(JSON.stringify({ step, status: last.status, says: [...seen], product: [...doc.querySelectorAll("#product option")].map((o) => o.textContent + (o.disabled ? " [못 골라요]" : "")), login: !$("#login").hidden, order: !$("#order").hidden, button: !$("#send").disabled }));
  $("[name=password]").value = "shop-pass-1";
  await submit($("#login")); report("login");
  $("#product").value = "1"; await submit($("#order")); report("ok");
  const form = new URLSearchParams({ username: "boss", password: "shop-pass-1" });
  const boss = (await (await fetch(BASE + "/token", { method: "POST", body: form })).json()).access_token;
  await fetch(BASE + "/products/3", { method: "PUT", headers: { Authorization: "Bearer " + boss, "Content-Type": "application/json" }, body: JSON.stringify({ name: "필통", price: 5500, soldOut: true }) });
  $("#product").value = "3"; await submit($("#order")); report("sold_out");
  $("#product").value = "1"; $("#qty").value = "0"; await submit($("#order")); report("qty");
  $("#qty").value = "1";
  if (process.argv[2]) { execFileSync("docker", ["stop", PG]); await submit($("#order"), 17500); report("db_off"); execFileSync("docker", ["start", PG]); await sleep(4000); }
  window.eval('token = "old"'); await submit($("#order")); report("old_token");
  dom.window.close();
})();
