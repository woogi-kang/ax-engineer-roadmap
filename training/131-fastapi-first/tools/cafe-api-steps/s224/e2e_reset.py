import psycopg
import redis

from auth import password_hash
from settings import settings

FILES = ["cafe.sql", "indexes.sql", "photos.sql", "photos_status.sql"]
PEOPLE = [("haneul", False), ("boss", True)]

if "dbname=shop_e2e" not in settings.dsn or not settings.redis_url.endswith("/2"):
    raise SystemExit("테스트용 저장소가 아니라서 지우지 않았어요")

with psycopg.connect(settings.dsn) as conn:
    conn.execute("DROP TABLE IF EXISTS photos")
    for name in FILES:
        with open(name, encoding="utf-8") as f:
            conn.execute(f.read())
    sql = "INSERT INTO users (name, password_hash, is_admin) VALUES (%s, %s, %s)"
    for name, is_admin in PEOPLE:
        conn.execute(sql, (name, password_hash.hash("cafe-pass-1"), is_admin))

redis.Redis.from_url(settings.redis_url).flushdb()
