# `@axroadmap/browser-practice-engines`

MIT-licensed execution engines powering zero-install interactive code cells on [axroadmap.com](https://axroadmap.com/) and CI output verification (`training/site/scripts/practice-check.mjs`).

The same core modules run inside **Web Workers** in the browser and directly under **Node.js** for deterministic regression testing of course exercises.

## Modules

| Export | File | Purpose |
| --- | --- | --- |
| `./python` | `python-core.mjs` | IPython/VS Code notebook-style Python runner over Pyodide (AST last-expression display, silent prelude chains, 3,000-line output guard, concise `Type: message` errors) |
| `./sql` | `sql-core.mjs` | PostgreSQL runner over PGlite with `psql`-compatible output: East-Asian wide-character column alignment (`dw`), dollar-quote/comment-aware statement splitter (`splitSql`), aligned table rendering (`formatTable`), transaction prompt states (`=` / `*` / `!`), and `libpq`-style error carets (`formatError`) |
| `./js` | `js-core.mjs` | Sandboxed `AsyncFunction` JavaScript cell runner with console capture, circular-safe formatting (`formatValue`), silent preludes, output limits, and up to 10 seconds of waiting for timers left after the last line |
| `./practice` | `practice.mjs` | Cell-chain resolver (`preludeOf`, `jobOf`) so editing one cell replays only preceding cells in the same chain |
| `./compare` | `compare.mjs` | Deterministic line-by-line output normalizer (`norm`, `compare`, `marks`) ignoring trailing whitespace and dynamic memory addresses (`0x…`); `results` drops echoed `psql` statements so SQL cells compare results only |

## Quickstart & Tests (Zero Dependencies)

Run the standalone engine test suite from the repository root with Node.js (no npm packages or WASM downloads required):

```bash
node --test training/site/engines/smoke.test.mjs
```

### Example Usage

```js
import { makeJs, splitSql, formatTable, jobOf, compare } from "./index.mjs";

// 1) Run an async JavaScript exercise with a silent prelude
const js = makeJs();
const res = await js.run({
  prelude: ["const price = 4500;"],
  code: "console.log(price * 2);",
});
console.log(compare(res.out, ["9000"]).same); // true

// 2) Split PostgreSQL statements containing dollar quotes and format Korean columns
const { stmts } = splitSql("CREATE TABLE 메뉴(이름 TEXT, 가격 INT); SELECT * FROM 메뉴;");
console.log(
  formatTable(
    [{ name: "메뉴", dataTypeID: 25 }, { name: "가격", dataTypeID: 23 }],
    [["아메리카노", "4500"]],
  ).join("\n"),
);
```

## 한국어 요약

브라우저 웹 워커(`py-worker.mjs`, `sql-worker.mjs`, `js-worker.mjs`)와 Node.js 자동 대조 스크립트가 같은 코어를 공유하는 MIT 오픈소스 실습 실행 엔진입니다. 외부 패키지 없이 위 `node --test` 명령으로 체인 상속, 출력 비교, JavaScript 비동기 실행(마지막 줄 뒤에 남은 타이머는 10초까지 기다림), PostgreSQL `psql` 한글 폭 정렬·문장 분할·오류 위치 표시, Python 러너 인터페이스를 검증할 수 있습니다.

## License

MIT License — see [`LICENSE`](../../../LICENSE) and [`NOTICE.md`](../../../NOTICE.md).
