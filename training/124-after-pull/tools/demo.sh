#!/usr/bin/env bash
# Runs every command the deck "pull 받은 뒤 프로젝트가 안 돌아갈 때" shows, in a throwaway folder, and
# writes the real output to tools/demo-output.txt (gen.py copies lines from it).
#
# What it builds: a bare repo that stands in for https://github.com/kim/cafe-app.git, kim's clone made
# with create-next-app, and clones for lee and park. Teammates push four changes one by one
# (zustand, TanStack Query, the menu server address in .env.example, .nvmrc and engines) and kim
# pulls each time and runs what the slides show.
#
# Needs network access to registry.npmjs.org. Nothing is installed outside the temp folder:
# npm 11.21.3 (the course's npm) goes into the temp folder too. Node.js is whatever `node` is.
# Usage (from this folder's parent): bash tools/demo.sh
set -u
HERE=$(cd "$(dirname "$0")" && pwd)
OUTF="$HERE/demo-output.txt"
NEXTV=16.5.3
NPMV=11.21.3

W=$(mktemp -d)
DEV_PID=""
SRV_PIDS=""
cleanup() {
  [ -n "$DEV_PID" ] && kill -TERM -- -"$DEV_PID" 2>/dev/null
  for p in $SRV_PIDS; do kill "$p" 2>/dev/null; done
  sleep 1
  rm -rf "$W"
}
trap cleanup EXIT

export HOME=$W/home GIT_CONFIG_NOSYSTEM=1 NEXT_TELEMETRY_DISABLED=1 NO_COLOR=1 FORCE_COLOR=0
export npm_config_cache=$W/npm-cache npm_config_update_notifier=false
[ -f /root/.ccr/ca-bundle.crt ] && export NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt
mkdir -p "$HOME/practice" "$W/lee" "$W/park"
BARE=$W/remote/cafe-app.git

# ---------- setup (not shown) ----------
npm install -g --prefix "$W/npm11" "npm@$NPMV" > /dev/null 2>&1
export PATH=$W/npm11/bin:$PATH
git config --global init.defaultBranch main
git config --global pull.rebase false
git config --global user.name kim
git config --global user.email kim@example.com
git config --global url."$BARE".insteadOf https://github.com/kim/cafe-app.git
git init -q --bare "$BARE"

say() { echo; echo "== $*"; }
run() { echo; echo "\$ $*"; eval "$@" 2>&1; }
dev_start() {   # $1 log file; npm run dev in its own process group
  setsid npm run dev > "$1" 2>&1 < /dev/null &
  DEV_PID=$!
  for _ in $(seq 1 120); do grep -q -e "Ready in" -e "already running" "$1" && break; sleep 0.5; done
}
dev_hit() { curl --noproxy '*' -s -o /dev/null -w "(curl: HTTP %{http_code})\n" --max-time 180 "http://localhost:${1:-3000}/"; sleep 2; }
dev_stop() { [ -n "$DEV_PID" ] && kill -TERM -- -"$DEV_PID" 2>/dev/null; wait "$DEV_PID" 2>/dev/null; DEV_PID=""; sleep 2; }
show_dev() { echo; echo "\$ npm run dev"; cat "$1"; }

# kim makes the project with create-next-app and pushes it
cd "$HOME/practice"
npx -y "create-next-app@$NEXTV" cafe-app --yes > /dev/null 2>&1
cd cafe-app
cat > app/page.tsx <<'EOF'
export default function Home() {
  return (
    <main className="p-8">
      <h1 className="text-3xl font-bold">우리 카페</h1>
    </main>
  );
}
EOF
git add app/page.tsx
git commit -q -m "feat: 우리 카페 첫 화면"
git remote add origin https://github.com/kim/cafe-app.git
git push -q origin main 2>/dev/null

