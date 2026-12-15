"""Writes the next-cafe states deck 111 shows into tools/pages/NAME/ (only the files that differ from tools/start/).
tools/demo.js copies tools/start/ over the project 110 left, then each state's files on top, and runs it under `next dev`.

start      tools/start/ as it is: useMutation with onSuccess returning invalidateQueries, prefetch on the server
plain      the button calls patchOrderStatus straight from onClick (what a student tries first; no cache update)
noinv      useMutation with no onSuccess (the button waits, then the list stays 준비 중)
block      the old shape: onSuccess with a block body, so its promise is not returned
wrongkey   invalidateQueries({ queryKey: ["order"] }) (a typo)
iserror    start plus one line that shows mutation.isError
stale0     providers.tsx with staleTime 0 (the browser fetches again right after the server's prefetch)
noprefetch app/admin/orders/page.tsx that only draws <OrderAdmin /> (no prefetch)
fetchorders the server prefetch given the browser's fetchOrders (an empty list, no error)
keymismatch the server prefetches ["admin-orders"], useQuery reads ["orders"]
noloading  start without app/admin/orders/loading.tsx
"""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "pages")
START = os.path.join(HERE, "start")
shutil.rmtree(OUT, ignore_errors=True)
S = {}


def rd(p_):
    return open(os.path.join(START, p_), encoding="utf8").read()


def sub(text, a, b):
    assert text.count(a) == 1, (a, text.count(a))
    return text.replace(a, b)


OA = rd("components/OrderAdmin.tsx")
PAGE = rd("app/admin/orders/page.tsx")
PROV = rd("app/providers.tsx")
FIXED = '    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["orders"] }),\n'
assert FIXED in OA

S["start"] = {}

# what a student tries first: call the API from the click, nothing tells the cache
plain = sub(OA, 'import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";', 'import { useQuery } from "@tanstack/react-query";')
plain = sub(plain, "  const queryClient = useQueryClient();\n", "")
plain = sub(plain, '\n  const mutation = useMutation({\n    mutationFn: (id: number) => patchOrderStatus(id, "완료"),\n' + FIXED + '  });\n', "")
plain = sub(plain, "              disabled={mutation.isPending && mutation.variables === o.id}\n", "")
plain = sub(plain, "onClick={() => mutation.mutate(o.id)}", 'onClick={() => patchOrderStatus(o.id, "완료")}')
plain = sub(plain, '              {mutation.isPending && mutation.variables === o.id\n                ? "바꾸는 중"\n                : "완료로 바꾸기"}\n', "              완료로 바꾸기\n")
S["plain"] = {"components/OrderAdmin.tsx": plain}

noinv = sub(OA, FIXED, "")
noinv = sub(noinv, 'import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";', 'import { useMutation, useQuery } from "@tanstack/react-query";')
noinv = sub(noinv, "  const queryClient = useQueryClient();\n", "")
S["noinv"] = {"components/OrderAdmin.tsx": noinv}

S["block"] = {"components/OrderAdmin.tsx": sub(OA, FIXED, '    onSuccess: () => {\n      queryClient.invalidateQueries({ queryKey: ["orders"] });\n    },\n')}
S["wrongkey"] = {"components/OrderAdmin.tsx": sub(OA, FIXED, FIXED.replace('["orders"]', '["order"]'))}

iserr = sub(OA, '  return (\n    <ul className="mt-6 space-y-3">\n',
            '  return (\n    <ul className="mt-6 space-y-3">\n'
            '      {mutation.isError && (\n'
            '        <li className="text-lg font-bold text-red-700">\n'
            '          {mutation.variables}번 주문을 바꾸지 못했어요. 새로고침해 보세요\n'
            '        </li>\n'
            '      )}\n')
S["iserror"] = {"components/OrderAdmin.tsx": iserr}

S["stale0"] = {"app/providers.tsx": sub(PROV, "staleTime: 60 * 1000,", "staleTime: 0,")}

S["noprefetch"] = {"app/admin/orders/page.tsx": '''import type { Metadata } from "next";
import OrderAdmin from "@/components/OrderAdmin";

export const metadata: Metadata = {
  title: "주문 관리",
  robots: {
    index: false,
  },
};

export default function AdminOrdersPage() {
  return (
    <main className="p-10">
      <h1 className="text-4xl font-bold text-amber-900">주문 관리</h1>
      <OrderAdmin />
    </main>
  );
}
'''}
fo = sub(PAGE, 'import { getOrders } from "@/data/orders";', 'import { fetchOrders } from "@/lib/order-api";')
S["fetchorders"] = {"app/admin/orders/page.tsx": sub(fo, "queryFn: getOrders,", "queryFn: fetchOrders,")}
S["keymismatch"] = {"app/admin/orders/page.tsx": sub(PAGE, 'queryKey: ["orders"],', 'queryKey: ["admin-orders"],')}
S["noloading"] = {".delete": "app/admin/orders/loading.tsx\n"}   # demo.js removes the files listed in .delete

for name, files in S.items():
    os.makedirs(os.path.join(OUT, name), exist_ok=True)
    for p_, body in files.items():
        full = os.path.join(OUT, name, p_)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        open(full, "w", encoding="utf8").write(body)
print(len(S), "states")
