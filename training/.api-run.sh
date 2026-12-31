#!/usr/bin/env bash
# bash .api-run.sh 228 : start와 project의 테스트를 돌리고, 있으면 tools/demo.py를 돌려요
set -x
n=$1; D=$(ls -d $PWD/training/$n-*); cd "$D"
export NO_COLOR=1 LC_ALL=C.UTF-8 LANG=C.UTF-8 UV_PYTHON=3.15.3; unset CI GITHUB_ACTIONS
docker run --name fmt-pg -e POSTGRES_PASSWORD=cafe1234 -p 5432:5432 -d postgres:18
docker run --name fmt-redis -p 6379:6379 -d redis:8
for i in $(seq 40); do docker exec fmt-pg pg_isready -h 127.0.0.1 -U postgres && break; sleep 1; done
for b in format_demo format_test; do docker exec fmt-pg createdb -U postgres $b; done
export SECRET_KEY=$(openssl rand -hex 32) DSN="host=localhost port=5432 dbname=format_demo user=postgres password=cafe1234" REDIS_URL=redis://localhost:6379/4
rm -rf /tmp/v; cp -r start /tmp/v; (cd /tmp/v && uv sync --locked -q) || exit 1
cd $OLDPWD; cd training; PG_CONTAINER=fmt-pg REDIS_CONTAINER=fmt-redis PYTHON=/tmp/v/.venv/bin/python python3 .follow.py $n; echo "follow rc=$?"
