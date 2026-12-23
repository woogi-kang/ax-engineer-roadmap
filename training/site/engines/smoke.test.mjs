import { test } from "node:test";
import assert from "node:assert/strict";
import {
  compare,
  dw,
  formatError,
  formatTable,
  formatValue,
  jobOf,
  makeJs,
  makePython,
  makeSql,
  marks,
  norm,
  results,
  preludeOf,
  splitSql,
} from "./index.mjs";

test("an edited cell only inherits preceding code from its own chain", () => {
  const cells = [
    { id: "1", chain: "A", code: "x = 2" },
    { id: "2", chain: "B", code: "x = 999" },
    { id: "3", chain: "A", code: "x", noseed: true },
    { id: "4", chain: "A", code: "x = 0" },
  ];
  assert.deepEqual(preludeOf({ cells }, cells[2]), ["x = 2"]);
  const job = jobOf({ cells, setup: "seed", packages: ["numpy"], prompt: "db" }, cells[2], "x + 2");
  assert.deepEqual(job.prelude, ["x = 2"]);
  assert.equal(job.code, "x + 2");
  assert.equal(job.setup, undefined);
  assert.deepEqual(job.packages, ["numpy"]);
  assert.equal(job.prompt, "db");

  const seeded = jobOf({ cells, setup: "seed" }, cells[0]);
  assert.equal(seeded.setup, "seed");
});

test("compare normalizes trailing spaces, blank lines, and memory addresses", () => {
  assert.deepEqual(norm(["<Foo at 0x7f1a2b>  ", "line 2 ", ""]), ["<Foo at 0x…>", "line 2"]);
  assert.equal(compare(["4  ", ""], ["4"]).same, true);
  assert.equal(compare(["4"], ["5"]).same, false);
  assert.deepEqual(marks(["a", "b"], ["a", "c", "d"]), {
    ma: [false, true],
    mb: [false, true, true],
  });

test("results drops echoed psql statements so formatting does not matter", () => {
  const mine = ["shop_demo=# SELECT name FROM members;", " name", "------", " kim", "(1 row)"];
  const cls = ["shop_demo=# SELECT name", "shop_demo-# FROM members;", " name", "------", " kim", "(1 row)"];
  assert.deepEqual(results(mine), results(cls));
  assert.deepEqual(results(["shop_demo=*# SELECT 1;", " 1"]), [" 1"]);
});
});

test("SQL display width accounts for Korean, CJK, emoji, and ASCII", () => {
  assert.equal(dw("수량 A"), 6);
  assert.equal(dw("order_id"), 8);
  assert.equal(dw("가격(원)"), 8);
  assert.equal(dw("📦"), 2);
});

test("splitSql preserves semicolons inside quotes, comments, parentheses, and dollar quotes", () => {
  const sql = `
    -- comment; ignored
    CREATE TABLE t (id INT, note TEXT);
    INSERT INTO t VALUES (1, 'a;b''c');
    CREATE FUNCTION f() RETURNS void AS $$ BEGIN PERFORM 1; END; $$ LANGUAGE plpgsql;
    SELECT * FROM t
  `;
  const { stmts, rest } = splitSql(sql);
  assert.equal(stmts.length, 3);
  assert.match(stmts[0], /^CREATE TABLE t/);
  assert.match(stmts[1], /'a;b''c'/);
  assert.match(stmts[2], /\$\$ BEGIN PERFORM 1; END; \$\$/);
  assert.equal(rest, "SELECT * FROM t");
});

test("formatTable renders psql-aligned tables with right-aligned numbers and Korean headings", () => {
  const lines = formatTable(
    [
      { name: "메뉴", dataTypeID: 25 },
      { name: "가격", dataTypeID: 23 },
    ],
    [
      ["아메리카노", "4500"],
      ["라떼", "5000"],
    ],
  );
  assert.equal(lines[0], "    메뉴    | 가격");
  assert.equal(lines[1], "------------+------");
  assert.equal(lines[2], " 아메리카노 | 4500");
  assert.equal(lines[3], " 라떼       | 5000");
  assert.equal(lines[4], "(2 rows)");

  const empty = formatTable([], []);
  assert.deepEqual(empty, ["--", "(0 rows)", ""]);
});

test("formatError renders psql ERROR, LINE caret position, DETAIL, and HINT", () => {
  const lines = formatError(
    {
      severity: "ERROR",
      message: 'column "bad" does not exist',
      position: "8",
      detail: "No matching column",
      hint: "Check spelling",
    },
    "SELECT bad FROM menu;",
  );
  assert.equal(lines[0], 'ERROR:  column "bad" does not exist');
  assert.equal(lines[1], "LINE 1: SELECT bad FROM menu;");
  assert.equal(lines[2], "               ^");
  assert.equal(lines[3], "DETAIL:  No matching column");
  assert.equal(lines[4], "HINT:  Check spelling");
});