clone_as() {   # $1 name, $2 parent folder
  (cd "$2" && git clone -q https://github.com/kim/cafe-app.git 2>/dev/null && cd cafe-app &&
   git config user.name "$1" && git config user.email "$1@example.com" && npm install > /dev/null 2>&1)
}
clone_as lee "$W/lee"
clone_as park "$W/park"
LEE=$W/lee/cafe-app
PARK=$W/park/cafe-app
KIM=$HOME/practice/cafe-app

# ---------- scene 1: lee adds zustand ----------
cd "$LEE"
npm install zustand > /dev/null 2>&1
mkdir -p stores components
cat > stores/cart-store.ts <<'EOF'
import { create } from "zustand";

type CartState = {
  count: number;
  add: () => void;
};

export const useCartStore = create<CartState>((set) => ({
  count: 0,
  add: () => set((s) => ({ count: s.count + 1 })),
}));
EOF
cat > components/CartCount.tsx <<'EOF'
"use client";

import { useCartStore } from "@/stores/cart-store";

export default function CartCount() {
  const count = useCartStore((s) => s.count);
  return <span>장바구니 {count}</span>;
}
EOF
cat > app/page.tsx <<'EOF'
import CartCount from "@/components/CartCount";

export default function Home() {
  return (
    <main className="p-8">
      <h1 className="text-3xl font-bold">우리 카페</h1>
      <CartCount />
    </main>
  );
}
EOF
git add package.json package-lock.json stores/cart-store.ts components/CartCount.tsx app/page.tsx
git commit -q -m "feat: 헤더에 장바구니 개수 표시"
git push -q origin main

{
say "scene 1: kim pulls lee's zustand change"
cd "$KIM"
run node -v
run npm -v
run git pull origin main
run 'git diff --stat HEAD@{1}'
run 'git diff HEAD@{1} -- package.json'
dev_start "$W/dev1.log"; dev_hit; dev_stop
show_dev "$W/dev1.log"
run ls node_modules/zustand
run npm install
run ls node_modules/zustand
dev_start "$W/dev2.log"; dev_hit; dev_stop
show_dev "$W/dev2.log"

say "scene 1b: npm ci"
run npm ci
say "scene 1c: package.json changed by hand, lock not updated"
cp package.json "$W/pkg.bak"
node -e 'const f="package.json",p=require("./"+f);p.dependencies.dayjs="^1.11.20";require("fs").writeFileSync(f,JSON.stringify(p,null,2)+"\n")'
run git diff package.json
run npm ci
run npm install
run git status --short
cp "$W/pkg.bak" package.json
git restore package-lock.json
npm install > /dev/null 2>&1
} > "$OUTF.tmp" 2>&1

# ---------- scene 2: lock conflict (kim dayjs on feature/open-date, lee TanStack Query merged into main) ----------
cd "$KIM"
git checkout -q -b feature/open-date
npm install dayjs > /dev/null 2>&1
cat > components/OpenDate.tsx <<'EOF'
import dayjs from "dayjs";

export default function OpenDate() {
  return <p>{dayjs("2026-12-01").format("YYYY.MM.DD")} 오픈</p>;
}
EOF
cat > app/page.tsx <<'EOF'
import CartCount from "@/components/CartCount";
import OpenDate from "@/components/OpenDate";

export default function Home() {
  return (
    <main className="p-8">
      <h1 className="text-3xl font-bold">우리 카페</h1>
      <OpenDate />
      <CartCount />
    </main>
  );
}
EOF
git add package.json package-lock.json components/OpenDate.tsx app/page.tsx
git commit -q -m "feat: 오픈 날짜 표시"

cd "$LEE"
npm install @tanstack/react-query > /dev/null 2>&1
cat > components/QueryProvider.tsx <<'EOF'
"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

export default function QueryProvider({ children }: { children: React.ReactNode }) {
  const [client] = useState(() => new QueryClient());
  return <QueryClientProvider client={client}>{children}</QueryClientProvider>;
}
EOF
git add package.json package-lock.json components/QueryProvider.tsx
git commit -q -m "feat: TanStack Query Provider 추가"
git push -q origin main

