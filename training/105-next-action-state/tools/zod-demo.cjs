// zod-demo.cjs PART: run the 105 schema on sample form values. Run it from ~/next-cafe so zod is found there.
// PART: ok | bad | table | nocoerce | number | parse | pipe
const { z } = require(require.resolve("zod", { paths: [process.cwd()] }));
const MenuSchema = z.object({
  name: z.string().trim().min(1, "메뉴 이름을 적어 주세요"),
  price: z.coerce
    .number({ error: "가격은 숫자로 적어 주세요" })
    .int("가격은 원 단위 정수로 적어 주세요")
    .positive("가격은 0원보다 커야 해요"),
});
const part = process.argv[2];
if (part === "ok") {
  console.log(MenuSchema.safeParse({ name: "  바닐라라떼  ", price: "5200" }));
}
if (part === "bad") {
  const result = MenuSchema.safeParse({ name: " ", price: "-500" });
  console.log(result.success);
  console.log(z.flattenError(result.error));
  console.log(z.flattenError(result.error).fieldErrors);
}
if (part === "table") {
  for (const price of ["4500", "-500", "0", "4500.5", "사천오백", "abc", "", "4,500"]) {
    const r = MenuSchema.shape.price.safeParse(price);
    console.log(JSON.stringify(price).padEnd(12), r.success ? "통과 " + r.data : r.error.issues[0].message);
  }
}
if (part === "nocoerce") {
  const NoCoerce = z.object({ price: z.number().int().positive() });
  const r = NoCoerce.safeParse({ price: "4500" });
  console.log(z.flattenError(r.error).fieldErrors);
}
if (part === "parse") {
  MenuSchema.parse({ name: "", price: "-500" });
}
if (part === "number") {
  for (const v of ["4500", "-500", "4500.5", "사천오백", "abc", "", "4,500", "0"]) console.log(JSON.stringify(v), Number(v));
}
if (part === "pipe") {
  const price = z
    .string()
    .trim()
    .min(1, "가격을 적어 주세요")
    .pipe(MenuSchema.shape.price);
  for (const v of ["", "4500", "-500", "abc"]) {
    const r = price.safeParse(v);
    console.log(JSON.stringify(v), r.success ? r.data : r.error.issues[0].message);
  }
}
