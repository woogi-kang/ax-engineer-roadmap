#!/bin/bash
# Builds pages/react-search and pages/react-cart with Vite (React 19, TypeScript) in /tmp/work and checks them with tsc.
# Needs a Vite react-ts project's node_modules at $NM (81's my-cafe after npm install). Then: node tools/demo.js
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
NM=${NM:-/tmp/work/my-cafe/node_modules}
for app in react-search react-cart; do
  W=/tmp/work/$app
  rm -rf "$W" && mkdir -p "$W"
  cp -r "$HERE/pages/$app/." "$W/"
  ln -s "$NM" "$W/node_modules"
  printf '{"compilerOptions":{"target":"ES2022","lib":["ES2022","DOM"],"module":"ESNext","moduleResolution":"bundler","jsx":"react-jsx","strict":true,"noEmit":true,"skipLibCheck":true},"include":["src"]}\n' > "$W/tsconfig.json"
  printf 'import react from "@vitejs/plugin-react";\nimport { defineConfig } from "vite";\nexport default defineConfig({ plugins: [react()] });\n' > "$W/vite.config.ts"
  (cd "$W" && npx tsc -p . && echo "$app: tsc ok" && npx vite build 2>&1 | grep -E "index-.*js")
  sed -i 's#"/style.css"#"style.css"#; s#"/assets#"assets#g' "$W/dist/index.html"
done
