import logging
import time
import uuid

from errors import answer

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx2").setLevel(logging.WARNING)
log = logging.getLogger("shop")


async def write_log(request, call_next):
    number = uuid.uuid4().hex[:8]
    request.state.number = number
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("%s 처리하지 못했어요", number)
        detail = f"잠시 뒤에 다시 해 주세요. 문의 번호 {number}"
        response = answer(request, 500, "SERVER_ERROR", detail)
    ms = (time.perf_counter() - start) * 1000
    log.info(
        "%s %s %s %s %s %.0fms",
        number, request.client.host, request.method, request.url.path, response.status_code, ms,
    )
    response.headers["X-Request-ID"] = number
    return response
