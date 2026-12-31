from time import perf_counter

from prometheus_client import Counter, Gauge, Histogram

REQUESTS = Counter("shop_requests", "처리한 요청 수", ["path", "result"])
SECONDS = Histogram("shop_request_seconds", "응답까지 걸린 시간(초)", ["path"],
                    buckets=[0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 3, 5, 10])
DB_USED = Gauge("shop_db_connections_used", "사용 중인 데이터베이스 연결 수")


def watch(app, pool):
    for path in ("/products", "/orders"):
        for result in ("2xx", "4xx", "5xx"):
            REQUESTS.labels(path, result)

    def count_used():
        stats = pool.get_stats()
        return stats.get("pool_size", 0) - stats.get("pool_available", 0)

    DB_USED.set_function(count_used)

    @app.middleware("http")
    async def measure(request, call_next):
        start, status = perf_counter(), 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            route = request.scope.get("route")
            path = route.path if route else "etc"
            REQUESTS.labels(path, f"{status // 100}xx").inc()
            SECONDS.labels(path).observe(perf_counter() - start)
