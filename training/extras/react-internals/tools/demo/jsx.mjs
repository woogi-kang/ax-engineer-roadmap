import { transformWithOxc } from "vite";
import fs from "fs";
const src = fs.readFileSync("price.jsx", "utf8");
const r = await transformWithOxc(src, "price.jsx", { jsx: { runtime: "automatic", development: false } });
fs.writeFileSync("price.out.cjs", r.code);
