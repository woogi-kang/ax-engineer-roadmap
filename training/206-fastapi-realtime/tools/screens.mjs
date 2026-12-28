// Opens kitchen.html and chat.html in jsdom (no browser) against a running server and prints what the pages show as JSON.
// Usage: NODE_JSDOM=<folder with node_modules/jsdom> node tools/screens.mjs http://127.0.0.1:8000
import { createRequire } from "module";
const { JSDOM } = createRequire(process.env.NODE_JSDOM + "/")("jsdom");
const base = process.argv[2];
const wait = (ms) => new Promise((done) => setTimeout(done, ms));

async function open(path) {
  const html = await (await fetch(base + path)).text();
  return new JSDOM(html, {
    url: base + path,
    runScripts: "dangerously",
    beforeParse(w) {
      w.fetch = (url, o) => {
        if (o?.body instanceof w.URLSearchParams) o = { ...o, body: new URLSearchParams(o.body.toString()) };
        return fetch(new URL(url, base), o);
      };
      w.TextDecoderStream = TextDecoderStream;
      w.WebSocket = WebSocket;
    },
  }).window;
}

async function login(w, name, room) {
  const form = w.document.querySelector("#login");
  form.elements.username.value = name;
  form.elements.password.value = "cafe-pass-1";
  if (room) form.elements.room.value = room;
  form.dispatchEvent(new w.Event("submit", { cancelable: true, bubbles: true }));
  await wait(1500);
}

const state = (w) => w.document.querySelector("#state").textContent;
const orders = (w) => [...w.document.querySelectorAll("#orders li span")].map((x) => x.textContent);
const said = (w) => [...w.document.querySelectorAll("#messages li")].map((x) => x.textContent);
const say = (w, text) => {
  const form = w.document.querySelector("#talk");
  form.elements.text.value = text;
  form.dispatchEvent(new w.Event("submit", { cancelable: true, bubbles: true }));
};
const order = (menuId, qty) =>
  fetch(base + "/orders", {
    method: "POST",
    headers: { Authorization: "Bearer " + process.env.TOKEN, "Content-Type": "application/json" },
    body: JSON.stringify({ menuId, qty }),
  });

const out = {};
const kitchen = await open("/kitchen");
out.before = state(kitchen);
await login(kitchen, "boss");
out.state = state(kitchen);
await order(1, 2);
await order(3, 1);
await wait(1800);
out.two = orders(kitchen);
kitchen.document.querySelector("#orders button").click();
await wait(600);
out.done = orders(kitchen);

const me = await (await fetch(base + "/users/me", { headers: { Authorization: "Bearer " + process.env.TOKEN } })).json();
const guest = await open("/chat");
await login(guest, "haneul");
const shop = await open("/chat");
await login(shop, "boss", String(me.id));
say(guest, "몇 시까지 해요?");
await wait(300);
say(shop, "<b>9시</b>까지요");
await wait(300);
out.guest = said(guest);
out.shop = said(shop);
out.bold = guest.document.querySelectorAll("#messages b").length;
const other = await open("/chat");
await login(other, "haneul", String(me.id + 1));
out.other = state(other);

await wait(9000); // the first stream has ended; the page has asked again
await order(4, 1);
await wait(2500);
out.again = orders(kitchen);
console.log(JSON.stringify(out));
process.exit(0);
