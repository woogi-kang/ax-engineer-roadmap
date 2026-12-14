const dayjs = require("dayjs");

const today = dayjs("2026-12-07");
const open = today.add(30, "day");

console.log("오늘:", today.format("YYYY-MM-DD"));
console.log("30일 뒤 2호점 오픈:", open.format("YYYY-MM-DD"));
