#!/bin/bash
# 개발 환경 점검. 있는지 보기만 해요. 설치하거나 파일을 고치는 줄은 없어요.
# 실행: bash check.sh

missing=0 # 빠진 개수

show() {
  printf '  %s  %-10s %s\n' "$1" "$2" "$3"
  [ "$1" = "있음" ] || missing=$((missing + 1))
}
has() { command -v "$1" > /dev/null 2>&1; }

echo "[첫날] Git과 VS Code"

# 새 Mac에는 이름만 있는 git이 들어 있어요. 그대로 부르면 설치 창이 떠서 먼저 확인해요.
git=no
has git && git=yes
if [ "$(uname -s)" = "Darwin" ] && [ "$(command -v git)" = "/usr/bin/git" ]; then
  xcode-select -p > /dev/null 2>&1 || git=no
fi

if [ $git = yes ]; then
  show "있음" "Git" "$(git --version | cut -d ' ' -f 3)"
else
  show "없음" "Git" "실습 1에서 준비해요"
fi

if has code; then
  show "있음" "VS Code" "$(code --version 2> /dev/null | head -1)"
elif [ -d "/Applications/Visual Studio Code.app" ]; then
  show "있음" "VS Code" "응용 프로그램 폴더에 있어요"
else
  show "없음" "VS Code" "실습 2에서 준비해요"
fi
first=$missing

echo
echo "[첫 push 전] 터미널과 Git 2강"

# 이름과 메일은 적었는지만 봐요. 화면에 찍지 않아요.
if [ $git = yes ] && [ -n "$(git config --global user.name)" ] && [ -n "$(git config --global user.email)" ]; then
  show "있음" "user.name" "이름과 메일을 적어 뒀어요"
else
  show "없음" "user.name" "실습 3에서 준비해요"
fi

gcm=""
[ $git = yes ] && gcm=$(git credential-manager --version 2> /dev/null | cut -d '+' -f 1)
if [ -n "$gcm" ]; then
  show "있음" "GCM" "$gcm"
else
  show "없음" "GCM" "실습 3에서 준비해요"
fi

echo
echo "[나중에] 적힌 강의를 시작하기 전까지"

if has uv; then
  show "있음" "uv" "$(uv --version | cut -d ' ' -f 2)"
else
  show "없음" "uv" "터미널과 Git 10강에서 설치해요"
fi

# gh는 부를 때 사용 기록을 남겨요. 그 기능을 끄고 버전만 물어요.
if has gh; then
  show "있음" "gh" "$(GH_TELEMETRY=0 gh --version | head -1 | cut -d ' ' -f 3)"
else
  show "없음" "gh" "터미널과 Git 12강에서 설치해요"
fi

if has node; then
  show "있음" "Node" "$(node -v)"
else
  show "없음" "Node" "자바스크립트 1강에서 설치해요"
fi

# Mac의 nvm은 .nvm 폴더와, 그 폴더를 부르는 .zshrc의 줄이 둘 다 있어야 켜져요.
if has nvm; then
  show "있음" "nvm" "nvm 명령이 있어요"
elif [ ! -s "$HOME/.nvm/nvm.sh" ]; then
  show "없음" "nvm" "React 1강 전까지, 실습 5"
elif grep -qs "nvm.sh" "$HOME/.zshrc" "$HOME/.zprofile"; then
  show "있음" "nvm" ".zshrc에 부르는 줄이 있어요"
else
  show "없음" "nvm" ".nvm 폴더만 있고 .zshrc에 줄이 없어요, 실습 5"
fi

java=$(java -version 2>&1 | grep "version" | head -1 | cut -s -d '"' -f 2)
if [ -z "$java" ]; then
  show "없음" "JDK" "Firebase 1강 전까지, 실습 6"
elif [ "${java%%.*}" -lt 25 ]; then
  show "낮음" "JDK" "지금 $java, 25 이상이 필요해요, 실습 6"
else
  show "있음" "JDK" "$java"
fi

echo
if [ $first != 0 ]; then
  echo "첫날 준비에서 ${first}개가 빠졌어요. [첫날]의 없음부터 채워요."
elif [ $missing != 0 ]; then
  echo "첫날 준비가 끝났어요. 나머지는 적힌 강의 전에 채워요."
else
  echo "모두 준비됐어요."
fi
