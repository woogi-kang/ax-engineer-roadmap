import { test } from "node:test";
import assert from "node:assert/strict";
import { jobOf } from "./practice.mjs";
import { compare } from "./compare.mjs";
import { dw } from "./sql-core.mjs";
import { makeJs } from "./js-core.mjs";

test("an edited cell only inherits preceding code from its own chain", () => {
  const cells = [
    { id: "1", chain: "A", code: "x = 2" },
    { id: "2", chain: "B", code: "x = 999" },
    { id: "3", chain: "A", code: "x", noseed: true },
    { id: "4", chain: "A", code: "x = 0" },
  ];
  const job = jobOf({ cells, setup: "seed" }, cells[2], "x + 2");
  assert.deepEqual(job.prelude, ["x = 2"]);
  assert.equal(job.code, "x + 2");
  assert.equal(job.setup, undefined);
  assert.equal(compare(["4  ", ""], ["4"]).same, true);
  assert.equal(compare(["4"], ["5"]).same, false);
});

test("SQL output accounts for Korean column headings", () => {
  assert.equal(dw("수량 A"), 6);
});

test("JS engine runs prelude, async/await, and formats values/errors", async () => {
  const js = makeJs();
  const r1 = await js.run({ prelude: ["const price = 4500; console.log('hidden');"], code: "console.log(price * 2, { ok: true });" });
  assert.equal(r1.status, "ok");
  assert.deepEqual(r1.out, ["9000 { ok: true }"]);

  const r2 = await js.run({ prelude: [], code: "const v = await Promise.resolve('준비 완료'); console.log(v);" });
  assert.equal(r2.status, "ok");
  assert.deepEqual(r2.out, ["준비 완료"]);

  const r3 = await js.run({ prelude: [], code: "const x = 1; x = 2;" });
  assert.equal(r3.status, "err");
  assert.match(r3.out[0], /^TypeError:/);
});
