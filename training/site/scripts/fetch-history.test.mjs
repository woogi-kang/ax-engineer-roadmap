import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { pathToFileURL } from "node:url";
import { completeHistory } from "./fetch-history.mjs";

const git = (cwd, ...args) =>
  execFileSync("git", ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", ...args], { cwd, encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();

test("얕게 받은 레포의 기록을 채우고, 원격이 없으면 빌드를 멈추지 않아요", (t) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "history-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const src = path.join(dir, "src");
  fs.mkdirSync(src);
  git(src, "init", "-q", "-b", "dev");
  git(src, "config", "uploadpack.allowFilter", "true");
  git(src, "config", "uploadpack.allowAnySHA1InWant", "true");
  for (const name of ["a", "b", "c"]) {
    fs.writeFileSync(path.join(src, name), name);
    git(src, "add", name);
    git(src, "commit", "-q", "-m", name);
  }
  assert.equal(completeHistory(src), "full");

  const shallow = path.join(dir, "shallow");
  git(dir, "clone", "-q", "--depth", "1", pathToFileURL(src).href, shallow);
  assert.equal(git(shallow, "rev-list", "--count", "HEAD"), "1");
  assert.equal(completeHistory(shallow), "fetched");
  assert.equal(git(shallow, "rev-list", "--count", "HEAD"), "3");

  const offline = path.join(dir, "offline");
  git(dir, "clone", "-q", "--depth", "1", pathToFileURL(src).href, offline);
  git(offline, "remote", "set-url", "origin", pathToFileURL(path.join(dir, "none")).href);
  assert.equal(completeHistory(offline), "failed");
});
