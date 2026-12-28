# 꺼져 있던 서버가 켜져서 첫 답을 줄 때까지 몇 초 걸리는지 재요.
start=$(date +%s%N)
docker run -d --rm --name cold -p 8001:8080 -e PORT=8080 visits > /dev/null
until curl -s -o /dev/null http://localhost:8001/; do sleep 0.05; done
echo "첫 답까지 $(( ($(date +%s%N) - start) / 1000000 ))밀리초"
start=$(date +%s%N)
curl -s -o /dev/null http://localhost:8001/
echo "두 번째 답 $(( ($(date +%s%N) - start) / 1000000 ))밀리초"
docker stop cold > /dev/null
