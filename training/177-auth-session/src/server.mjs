import { readFileSync } from "node:fs";
import { createServer } from "node:http";
import { text } from "node:stream/consumers";
import { getUser, login, sessionCookie } from "./auth.mjs";

const orders = [
  { id: 1, userId: "a", menu: "라떼", price: 5000 },
  { id: 2, userId: "b", menu: "모카", price: 5500 },
  { id: 3, userId: "a", menu: "녹차", price: 4800 },
];

function send(res, status, data, headers = {}) {
  res.writeHead(status, { "Content-Type": "application/json; charset=utf-8", ...headers });
  res.end(JSON.stringify(data) + "\n");
}

const server = createServer(async (req, res) => {
  const path = req.url.split("?")[0];
  const route = `${req.method} ${path}`;

  if (route === "GET /") {
    res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
    return res.end(readFileSync("index.html"));
  }

  if (route === "POST /login") {
    const form = new URLSearchParams(await text(req));
    const id = form.get("user");
    if (!login(id, form.get("password"))) {
      return send(res, 401, { error: "아이디나 비밀번호가 맞지 않아요" });
    }
    return send(res, 303, { ok: true }, { "Set-Cookie": sessionCookie(id), Location: "/my-orders" });
  }

  if (route === "POST /logout") {
    return send(res, 303, { ok: true }, { "Set-Cookie": "session=; Path=/; Max-Age=0", Location: "/" });
  }

  const user = getUser(req);
  if (!user) return send(res, 401, { error: "로그인해 주세요" });

  if (route === "GET /my-orders") {
    return send(res, 200, orders.filter((o) => o.userId === user));
  }

  if (route.startsWith("GET /orders/")) {
    const id = Number(path.slice("/orders/".length));
    const order = orders.find((o) => o.id === id);
    if (!order || order.userId !== user) return send(res, 404, { error: "없는 주문이에요" });
    return send(res, 200, order);
  }

  if (route === "GET /orders") {
    if (user !== process.env.ADMIN_USER_ID) return send(res, 403, { error: "사장님만 할 수 있어요" });
    return send(res, 200, orders);
  }

  send(res, 404, { error: "없는 주소예요" });
});

server.listen(4100, "localhost", () => console.log("http://localhost:4100"));
