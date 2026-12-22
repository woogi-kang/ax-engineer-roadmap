// Public entrypoint for @axroadmap/browser-practice-engines (MIT License).
export { MAX_LINES as PYTHON_MAX_LINES, makePython } from "./python-core.mjs";
export {
  dw,
  formatError,
  formatTable,
  makeSql,
  rawParsers,
  splitSql,
} from "./sql-core.mjs";
export { formatValue, makeJs } from "./js-core.mjs";
export { jobOf, preludeOf } from "./practice.mjs";
export { compare, marks, norm, results } from "./compare.mjs";
