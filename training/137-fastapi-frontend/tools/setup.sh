#!/usr/bin/env bash
# Makes the three projects tools/demo.py runs, in $WORK (default /tmp/l137). Run once; demo.py reuses them.
#   cafe-api   s136 of 131's cafe-api-steps (pyproject.toml, uv.lock), uv sync
#   my-cafe    create-vite 9.4.0 react-ts (React 2강), Tailwind 4.3 (React 5강), src = React 14강's last shape
#              (tools/front/start/my-cafe: 93-react-loading-error/start with its README's steps 1~6 applied)
#   next-cafe  create-next-app 16.5.1 with the recommended defaults (Next.js 2강), app/components/data = Next.js 6강's
#              last shape (tools/front/start/next-cafe, copied from 99's tools/pages/route)
# Needs Node.js 26 and uv on PATH (UV overrides uv).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
WORK="${WORK:-/tmp/l137}"
UV="${UV:-uv}"
export NEXT_TELEMETRY_DISABLED=1
mkdir -p "$WORK"
cd "$WORK"

if [ ! -d cafe-api ]; then
  cp -r "$HERE/../../131-fastapi-first/tools/cafe-api-steps/s136" cafe-api
  touch cafe-api/README.md
  (cd cafe-api && "$UV" sync)
fi

if [ ! -d my-cafe ]; then
  npm create vite@9.4.0 my-cafe -- --template react-ts --no-interactive
  (cd my-cafe && npm install && npm install tailwindcss@4.3 @tailwindcss/vite@4.3)
  rm -rf my-cafe/src/App.css my-cafe/src/assets
fi
rm -rf my-cafe/src/components my-cafe/src/data
cp -r "$HERE/front/start/my-cafe/." my-cafe/

if [ ! -d next-cafe ]; then
  npx --yes create-next-app@16.5.1 next-cafe --yes
  cp next-cafe/app/globals.css next-cafe/app/favicon.ico "$WORK/"
fi
rm -rf next-cafe/app next-cafe/components next-cafe/data
cp -r "$HERE/front/start/next-cafe/." next-cafe/
cp "$WORK/globals.css" "$WORK/favicon.ico" next-cafe/app/
echo "ready: $WORK/{cafe-api,my-cafe,next-cafe}"
