import { createHmac } from "node:crypto";

function show(key, body) {
  const signature = createHmac("sha256", key).update(body).digest("base64url");
  console.log(key, body, signature);
}

show("cafe-key", "a");
show("cafe-key", "a");
show("cafe-key", "b");
show("other-key", "a");