{
say "scene 2: kim pulls with no pull.rebase setting"
cd "$KIM"
printf '[user]\n\tname = kim\n\temail = kim@example.com\n[url "%s"]\n\tinsteadOf = https://github.com/kim/cafe-app.git\n' "$BARE" > "$W/no-pull-config"
run "GIT_CONFIG_GLOBAL=$W/no-pull-config git pull origin main"
say "scene 2: kim pulls (pull.rebase false)"
run git config --global pull.rebase
run git pull origin main
run git status
echo; echo "\$ sed -n 12,22p package.json"; sed -n 12,22p package.json
echo; echo "\$ grep -n -m 3 -e '<<<<<<<' -e '=======' -e '>>>>>>>' package-lock.json"; grep -n -m 3 -e '<<<<<<<' -e '=======' -e '>>>>>>>' package-lock.json
echo; echo "\$ grep -c '<<<<<<<' package-lock.json"; grep -c '<<<<<<<' package-lock.json
echo; echo "\$ sed -n 8,17p package-lock.json"; sed -n 8,17p package-lock.json
run npm run dev
# kim keeps both lines in package.json by hand
node -e '
const fs=require("fs");let s=fs.readFileSync("package.json","utf8");
s=s.replace(/<<<<<<< HEAD\n([\s\S]*?)=======\n([\s\S]*?)>>>>>>> [^\n]*\n/,(m,a,b)=>{const lines=[...new Set((b+a).split("\n").filter(Boolean))];return lines.sort().join("\n")+"\n";});
fs.writeFileSync("package.json",s);'
echo; echo "(kim edits package.json by hand: keeps both lines)"
echo; echo "\$ sed -n 12,18p package.json"; sed -n 12,18p package.json
run git restore --theirs package-lock.json
echo; echo "\$ grep -c '<<<<<<<' package-lock.json"; grep -c '<<<<<<<' package-lock.json
echo; echo "\$ grep -c '\"node_modules/dayjs\"' package-lock.json"; grep -c '"node_modules/dayjs"' package-lock.json
run npm install
echo; echo "\$ grep -c '\"node_modules/dayjs\"' package-lock.json"; grep -c '"node_modules/dayjs"' package-lock.json
run git add package.json package-lock.json
run git commit -m '"fix: package-lock.json 충돌 해결"'
run git push origin feature/open-date
} >> "$OUTF.tmp" 2>&1
# stands in for merging kim's PR, so main keeps the same commit
git push -q origin feature/open-date:main 2>/dev/null
git checkout -q main
git pull -q origin main

# ---------- scene 3: park moves the menu server address to .env.example ----------
mkdir -p "$W/cafe-server/api"
printf '[\n  { "id": 1, "name": "아메리카노", "price": 4500 },\n  { "id": 2, "name": "카페라테", "price": 5000 }\n]\n' > "$W/cafe-server/api/menus.json"
python3 -m http.server --directory "$W/cafe-server" 8000 > /dev/null 2>&1 &
SRV_PIDS="$SRV_PIDS $!"
cd "$PARK"
git pull -q origin main 2>/dev/null
npm install > /dev/null 2>&1
mkdir -p data
cat > data/menus.ts <<'EOF'
export type Menu = { id: number; name: string; price: number };

export async function getMenus(): Promise<Menu[]> {
  "use cache";
  const res = await fetch(`${process.env.MENU_API_URL}/api/menus.json`);
  return res.json();
}
EOF
cat > app/page.tsx <<'EOF'
import CartCount from "@/components/CartCount";
import OpenDate from "@/components/OpenDate";
import { getMenus } from "@/data/menus";

