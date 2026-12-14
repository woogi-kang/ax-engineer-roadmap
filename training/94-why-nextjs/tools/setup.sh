#!/usr/bin/env bash
# Makes the two projects the deck compares, the way the class made them (needs Node 26 first in PATH):
#   /tmp/work/my-cafe     Vite + React + Tailwind (81, 84) with the menu app of 93 (fetch, loading, error) and the proxy of 92
#   /tmp/work/next-cafe   create-next-app 16.5.1 --yes (95 makes it the same way) with the same menu page in app/page.tsx
#   /tmp/work/cafe-server api/menus.json, served by `python3 -m http.server 8000` (92)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
W=/tmp/work
mkdir -p $W && cd $W
if [ ! -d my-cafe ]; then
  npm create -y vite@latest my-cafe -- --template react-ts --no-interactive
  (cd my-cafe && npm install && npm install tailwindcss @tailwindcss/vite)
fi
rm -rf my-cafe/src/App.css my-cafe/src/assets
cp -r "$HERE/vite/." my-cafe/
if [ ! -d next-cafe ]; then
  npx -y create-next-app@16.5.1 next-cafe --yes
fi
rm -f next-cafe/app/page.module.css
cp -r "$HERE/next/." next-cafe/
rm -rf cafe-server && cp -r "$HERE/cafe-server" cafe-server
