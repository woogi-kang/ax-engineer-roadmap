#!/bin/bash
# 192강 README와 덱의 출력 칸을 실제로 실행해서 만들어요. Docker와 OpenSSH 클라이언트가 필요해요.
#
#     bash tools/demo.sh
#
# 빈 HOME 폴더에서 돌려서 내 ~/.ssh는 건드리지 않아요. 2222, 8080 포트를 쓰고, 끝나면 컨테이너를 지워요. 경로는 /Users/kim으로 바꿔 적어요.
# 결과는 tools/out/204-NN.txt에 저장해요. 서버 지문처럼 돌릴 때마다 달라지는 값은 그대로 둬요.
set -u
cd "$(dirname "$0")/.."
LESSON=$PWD OUT=$PWD/tools/out
export HOME; HOME=$(mktemp -d)
# ssh는 HOME이 아니라 계정의 홈을 읽어요. 임시 폴더의 설정을 읽게 감싸요.
mkdir -p "$HOME/bin" "$HOME/.ssh"; chmod 700 "$HOME/.ssh"
for c in ssh scp; do
  printf '#!/bin/sh\nexec /usr/bin/%s -F "$HOME/.ssh/config" -o UserKnownHostsFile="$HOME/.ssh/known_hosts" "$@"\n' $c > "$HOME/bin/$c"; chmod +x "$HOME/bin/$c"
done
touch "$HOME/.ssh/config"; export PATH=$HOME/bin:$PATH
C="docker compose -p club-lab -f $LESSON/project/compose.yaml"
clean() { $C down >/dev/null 2>&1; }
wait_ssh() { for _ in $(seq 40); do docker logs club-server 2>&1 | grep -q '\[ls.io-init\] done' && break; sleep 0.5; done; sleep 1; }
serve() { $C up -d >/dev/null 2>&1; wait_ssh; }
save() { sed -e "s#$HOME#/Users/kim#g" > "$OUT/192-$1.txt"; echo "저장 192-$1"; }
clean

ssh-keygen -t ed25519 -f ~/.ssh/club-key -N "" -C "club" 2>&1 | save 01
{ ls -l ~/.ssh/club-key ~/.ssh/club-key.pub | sed "s#$(id -un) $(id -gn)#kim staff#; s#$HOME/##"; echo; cat ~/.ssh/club-key.pub; } | save 02
serve
$C ps --format 'table {{.Name}}\t{{.Ports}}' | save 03

# 처음 접속: 지문을 묻는 줄은 화면(tty)에서만 나와요. script로 가짜 화면을 만들어요.
(sleep 2; echo yes; sleep 2) | timeout 15 script -qec "ssh -p 2222 student@localhost whoami" /dev/null 2>&1 | tr -d '\r' | save 04
ssh -p 2222 -i ~/.ssh/club-key student@localhost whoami 2>&1 | save 05
chmod 644 ~/.ssh/club-key; ssh -p 2222 -i ~/.ssh/club-key student@localhost whoami 2>&1 | save 06; chmod 600 ~/.ssh/club-key

printf 'Host club\n  HostName localhost\n  Port 2222\n  User student\n  IdentityFile ~/.ssh/club-key\n' > ~/.ssh/config
sed -i "s#~/.ssh#$HOME/.ssh#" ~/.ssh/config
{ ssh club hostname; ssh club uptime; } 2>&1 | save 07
{ scp "$LESSON/project/status.sh" club:status.sh; ssh club ls -l status.sh; ssh club sh status.sh; } 2>&1 | save 08

# 터널
ssh -N -L 8080:web:80 club > "$HOME/tun" 2>&1 & T=$!; sleep 2
{ curl -sS --noproxy '*' -m 5 http://localhost:8080; sleep 1; echo "--- 터널을 연 터미널"; cat "$HOME/tun"; } 2>&1 | save 09
kill $T
docker exec club-server sed -i 's/^AllowTcpForwarding no/AllowTcpForwarding yes/' /config/sshd/sshd_config; $C restart -t 2 server >/dev/null; sleep 5
ssh -N -L 8080:web:80 club 2>/dev/null & T=$!; sleep 2
curl -sS --noproxy '*' -m 5 http://localhost:8080 2>&1 | grep '<title>' | save 10
kill $T

# 서버를 새로 만들면 지문이 달라져요.
$C rm -sf server >/dev/null 2>&1; serve
ssh club whoami 2>&1 | save 11
ssh-keygen -R '[localhost]:2222' -f ~/.ssh/known_hosts 2>&1 | save 12
clean; /usr/bin/ssh -V 2>&1 | save 99; rm -rf "$HOME"
