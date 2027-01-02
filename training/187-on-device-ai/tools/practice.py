"""이 강의의 "직접 해 보기"예요. 쓰는 법: python3 tools/practice.py (코드를 node로 실행하고 practice.json을 다시 써요)

브라우저 안에서 자바스크립트를 실행해요. 진짜 내장 모델 대신, 정해 둔 값을 반환하는 가짜 객체로 답할 곳을 고르는 코드를 연습해요.
고치는 문제는 (틀린 코드, 고친 코드)를 함께 적고, 고친 코드의 출력을 정답으로 저장해요."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
P2, P3, P4, P5 = "2. 내장 모델 확인하기", "3. 서버로 넘기기", "4. 기기마다 쓰는 도구", "5. 오류와 주의할 점"

HAS = '''const chromium = { LanguageModel: {}, fetch: {} };
const firefox = { fetch: {} };

console.log("LanguageModel" in chromium);
console.log("LanguageModel" in firefox);'''

LANGS = '''// Chromium 160에서 받은 값을 그대로 반환하는 가짜 객체예요
const LanguageModel = {
  async availability(options) {
    const languages = options?.expectedInputs?.[0].languages ?? [];
    return languages.includes("ko") ? "unavailable" : "downloadable";
  },
};

const korean = { expectedInputs: [{ type: "text", languages: ["ko"] }] };
console.log("옵션 없이", await LanguageModel.availability());
console.log("ko", await LanguageModel.availability(korean));'''

PICK = '''function pickPlace(status) {
  return status OP;
}

for (const status of ["none", "unavailable", "downloadable", "downloading", "available"]) {
  console.log(status, pickPlace(status));
}'''

FALLBACK = '''const MESSAGES = {
  none: "내장 모델 기능이 없어요",
  available: "내 기기에서 답해요",
};

function guide(status) {
  return MESSAGES[status]FIX;
}

console.log(guide("available"));
console.log(guide("none"));
console.log(guide("paused"));'''

OKCODE = '''// 서버가 503으로 응답한 상황을 만든 가짜 함수예요
async function fakeFetch() {
  return { ok: false, status: 503, async json() { return { detail: "Ollama 서버가 꺼져 있어요" }; } };
}

async function askServer() {
  const response = await fakeFetch("/classify");
  const data = await response.json();CHECK
  return data.label;
}

try {
  console.log("분류:", await askServer());
} catch (error) {
  console.log(error.message);
}'''

HIDE = '''function pickPlace(status, canSend) {
  if (status === "available") return "device";
  return LAST;
}

console.log("문의 분류", pickPlace("unavailable", true));
console.log("일기 요약", pickPlace("unavailable", false));
console.log("일기 요약", pickPlace("available", false));'''

TOOLS = '''const tools = [
  { name: "Apple Foundation Models", where: ["iOS", "macOS"], ours: false },
  { name: "ML Kit GenAI", where: ["Android"], ours: false },
  { name: "Chrome Prompt API", where: ["웹"], ours: false },
  { name: "LiteRT-LM", where: ["Android", "iOS", "웹", "데스크톱"], ours: true },
  { name: "WebLLM", where: ["웹"], ours: true },
  { name: "Transformers.js", where: ["웹"], ours: true },
];

const place = "Android"; // "iOS"나 "웹"으로 바꿔 봐요
for (const tool of tools.filter((t) => t.where.includes(place))) {
  console.log(tool.name, tool.ours ? "직접 고른 모델" : "내장 모델");
}'''

PROGRESS = '''function progressText(loaded) {
  return `모델을 받고 있어요. ${VALUE}%`;
}

for (const loaded of [0, 0.256, 0.5, 1]) {
  console.log(progressText(loaded));
}'''

COMPARE = '''// 모델이 업데이트되기 전과 후의 답이에요. 연습하려고 만든 값이에요
const cases = [
  { text: "원두가 아직 안 왔어요", answer: "배송", before: "배송", after: "배송" },
  { text: "컵이 깨져서 새것을 받고 싶어요", answer: "교환", before: "교환", after: "배송" },
  { text: "두 번 결제됐어요", answer: "결제", before: "결제", after: "결제" },
];

const count = (key) => cases.filter((c) => c[key] === c.answer).length;
console.log(`전 ${count("before")}개, 후 ${count("after")}개`);
for (const c of cases.filter((c) => c.before !== c.after)) {
  console.log(c.text, c.before, "→", c.after);
}'''

# (id, 쪽, 파트, 제목, 보여 줄 코드, 고친 코드 또는 None, 메모)
CELLS = [
    ("a1", 6, P2, "내장 모델 기능이 있는지 확인하기", HAS, None, None),
    ("a2", 8, P2, "언어를 적고 다시 확인하기", LANGS, None, None),
    ("b1", 12, P3, "모델이 준비되지 않았으면 서버로 보내기", PICK.replace("OP", '!== "unavailable" ? "device" : "server"'), PICK.replace("OP", '=== "available" ? "device" : "server"'),
     "지금은 모델이 아직 없는 none, downloadable, downloading에서도 device가 나와요. available일 때만 device가 나오도록 조건을 고쳐 보세요."),
    ("b2", 14, P3, "처음 보는 상태에도 안내하기", FALLBACK.replace("FIX", ""), FALLBACK.replace("FIX", ' ?? "우리 서버로 보내요"'),
     "마지막 줄에 undefined가 나와요. MESSAGES에 없는 상태면 '우리 서버로 보내요'가 나오도록 ??를 써서 고쳐 보세요."),
    ("b3", 13, P3, "503 응답을 오류로 처리하기", OKCODE.replace("CHECK", ""), OKCODE.replace("CHECK", "\n  if (!response.ok) throw new Error(`서버 오류 ${response.status}. ${data.detail}`);"),
     "서버가 503으로 응답했는데 '분류: undefined'가 나와요. response.ok를 확인해서 '서버 오류 503. Ollama 서버가 꺼져 있어요'가 나오도록 고쳐 보세요."),
    ("c1", 15, P4, "기기에 맞는 도구 찾기", TOOLS, None, None),
    ("d1", 20, P5, "다운로드 진행률을 퍼센트로 바꾸기", PROGRESS.replace("VALUE", "loaded"), PROGRESS.replace("VALUE", "Math.round(loaded * 100)"),
     "loaded는 0부터 1까지의 값이라 지금은 0.256%처럼 나와요. 100을 곱하고 반올림해서 0, 26, 50, 100이 나오도록 고쳐 보세요."),
    ("d2", 21, P5, "업데이트한 뒤 달라진 답 찾기", COMPARE, None, None),
    ("e1", 25, "6. 대비책 정하기", "보내면 안 되는 글이면 기능 숨기기", HIDE.replace("LAST", '"server"'), HIDE.replace("LAST", 'canSend ? "server" : "hide"'),
     "지금은 일기도 서버로 보내고 있어요. canSend가 false면 hide가 나오도록 마지막 줄을 고쳐 보세요."),
]


def run(code):
    done = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, text=True, check=True)
    return done.stdout.rstrip("\n").split("\n")


cells = []
for cid, page, part, title, code, fixed, diff in CELLS:
    cell = {"id": cid, "chain": cid, "page": page, "title": title, "part": part, "code": code, "expect": run(fixed or code)}
    if fixed:
        assert run(code) != cell["expect"], cid
        cell["diff"] = diff
    print(cid, run(code), "=>", cell["expect"])
    cells.append(cell)
doc = {"v": 1, "kind": "js", "source": "app.js에서 답할 곳을 정하는 코드(브라우저에서 자바스크립트 실행). 내장 모델 대신 가짜 객체를 써요", "cells": sorted(cells, key=lambda c: c["page"])}
(HERE.parent / "practice.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(len(cells), "개")
