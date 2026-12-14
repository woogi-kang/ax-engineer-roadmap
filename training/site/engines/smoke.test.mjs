import { test } from "node:test";
import assert from "node:assert/strict";
import { jobOf } from "./practice.mjs";
import { compare } from "./compare.mjs";
import { dw } from "./sql-core.mjs";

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
