#!/usr/bin/env bash
# FastAPI 강의 하나의 tools/demo를 러너에서 다시 돌려요. bash run_demo.sh 131
set -x
n=$1; R=$PWD; T=$R/training; D=$(ls -d $T/$n-*); cd "$D"
export ONLY_SHOTS=1
export NO_COLOR=1 LC_ALL=C.UTF-8 LANG=C.UTF-8; unset CI GITHUB_ACTIONS
export UV=/usr/local/bin/uv UV_PYTHON=3.15.3 NODE=/usr/local/bin/node
PGD() { docker run --name $1 -e POSTGRES_PASSWORD=cafe1234 $PGX -p $2:5432 -d postgres:18; for i in $(seq 40); do docker exec $1 pg_isready -h 127.0.0.1 -U postgres && break; sleep 1; done; shift 2; for b in "$@"; do docker exec $1 true 2>/dev/null; done; }
RD() { docker run --name $1 -p $2:6379 -d redis:8; }
db() { for b in "${@:2}"; do docker exec $1 createdb -U postgres $b; done; }
bash $T/131-fastapi-first/tools/shop-api-steps/make_repo.sh /home/claude/w/shop-api >/dev/null
export SHOP_REF=/home/claude/w/shop-api SHOP_API=/home/claude/w/shop-api SHOP_API_REPO=/home/claude/w/shop-api SHOP_REPO=/home/claude/w/shop-api
export PG_CONTAINER=my-pg PG_PORT=5432 REDIS_CONTAINER=my-redis REDIS_PORT=6379
need() { npm install -g prettier@3 >/dev/null 2>&1; }
case $n in
129) bash tools/demo.sh ;;
130|131|132|135) need; mkdir -p $HOME/.cache/uv; sudo mkdir -p /root/.cache /root/.local/share/uv; sudo chmod 755 /root /root/.cache /root/.local /root/.local/share; sudo ln -sfn $HOME/.cache/uv /root/.cache/uv; sudo rm -rf /root/.local/share/uv/python; sudo ln -sfn $HOME/.local/share/uv/python /root/.local/share/uv/python; python3 tools/demo.py ;;
133|134) need; python3 tools/demo.py setup && python3 tools/demo.py run ;;
136|189|190|191|204|205|206) PGD my-pg 5432; db my-pg shop_demo shop_test; RD my-redis 6379; [ $n = 206 ] && { npm install --prefix /tmp/jsdom jsdom >/dev/null; export NODE_JSDOM=/tmp/jsdom/node_modules; }
   npm install --prefix /tmp/pw playwright >/dev/null 2>&1; (cd /tmp/pw && npx playwright install --with-deps chromium >/dev/null 2>&1); export NODE_PATH=/tmp/pw/node_modules
   python3 tools/demo.py ;;
137) PGD my-pg 5432; db my-pg shop_demo; bash tools/setup.sh && python3 tools/demo.py ;;
178) export PGX='-e POSTGRES_HOST_AUTH_METHOD=trust'; PGD my-pg 5432; db my-pg shop_demo; PSQL=$(which psql) PGPASSWORD=cafe1234 python3 tools/demo.py /tmp/retry 5432 ;;
207|208|209|214|215|216) PGD my-pg 5432; db my-pg shop_demo shop_test; RD my-redis 6379; python3 -m pip install -q --break-system-packages pillow; API_PORT=8064 python3 tools/demo.py ;;
217) PGD my-pg 5432; db my-pg shop_demo shop_test; RD my-redis 6379
   docker run -d -p 55500:5000 --name reg registry:3; gh release download -R nektos/act -p 'act_Linux_x86_64.tar.gz' -D /tmp && tar xzf /tmp/act_Linux_x86_64.tar.gz -C /tmp act; export ACT=/tmp/act REGISTRY=localhost:55500 ACT_RUNNER=lab/runner
   printf 'FROM ubuntu:24.04\nRUN apt-get update && apt-get install -y postgresql-client docker.io git curl ca-certificates nodejs openssl\nCOPY uv /usr/local/bin/uv\n' > /tmp/Dockerfile; cp /usr/local/bin/uv /tmp/uv; docker build -q -t lab/runner -f /tmp/Dockerfile /tmp; python3 tools/demo.py ;;
218) PGD my-pg 5432; db my-pg shop_demo shop_test; RD my-redis 6379; docker pull -q astral/uv:python3.15-trixie-slim; python3 -m pip install -q --break-system-packages pillow; API_PORT=8068 PHOTO_PORT=8069 NGINX_PORT=8168 python3 tools/demo.py ;;
224|225) PGD my-pg 5432; db my-pg shop_demo shop_test; RD my-redis 6379; sudo apt-get install -y fonts-noto-cjk >/dev/null
   cd /tmp && npm create vite@9.4.0 my-shop -- --template react-ts --no-interactive && cd my-shop && cp -r $T/224-fullstack-e2e/start/my-shop/. . && npm install && npm install tailwindcss@4.3 @tailwindcss/vite@4.3 && npm install -D vitest jsdom @testing-library/react @testing-library/user-event @testing-library/jest-dom @playwright/test
   [ $n = 225 ] && cp -r $T/224-fullstack-e2e/project/my-shop/. .
   npx playwright install --with-deps chromium; cd "$D"; [ $n = 225 ] && { docker exec my-pg createdb -U postgres shop_e2e; export APP=/tmp/my-shop; }
   [ -n "$ONLY_SHOTS" -a $n = 225 ] || APP=/tmp/my-shop python3 tools/demo.py; rc=$?
   A=$HOME/shots-api; cp -a $T/131-fastapi-first/tools/shop-api-steps/s224 $A; cd $A; touch README.md
   printf 'DSN="host=localhost port=5432 dbname=shop_demo user=postgres password=cafe1234"\nALLOW_ORIGIN=http://localhost:%s\nREDIS_URL=redis://localhost:6379/0\nSECRET_KEY=%s\n' $([ $n = 224 ] && echo 5182 || echo 5173) $(openssl rand -hex 32) > .env
   sed 's/shop_demo/shop_e2e/; /REDIS_URL/d' .env > .env.load; echo 'REDIS_URL=redis://localhost:6379/2' >> .env.load; uv sync -q
   [ $n = 225 ] && { uv add -q --dev locust; cp $T/131-fastapi-first/tools/shop-api-steps/s225/locustfile.py .; }
   cd "$D"; cat $A/main.py | head -40; SHOP_API=$A NODE_PATH=/tmp/my-shop/node_modules node tools/shots.js; echo "shots rc=$?"; [ $rc = 0 ] ;;
227) PGD codes-pg 55427; db codes-pg codes_demo codes_test; docker run --name codes-redis -p 127.0.0.1:56327:6379 -d redis:8
   for b in codes_demo codes_test; do docker exec -i codes-pg psql -U postgres -d $b < start/shop.sql; done; (cd start && uv sync -q); npm install --prefix /tmp/shop jsdom >/dev/null
   PG_PORT=55427 REDIS_PORT=56327 PG_CONTAINER=codes-pg REDIS_CONTAINER=codes-redis PYTHON=$PWD/start/.venv/bin/python NODE_PATH=/tmp/shop/node_modules python3 tools/demo.py ;;
esac
echo "rc=$?"