test("makeSql runs setup caching, prelude rollback, and psql transaction prompt states with mock PGlite", async () => {
  let dumps = 0;
  class FakePGlite {
    constructor() {
      this.closed = false;
    }
    static async create() {
      return new FakePGlite();
    }
    async dumpDataDir() {
      dumps += 1;
      return new Uint8Array([1, 2, 3]);
    }
    async close() {
      this.closed = true;
    }
    async exec(stmt) {
      if (/^BEGIN/i.test(stmt)) return [{ command: "BEGIN" }];
      if (/^COMMIT/i.test(stmt)) return [{ command: "COMMIT" }];
      if (/^INSERT/i.test(stmt)) return [{ command: "INSERT", affectedRows: 1 }];
      if (/^SELECT/i.test(stmt)) {
        return [
          {
            command: "SELECT",
            fields: [{ name: "cnt", dataTypeID: 23 }],
            rows: [["1"]],
          },
        ];
      }
      return [{ command: "SET" }];
    }
  }

  const sql = makeSql(FakePGlite);
  const r1 = await sql.run({
    setup: "CREATE TABLE t(id INT);",
    prelude: ["BEGIN; INSERT INTO t VALUES (1);"],
    code: "BEGIN;\nINSERT INTO t VALUES (2);\nSELECT count(*) AS cnt FROM t;\nCOMMIT;",
    prompt: "cafe",
  });
  assert.equal(dumps, 1);
  assert.equal(r1.rest, "");
  assert.equal(r1.out[0], "cafe=# BEGIN;");
  assert.equal(r1.out[1], "BEGIN");
  assert.equal(r1.out[2], "cafe=*# INSERT INTO t VALUES (2);");
  assert.equal(r1.out[3], "INSERT 0 1");
  assert.ok(r1.out.includes("(1 row)"));
  assert.equal(r1.out.at(-1), "COMMIT");

  // Running again with identical setup reuses cached dumpDataDir snapshot
  await sql.run({ setup: "CREATE TABLE t(id INT);", code: "SELECT 1;", prompt: "cafe" });
  assert.equal(dumps, 1);
  await sql.close();
});

test("JS engine runs prelude, async/await, and formats values/errors/circular objects", async () => {
  const js = makeJs();
  const r1 = await js.run({
    prelude: ["const price = 4500; console.log('hidden');"],
    code: "console.log(price * 2, { ok: true });",
  });
  assert.equal(r1.status, "ok");
  assert.deepEqual(r1.out, ["9000 { ok: true }"]);

  const r2 = await js.run({
    prelude: [],
    code: "const v = await Promise.resolve('준비 완료'); console.log(v);",
  });
  assert.equal(r2.status, "ok");
  assert.deepEqual(r2.out, ["준비 완료"]);

  const r3 = await js.run({ prelude: [], code: "const x = 1; x = 2;" });
  assert.equal(r3.status, "err");
  assert.match(r3.out[0], /^TypeError:/);

  const cyclic = { name: "node" };
  cyclic.self = cyclic;
  assert.equal(formatValue(cyclic), "{ name: 'node', self: [Circular] }");
  assert.equal(formatValue(new Set([1, 2])), "Set(2) { 1, 2 }");
  assert.equal(formatValue(new Map([["a", 1]])), "Map(1) { 'a' => 1 }");
});

test("JS engine waits for leftover timers and stops at an error inside a timer", async () => {
  const js = makeJs();
  const run = (code) => js.run({ prelude: [], code });

  const later = await run("setTimeout(() => console.log('B'), 0); Promise.resolve('p').then((v) => console.log(v)); console.log('A');");
  assert.equal(later.status, "ok");
  assert.deepEqual(later.out, ["A", "p", "B"]);

  const cleared = await run("let n = 0; const id = setInterval(() => { n++; console.log(n); if (n === 2) clearInterval(id); }, 5);");
  assert.deepEqual(cleared.out, ["1", "2"]);

  // node:test fails on any unhandled rejection by itself, so only a thrown error is checked here.
  const thrown = await run("setTimeout(() => { null.x; }, 5); setTimeout(() => console.log('late'), 50); console.log('first');");
  assert.equal(thrown.status, "err");
  assert.equal(thrown.out.length, 2);
  assert.equal(thrown.out[0], "first");
  assert.match(thrown.out[1], /^TypeError:/);

  const flood = await run("setInterval(() => { for (let i = 0; i < 500; i++) console.log(i); }, 1);");
  assert.equal(flood.status, "long");
  assert.equal(flood.out.length, 3000);

  const endless = await makeJs({ tailMs: 40 }).run({ prelude: [], code: "setInterval(() => {}, 5); console.log('A');" });
  assert.equal(endless.status, "ok");
  assert.deepEqual(endless.out, ["A", "(0.04초가 지나서 남은 타이머를 멈췄어요)"]);
});

test("makePython wires PYTHONHASHSEED, packages, streaming chunks, and prelude cleanup", async () => {
  let receivedOpts = null;
  let loadedPackages = null;
  let destroyed = false;

  const mockLoadPyodide = async (opts) => {
    receivedOpts = opts;
    return {
      runPython(src) {
        assert.match(src, /def __practice_run/);
      },
      globals: {
        get(name) {
          assert.equal(name, "__practice_run");
          return (prelude, code, send) => {
            assert.deepEqual(prelude.items, ["x = 10"]);
            send(`${code} -> 20\n`);
            return "ok";
          };
        },
      },
      async loadPackage(names) {
        loadedPackages = names;
      },
      toPy(items) {
        return {
          items,
          destroy() {
            destroyed = true;
          },
        };
      },
    };
  };

  const py = await makePython(mockLoadPyodide, { indexURL: "/engines/pyodide/" });
  assert.equal(receivedOpts.env.PYTHONHASHSEED, "0");
  await py.loadPackages(["numpy"]);
  assert.deepEqual(loadedPackages, ["numpy"]);

  const chunks = [];
  const res = await py.run({ prelude: ["x = 10"], code: "x * 2" }, (c) => chunks.push(c));
  assert.equal(res.status, "ok");
  assert.deepEqual(res.out, ["x * 2 -> 20"]);
  assert.deepEqual(chunks, ["x * 2 -> 20\n"]);
  assert.equal(destroyed, true);
});
