"""Writes the next-cafe states deck 105 shows into tools/pages/NAME/ (only the files that differ) and tools/pages/states.json.
tools/demo.js puts a state's base (104's or 105's tools/start) over the project, removes the files the state drops,
copies the state's own files on top and runs dev, build and tsc on it.

s104       104's end: <form action={createMenu}> in app/admin/page.tsx, createMenu(formData), no checks
s104slow   s104 with a 2 s wait in front of the action (the double submit)
step2      the smallest example: createMenu(prevState, formData) returns { message }, MenuForm with useActionState
step2log   step2 that prints the previous state (console.log in the action)
final      105's end (tools/start): Zod, errors and values, SubmitButton with useFormStatus
slow       final with a 2 s wait in front of the action (the gray button)
oldsig     step2's MenuForm with an action still shaped createMenu(formData)
nouse      step2's MenuForm without "use client"
nodefault  final without defaultValue on the two inputs
same       final with useFormStatus called in MenuForm itself (and the 2 s wait)
Usage: python3 tools/pages.py"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
B104 = os.path.join(ROOT, "104-next-server-actions", "tools", "start")
B105 = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
rd = lambda base, f: open(os.path.join(base, f), encoding="utf8").read()
WAIT = "  await new Promise((resolve) => setTimeout(resolve, 2000));\n"

A104 = rd(B104, "app/admin/actions.ts")
A105 = rd(B105, "app/admin/actions.ts")
F105 = rd(B105, "components/MenuForm.tsx")
PAGE105 = rd(B105, "app/admin/page.tsx")

STEP2_ACT = '''"use server";

import { updateTag } from "next/cache";
import { addMenu } from "@/data/menus";

export type MenuFormState = {
  message: string;
};

export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {
  const name = String(formData.get("name"));
  const price = Number(formData.get("price"));
  const menu = await addMenu(name, price);
  updateTag("menus");
  return { message: `${menu.name} 메뉴를 추가했어요` };
}
'''
STEP2_FORM = '''"use client";

import { useActionState } from "react";
import { createMenu, type MenuFormState } from "@/app/admin/actions";

const initialState: MenuFormState = { message: "" };

export default function MenuForm() {
  const [state, formAction, pending] = useActionState(createMenu, initialState);

  return (
    <form action={formAction} className="mt-6 space-y-3">
      <div className="flex gap-3">
        <input
          name="name"
          placeholder="메뉴 이름"
          required
          className="rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <input
          name="price"
          type="number"
          placeholder="가격"
          required
          className="w-32 rounded-lg border border-amber-300 bg-white px-4 py-2"
        />
        <button
          disabled={pending}
          className="rounded-lg bg-amber-700 px-4 py-2 font-bold text-white"
        >
          메뉴 추가
        </button>
      </div>
      {state.message && (
        <p aria-live="polite" className="text-amber-900">
          {state.message}
        </p>
      )}
    </form>
  );
}
'''
OLDSIG_ACT = STEP2_ACT.replace('''export async function createMenu(
  prevState: MenuFormState,
  formData: FormData,
): Promise<MenuFormState> {''', "export async function createMenu(formData: FormData) {")
assert OLDSIG_ACT != STEP2_ACT
LOG_ACT = STEP2_ACT.replace("): Promise<MenuFormState> {\n", '): Promise<MenuFormState> {\n  console.log("지난번 state:", prevState);\n')
SLOW_ACT = A105.replace("): Promise<MenuFormState> {\n", "): Promise<MenuFormState> {\n" + WAIT)
SLOW104 = A104.replace("export async function createMenu(formData: FormData) {\n", "export async function createMenu(formData: FormData) {\n" + WAIT)
assert SLOW_ACT != A105 and SLOW104 != A104
NODEF = F105.replace("            defaultValue={state.values?.name}\n", "").replace("            defaultValue={state.values?.price}\n", "")
assert NODEF.count("defaultValue") == 0
SAME = (F105.replace('import SubmitButton from "./SubmitButton";\n', "")
        .replace('import { useActionState } from "react";\n', 'import { useActionState } from "react";\nimport { useFormStatus } from "react-dom";\n')
        .replace("useActionState(createMenu, initialState);\n", "useActionState(createMenu, initialState);\n  const { pending } = useFormStatus();\n")
        .replace("        <SubmitButton />\n", '        <button disabled={pending}>{pending ? "추가하는 중..." : "메뉴 추가"}</button>\n'))
assert "SubmitButton" not in SAME and SAME.count("useFormStatus") == 2

S = {
    "s104": ("104", {}, []),
    "s104slow": ("104", {"app/admin/actions.ts": SLOW104}, []),
    "step2": ("105", {"app/admin/actions.ts": STEP2_ACT, "components/MenuForm.tsx": STEP2_FORM}, ["components/SubmitButton.tsx"]),
    "step2log": ("105", {"app/admin/actions.ts": LOG_ACT, "components/MenuForm.tsx": STEP2_FORM}, ["components/SubmitButton.tsx"]),
    "final": ("105", {}, []),
    "slow": ("105", {"app/admin/actions.ts": SLOW_ACT}, []),
    "oldsig": ("105", {"app/admin/actions.ts": OLDSIG_ACT, "components/MenuForm.tsx": STEP2_FORM}, ["components/SubmitButton.tsx"]),
    "nouse": ("105", {"app/admin/actions.ts": STEP2_ACT, "components/MenuForm.tsx": STEP2_FORM.split("\n", 2)[2]}, ["components/SubmitButton.tsx"]),
    "nodefault": ("105", {"components/MenuForm.tsx": NODEF}, []),
    "same": ("105", {"app/admin/actions.ts": SLOW_ACT, "components/MenuForm.tsx": SAME}, ["components/SubmitButton.tsx"]),
}
meta = {}
for name, (base, files, drop) in S.items():
    meta[name] = {"base": base, "drop": drop, "files": sorted(files)}
    for p_, body in files.items():
        full = os.path.join(OUT, name, p_)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf8").write(body)
json.dump(meta, open(os.path.join(OUT, "states.json"), "w"), indent=1)
print(len(S), "states")
