// What placeOrder's zod schema keeps of a changed hidden field (deck 112, 12쪽). Runs with the project's own zod.
// Usage: PROJ=~/next-cafe node tools/strip.cjs  -> tools/out/strip.json
const path = require('path');
const fs = require('fs');
const { z } = require(path.join(process.env.PROJ || path.join(process.env.HOME, 'next-cafe'), 'node_modules', 'zod'));
const OrderSchema = z.object({
  customer: z.string().trim().min(1, "주문하는 분 이름을 적어 주세요"),
  items: z
    .array(
      z.object({
        menuId: z.number().int(),
        qty: z.number().int().positive(),
      }),
      "장바구니 내용을 읽지 못했어요",
    )
    .min(1, "장바구니가 비어 있어요"),
});
const sent = '[{"menuId":1,"qty":2,"name":"아메리카노","price":100}]';
const r = OrderSchema.safeParse({ customer: "바다", items: JSON.parse(sent) });
const out = { sent, success: r.success, data: JSON.stringify(r.data), items: JSON.stringify(r.data.items) };
fs.writeFileSync(path.join(__dirname, 'out', 'strip.json'), JSON.stringify(out, null, 1));
console.log(out);
