import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { TURNS, turnDeck } from "./deck-turn.mjs";

const COURSE = path.resolve(import.meta.dirname, "../..");
const old = TURNS.map(([before]) => before).join("\n");

test("새 덱을 만드는 코드가 이미 쪽 넘기기를 고친 상태예요", () => {
  const player = fs.readFileSync(path.join(COURSE, "tools/build_player.js"), "utf8");
  for (const [before, after] of TURNS) {
    assert.ok(player.includes(after), after);
    assert.ok(!player.includes(before), before);
  }
  assert.equal(turnDeck(player), player);
});

test("예전 덱은 바꾸고, 두 번 바꿔도 같아요", () => {
  const once = turnDeck(old);
  assert.equal(once, TURNS.map(([, after]) => after).join("\n"));
  assert.equal(turnDeck(once), once);
});

test("모르는 플레이어 코드는 조용히 넘어가지 않아요", () => {
  assert.throws(() => turnDeck("<html></html>", "새 덱"), /새 덱: 쪽 넘기기 코드를 찾지 못했어요/);
  assert.throws(() => turnDeck(old + old), /쪽 넘기기 코드/);
});

test("강의 덱이 모두 바뀌어요", () => {
  const { chapters, extras } = JSON.parse(fs.readFileSync(path.join(COURSE, "curriculum.json"), "utf8"));
  const cases = JSON.parse(fs.readFileSync(path.join(COURSE, "cases/cases.json"), "utf8"));
  const decks = [...chapters.map((c) => `${c.dir}/${c.slides}`), ...extras.map((e) => `extras/${e.dir}/${e.slides}`), ...cases.map((c) => `cases/${c.dir}/${c.slides}`)];
  for (const deck of decks) assert.ok(turnDeck(fs.readFileSync(path.join(COURSE, deck), "utf8"), deck).includes("show(cur+1,1,true)"), deck);
});
