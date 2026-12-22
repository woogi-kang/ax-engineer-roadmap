#!/bin/bash
# Runs every prompt of the deck with the real `claude` and keeps only the final replies.
# Needs: a logged-in claude, python3 and Chrome. Usage: DEMO_DIR=/tmp/logo-demo bash tools/demo.sh
# Logos differ on every run, so the files in tools/assets come from one run (2026-12-22, Claude Code 2.1.355).
# To run it like the class does, copy a Next.js project into $DEMO_DIR/my-team-app first.
set -e
DEMO_DIR=${DEMO_DIR:-/tmp/logo-demo}
TOOLS=("Bash(python3 *)" "Bash(ls *)" "Bash(cat *)" "Bash(mkdir *)" "Bash(cp *)" Skill Read Write Edit)
mkdir -p "$DEMO_DIR/plain" "$DEMO_DIR/briefonly" "$DEMO_DIR/my-team-app/brand" "$DEMO_DIR/out"

# A nested claude inherits CLAUDE_* from a cloud session and then ignores project settings. Keep only the login.
KEEP='OAUTH|SESSION_INGRESS|ACCOUNT_UUID|ORGANIZATION_UUID|USER_EMAIL|CONFIG_DIR'
for v in $(env | grep -oE '^CLAUDE[A-Z_]*' | grep -vE "$KEEP" | sort -u); do unset "$v"; done

# ask <name> <folder> <session to continue, or -> <prompt>
ask() {
  local from=()
  [ "$3" = "-" ] || from=(--resume "$3" --fork-session)
  (cd "$DEMO_DIR/$2" && claude -p "${from[@]}" --model sonnet --permission-mode acceptEdits --output-format json \
    --allowedTools "${TOOLS[@]}" -- "$4" < /dev/null > "$DEMO_DIR/out/$1.json")
  python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['result'])" "$DEMO_DIR/out/$1.json" > "$DEMO_DIR/out/$1.md"
  cp -r "$DEMO_DIR/$2" "$DEMO_DIR/out/$1-files"
  echo "== $1"; cat "$DEMO_DIR/out/$1.md"
}
sid() { python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['session_id'])" "$DEMO_DIR/out/$1.json"; }

cat > "$DEMO_DIR/my-team-app/brand/brief.md" <<'MD'
# 브리프
- 이름: 모임콕
- 하는 일: 친구들이 모일 날짜를 정해 주는 앱
- 쓰는 사람: 단톡방에서 약속을 잡는 20~30대
- 느낌: 가벼운, 또렷한, 다정한
- 피할 것: 달력 그림, 말풍선
- 쓸 곳: 브라우저 탭, 공유 카드, 발표 자료
MD
cp "$DEMO_DIR/my-team-app/brand/brief.md" "$DEMO_DIR/briefonly/"

# Slides 3 and 4: before the skill is installed
ask plain plain - "모임콕 로고 만들어 줘."
ask briefonly briefonly - "brief.md를 읽고 우리 서비스 로고를 만들어 줘. 서로 다른 종류로 시안 세 개를 흑백 SVG로 만들고 멈춰 줘."

# Slide 16, left: the same request as "questions" below, still without the skill
mkdir -p "$DEMO_DIR/noskill/brand" && cp "$DEMO_DIR/my-team-app/brand/brief.md" "$DEMO_DIR/noskill/brand/"
ask noskill noskill - "brand/brief.md를 읽고 우리 서비스 로고를 brand 폴더에 만들어 줘. 빠진 정보가 있으면 먼저 물어봐 줘. 서로 다른 종류로 시안 세 개를 흑백으로 보여 주고 멈춰 줘."

# Slide 18
claude plugin marketplace add kaankiziltug/logo-design-skill
claude plugin install logo-design@logo-design-skill
claude plugin details logo-design@logo-design-skill

# Slides 16 (right) and 19 to 21
ask questions my-team-app - "brand/brief.md를 읽고 우리 서비스 로고를 brand 폴더에 만들어 줘. 빠진 정보가 있으면 먼저 물어봐 줘. 서로 다른 종류로 시안 세 개를 흑백으로 보여 주고 멈춰 줘."
ask concepts my-team-app "$(sid questions)" "1번은 (가)야. 각자 되는 날을 콕콕 찍으면 가장 많이 겹치는 날을 알려 줘. 2번은 한글 이름만 쓸게. 3번은 네가 말한 대로 해 줘."

# Slide 24, both from the same concepts
ask vague my-team-app "$(sid concepts)" "C로 할게. 더 예쁘게 고쳐 줘."
ask fix my-team-app "$(sid concepts)" "C로 할게. 그런데 ㅋ이 아니라 ㄱ이나 숫자 7로 읽혀. 가운데 점을 짧은 가로획으로 바꿔서 ㅋ으로 읽히게 해 줘. 획 굵기와 둥근 끝은 그대로 두고, 고치기 전과 후를 16px, 32px, 128px로 나란히 보여 줘."

# The first logo's files. The deck no longer shows them, but slide 35 uses the clipped end it had
ask kit my-team-app "$(sid fix)" "이 모양으로 확정할게. 이름은 A처럼 ㅗ에 점을 찍은 글자로 붙여 줘. 대표색 하나와 보조색 하나를 고르고 이유를 말해 줘. 화면 글꼴은 Pretendard로 할게. brand/kit 폴더에 로고 SVG(흰 바탕용, 어두운 바탕용), 파비콘, icon.png(512x512), opengraph-image.png(1200x630)를 만들어 줘. 마지막으로 색, 글꼴, 로고 둘레 여백, 하지 말 것을 한 쪽짜리 brand/kit/brand.md로 정리해 줘."
ask clip my-team-app "$(sid kit)" "brand/kit/logo-light.svg를 크게 열어 보니 ㅋ 꼬리의 둥근 아래 끝이 잘려 있어. logo-light.svg와 logo-dark.svg 모두 잘리지 않게 고쳐 줘. 모양과 색은 그대로 둬."

# Slide 26: ask again with a direction and a real font (npm install pretendard in my-team-app first)
ask redo my-team-app - "brand/brief.md를 읽고 로고 시안을 brand 폴더에 새로 만들어 줘.
방향은 흑백에 가깝게, 차분하고 세련되게. 굵은 도형 하나에 포인트 색 하나만 써 줘.
이름은 손으로 그리지 말고 node_modules/pretendard에 있는 글꼴을 도형(path)으로 바꿔 줘.
이 방향으로 서로 다른 시안 두 개를 앱 아이콘과 가로 로고까지 만들고 멈춰 줘."

# Slides 27 to 30: the twelve options and the files of number 10 came from --model opus with free fonts in brand/fonts.
# The six directions and the exact prompts are in tools/demo-output.md.
