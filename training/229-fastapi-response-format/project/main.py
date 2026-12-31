from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from psycopg_pool import PoolTimeout

import alerts
import auth
import chat
import delivery
import health
import packing
import products
import orders
import report
import shop
import wrapped
from db import open_pool
from logs import write_log
from settings import settings

app = FastAPI(dependencies=[Depends(open_pool, scope="lifespan")])

app.middleware("http")(write_log)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.allow_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(products.router_v2)
app.include_router(orders.router)
app.include_router(delivery.router)
app.include_router(report.router)
app.include_router(packing.router)
app.include_router(chat.router)
app.include_router(health.router)
app.include_router(shop.router)
app.include_router(alerts.router)
app.include_router(wrapped.router)


@app.exception_handler(PoolTimeout)
def database_is_down(request, error):
    body = {"detail": "잠시 뒤에 다시 해 주세요"}
    return JSONResponse(body, status_code=503, headers={"Retry-After": "10"})


@app.post("/order", include_in_schema=False)
def moved():
    return RedirectResponse("/orders", status_code=308)


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}