export default async function Home() {
  const menus = await getMenus();
  return (
    <main className="p-8">
      <h1 className="text-3xl font-bold">우리 카페</h1>
      <OpenDate />
      <CartCount />
      <ul>
        {menus.map((m) => (
          <li key={m.id}>
            {m.name} {m.price}원
          </li>
        ))}
      </ul>
    </main>
  );
}
EOF
printf 'MENU_API_URL=http://localhost:8000\n' > .env.example
printf 'MENU_API_URL=http://localhost:8000\n' > .env.local
printf '\n!.env.example\n' >> .gitignore
git add data/menus.ts app/page.tsx .env.example .gitignore
git commit -q -m "feat: 메뉴를 메뉴 서버에서 받기"
git push -q origin main

{
say "scene 3: kim pulls park's change"
cd "$KIM"
run git pull origin main
run git diff HEAD@{1} -- .env.example
run ls -a
dev_start "$W/dev3.log"; dev_hit; sleep 1
show_dev "$W/dev3.log"
say "scene 3b: .env.local made while the dev server runs"
run cp .env.example .env.local
run cat .env.local
sleep 3; dev_hit; sleep 1
echo; echo "(dev server log after cp, same terminal)"; cat "$W/dev3.log"
dev_stop
say "scene 3c: restart"
dev_start "$W/dev4.log"; dev_hit
show_dev "$W/dev4.log"
echo; echo "\$ curl -s localhost:3000 | grep -o '아메리카노[^<]*'"; curl --noproxy '*' -s http://localhost:3000/ | grep -o '아메리카노[^<]*' | head -1
dev_stop
run git status --short
} >> "$OUTF.tmp" 2>&1

# ---------- scene 4: lee pins Node 26 (.nvmrc and engines) ----------
cd "$LEE"
git pull -q origin main 2>/dev/null
printf '26\n' > .nvmrc
node -e 'const f="package.json",p=require("./"+f);const o={};for(const k of Object.keys(p)){o[k]=p[k];if(k==="private")o.engines={node:">=26"};}require("fs").writeFileSync(f,JSON.stringify(o,null,2)+"\n")'
git add .nvmrc package.json
git commit -q -m "chore: Node 26으로 맞추기"
git push -q origin main

{
say "scene 4: kim pulls the Node pin"
cd "$KIM"
run git pull origin main
run cat .nvmrc
run 'sed -n 1,8p package.json'
run node -v
run npm install
run npm ci
dev_start "$W/dev5.log"; dev_hit; dev_stop
show_dev "$W/dev5.log"
say "scene 4b: engine-strict in .npmrc"
run "printf 'engine-strict=true\n' > .npmrc"
run npm install
rm -f .npmrc

say "scene 5: port 3000 taken by another program"
python3 -m http.server --directory "$W" 3000 > /dev/null 2>&1 &
SRV_PIDS="$SRV_PIDS $!"
sleep 1
dev_start "$W/dev6.log"; dev_hit 3001; dev_stop
show_dev "$W/dev6.log"
say "scene 5b: same project started twice"
dev_start "$W/dev7.log"; dev_hit 3001
P1=$DEV_PID
dev_start "$W/dev8.log"; sleep 8
show_dev "$W/dev8.log"
kill -TERM -- -"$DEV_PID" 2>/dev/null; DEV_PID=$P1; dev_stop

say "scene 6: .next is a cache"
run 'du -sh .next'
run rm -rf .next
run 'ls -a | grep next'
dev_start "$W/dev9.log"; dev_hit 3001; dev_stop
show_dev "$W/dev9.log"
run 'du -sh .next'
} >> "$OUTF.tmp" 2>&1

# real paths -> what a student sees (temp folder -> /Users/kim, bare repo -> GitHub address)
sed -e "s#$BARE#https://github.com/kim/cafe-app.git#g" \
    -e "s#${BARE%.git}#https://github.com/kim/cafe-app#g" \
    -e "s#$HOME#/Users/kim#g" -e "s#$W#/tmp/demo#g" -e 's/\x1b\[[0-9;?]*[A-Za-z]//g' "$OUTF.tmp" > "$OUTF"
rm -f "$OUTF.tmp"
echo "node $(node -v), npm $(npm -v), next $NEXTV -> $OUTF"
