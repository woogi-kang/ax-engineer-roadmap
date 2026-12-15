"""Writes the next-cafe states deck 106 shows into tools/pages/NAME/ (only the files that differ from tools/start/).
tools/demo.js copies tools/start/ (or 105's end) over the work project, then a state's files on top, and runs it.

s105        105's end: the admin list shows only a 품절 span (training/105-next-action-state/tools/start)
naive       a button that draws its props and calls toggleSoldOut(id) in onClick; the action waits 2 s on purpose
transition  the same button with useTransition: isPending shows 저장하는 중
slow        the final SoldOutToggle (useOptimistic) with the 2 s action
wrongflip   the final toggle but setOptimisticSoldOut(!soldOut): flips the props, not what the screen shows
fail        the final toggle with an action that throws after 2 s
noclient    the final toggle without "use client"
direct      the final toggle importing toggleMenuSoldOut from data/menus.ts instead of the Server Action
msg         catch (e) shows e.message (the trap of part 7) with the failing action
final       tools/start as it is (106's end)
"""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
TOG = open(os.path.join(START, "components/SoldOutToggle.tsx")).read()
ACT = open(os.path.join(START, "app/admin/actions.ts")).read()

NAIVE = '''"use client";

import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  return (
    <button
      onClick={() => toggleSoldOut(id)}
      className={`rounded-full px-3 py-1 text-sm font-bold ${
        soldOut ? "bg-red-100 text-red-700" : "bg-green-100 text-green-800"
      }`}
    >
      {soldOut ? "품절" : "판매 중"}
    </button>
  );
}
'''

TRANS = '''"use client";

import { useTransition } from "react";
import { toggleSoldOut } from "@/app/admin/actions";

type SoldOutToggleProps = {
  id: number;
  soldOut: boolean;
};

export default function SoldOutToggle({ id, soldOut }: SoldOutToggleProps) {
  const [isPending, startTransition] = useTransition();

  function toggle() {
    startTransition(async () => {
      await toggleSoldOut(id);
    });
  }

  return (
    <span className="flex items-center gap-2">
      <button
        onClick={toggle}
        className={`rounded-full px-3 py-1 text-sm font-bold ${
          soldOut ? "bg-red-100 text-red-700" : "bg-green-100 text-green-800"
        }`}
      >
        {soldOut ? "품절" : "판매 중"}
      </button>
      {isPending && <span className="text-sm text-gray-500">저장하는 중</span>}
    </span>
  );
}
'''

OLD_FN = '''export async function toggleSoldOut(id: number) {
  await toggleMenuSoldOut(id);
  updateTag("menus");
}'''
assert OLD_FN in ACT
SLOW_FN = '''export async function toggleSoldOut(id: number) {
  console.log(`품절 바꾸기 시작: ${id}번`);
  await new Promise((resolve) => setTimeout(resolve, 2000)); // 일부러 2초 늦춰요
  await toggleMenuSoldOut(id);
  updateTag("menus");
  console.log(`품절 바꾸기 끝: ${id}번`);
}'''
FAIL_FN = '''export async function toggleSoldOut(id: number) {
  console.log(`품절 바꾸기 시작: ${id}번`);
  await new Promise((resolve) => setTimeout(resolve, 2000)); // 일부러 2초 늦춰요
  throw new Error("일부러 낸 저장 실패예요"); // 실패를 흉내 내요
  await toggleMenuSoldOut(id);
  updateTag("menus");
}'''
SLOW = ACT.replace(OLD_FN, SLOW_FN)
FAIL = ACT.replace(OLD_FN, FAIL_FN)

assert "setOptimisticSoldOut(!optimisticSoldOut);" in TOG
WRONG = TOG.replace("setOptimisticSoldOut(!optimisticSoldOut);", "setOptimisticSoldOut(!soldOut);")
assert TOG.startswith('"use client";\n\n')
NOCLIENT = TOG[len('"use client";\n\n'):]
DIRECT = TOG.replace('import { toggleSoldOut } from "@/app/admin/actions";', 'import { toggleMenuSoldOut as toggleSoldOut } from "@/data/menus";')
assert "} catch {\n        setError(\"서버에 저장하지 못해서 되돌렸어요\");" in TOG
MSG = TOG.replace("} catch {\n        setError(\"서버에 저장하지 못해서 되돌렸어요\");", "} catch (e) {\n        setError((e as Error).message);")

S = {
    "naive": {"components/SoldOutToggle.tsx": NAIVE, "app/admin/actions.ts": SLOW},
    "transition": {"components/SoldOutToggle.tsx": TRANS, "app/admin/actions.ts": SLOW},
    "slow": {"app/admin/actions.ts": SLOW},
    "wrongflip": {"components/SoldOutToggle.tsx": WRONG, "app/admin/actions.ts": SLOW},
    "fail": {"app/admin/actions.ts": FAIL},
    "noclient": {"components/SoldOutToggle.tsx": NOCLIENT},
    "direct": {"components/SoldOutToggle.tsx": DIRECT},
    "msg": {"components/SoldOutToggle.tsx": MSG, "app/admin/actions.ts": FAIL},
    "final": {},
}
for name, files in S.items():
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    for p_, body in files.items():
        full = os.path.join(OUT, name, p_)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w").write(body)
print(len(S), "states")
