import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { lastDay, placeText, regionOf, REGIONS, statusOn, todayKst } from "../lib/hiring-view.ts";

const RESEARCH = path.resolve(import.meta.dirname, "../../../research");
const read = (file) => JSON.parse(fs.readFileSync(path.join(RESEARCH, file), "utf8")).postings;
const monthly = fs.readdirSync(path.join(RESEARCH, "hiring-monthly")).filter((f) => /^\d{4}-\d{2}\.json$/.test(f)).map((f) => `hiring-monthly/${f}`);
const postings = [...monthly, "hiring-additions.json", "hiring-signals.json"].flatMap(read);

test("근무지를 시·도, 해외, 원격, 기타로 묶어요", () => {
  for (const [location, region, place] of [
    ["서울특별시 강남구 대치동", "서울", "서울 강남구"],
    ["대한민국 서울특별시 강남구 테헤란로38길", "서울", "서울 강남구"],
    ["Seoul, South Korea", "서울", "서울"],
    ["강남구 논현로 709 5층", "서울", "서울 강남구"],
    ["서울 중구, 서울전체", "서울", "서울 중구"],
    ["경기 군포시, 수원시, 안산시, 안양시, 의왕시", "경기", "경기 군포시"],
    ["경기; 상세 미확인", "경기", "경기"],
    ["평택", "경기", "경기 평택"],
    ["기장군 일광읍 해송4로 16", "부산", "부산 기장군"],
    ["전남광주통합특별시 북구 첨단과기로 123", "광주·전남", "광주·전남 북구"],
    ["San Francisco, CA", "해외", "San Francisco, CA"],
    ["Remote-Friendly (Travel-Required) | San Francisco, CA | Seattle, WA", "해외", "San Francisco, CA"],
    ["Remote, India", "해외", "India"],
    ["Remote", "원격", "Remote"],
    ["고객 현장·지방 출장", "기타", "고객 현장"],
    ["위워크 역삼역", "기타", "위워크 역삼역"],
    ["KR Office", "기타", "KR Office"],
    ["미확인", "", ""],
  ]) {
    assert.equal(regionOf(location), region, location);
    assert.equal(placeText(location), place, location);
  }
});

test("모은 공고의 지역이 모두 정해 둔 이름이고, 짧은 근무지 끝에 기호가 남지 않아요", () => {
  for (const { id, location } of postings) {
    if (!location) continue;
    assert.ok(REGIONS.includes(regionOf(location)), `${id}: ${location}`);
    assert.doesNotMatch(placeText(location), /[,;·([|]$|^$/, `${id}: ${location}`);
  }
  const other = postings.filter((p) => p.location && regionOf(p.location) === "기타");
  assert.ok(other.length <= postings.length * 0.02, `기타가 너무 많아요: ${other.map((p) => p.location).join(" / ")}`);
});

test("마감 글에서 마지막 날짜를 찾아요", () => {
  assert.equal(lastDay("2026-12-05"), "2026-12-05");
  assert.equal(lastDay("2026-12-31 [잡코리아]; 2027-01-07 23:59 [사람인]; 2027-01-08 [직행]"), "2027-01-08");
  assert.equal(lastDay("2026-12-17 23:59 KST [본문]; 12-18 00:00 [표시]"), "2026-12-18");
  assert.equal(lastDay("D-20 (마감일 2027-01-07)"), "2027-01-07");
  for (const open of ["rolling", "상시채용", "채용 시 마감 [직행] ; 2027-02-09 [잡코리아]", "2026-12-18 [잡코리아 표기]; 타 포털 상시", "", undefined]) assert.equal(lastDay(open), null);
});

test("마감일이 지나면 마감이고, 마감 날까지는 모집 중이에요", () => {
  const job = { status: "open", deadline: "2026-12-05" };
  assert.equal(statusOn(job, "2026-12-05"), "open");
  assert.equal(statusOn(job, "2026-12-06"), "closed");
  assert.equal(statusOn({ status: "closed", deadline: "2027-12-31" }, "2027-01-01"), "closed");
  assert.equal(statusOn({ status: "application", deadline: "상시채용" }, "2030-01-01"), "application");
  // 한국 시간으로 날이 바뀌는 때
  assert.equal(todayKst(new Date("2027-01-02T14:59:59Z")), "2027-01-02");
  assert.equal(todayKst(new Date("2027-01-02T15:00:00Z")), "2027-01-03");
});

test("QA에서 센 값과 같아요: 11월 공고 156건 가운데 1월 2일에 지난 것은 108건", () => {
  const nov = read("hiring-monthly/2026-11.json");
  assert.equal(nov.length, 156);
  assert.equal(nov.filter((p) => statusOn(p, "2027-01-02") === "closed").length, 108);
});
