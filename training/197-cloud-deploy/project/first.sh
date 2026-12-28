# 꺼져 있던 서버가 켜져서 첫 답을 줄 때까지 몇 밀리초 걸리는지 재요.
now() { perl -MTime::HiRes=time -e 'printf "%d", time * 1000'; }
start=$(now)
docker run -d --rm --name cold -p 8001:8080 -e PORT=8080 visits > /dev/null
tries=0
until curl -s -o /dev/null http://localhost:8001/; do
  tries=$((tries + 1))
  if [ "$tries" -gt 600 ]; then echo "30초가 지나도 답이 없어요. docker logs cold를 봐요."; exit 1; fi
  sleep 0.05
done
echo "첫 답까지 $(($(now) - start))밀리초"
start=$(now)
curl -s -o /dev/null http://localhost:8001/
echo "두 번째 답 $(($(now) - start))밀리초"
docker stop cold > /dev/null
