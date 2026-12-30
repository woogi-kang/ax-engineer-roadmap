#!/usr/bin/env bash
# Makes the three projects tools/demo.py runs, in $WORK (default /tmp/l137). Run once; demo.py reuses them.
#   shop-api   s136 of 131's shop-api-steps (pyproject.toml, uv.lock), uv sync
#   my-shop    create-vite 9.4.0 react-ts (React 2강), Tailwind 4.3 (React 5강), src = React 14강's last shape
#              (start/my-shop: 93-react-loading-error/start with its README's steps 1~6 applied, renamed to the shop)
#   next-shop  create-next-app 16.5.1 with the recommended defaults (Next.js 2강), app/components/data = Next.js 6강's
#              last shape (start/next-shop, copied from 99's tools/pages/route and renamed to the shop)
# Needs Node.js 26 and uv on PATH (UV overrides uv).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-/tmp/l137}"
UV="${UV:-uv}"
export NEXT_TELEMETRY_DISABLED=1
mkdir -p "$WORK"
cd "$WORK"

if [ ! -d shop-api ]; then
  cp -r "$HERE/../../131-fastapi-first/tools/shop-api-steps/s136" shop-api
  touch shop-api/README.md
  (cd shop-api && "$UV" sync)
fi

if [ ! -d my-shop ]; then
  npm create vite@9.4.0 my-shop -- --template react-ts --no-interactive
  (cd my-shop && npm install && npm install tailwindcss@4.3 @tailwindcss/vite@4.3)
  rm -rf my-shop/src/App.css my-shop/src/assets
fi
rm -rf my-shop/src/components my-shop/src/data
cp -r "$HERE/../start/my-shop/." my-shop/

if [ ! -d next-shop ]; then
  npx --yes create-next-app@16.5.1 next-shop --yes
  cp next-shop/app/globals.css next-shop/app/favicon.ico "$WORK/"
fi
rm -rf next-shop/app next-shop/components next-shop/data
cp -r "$HERE/../start/next-shop/." next-shop/
cp "$WORK/globals.css" "$WORK/favicon.ico" next-shop/app/
echo "ready: $WORK/{shop-api,my-shop,next-shop}"
