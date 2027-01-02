from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from psycopg_pool import PoolTimeout
from starlette.exceptions import HTTPException

import alerts
import auth
import chat
import coupons
import delivery
import health
import packing
import products
import orders
import report
import shop
from db import open_pool
from errors import ErrorBody, on_database_down, on_http_error, on_wrong_input
from logs import write_log
from settings import settings

app = FastAPI(
    dependencies=[Depends(open_pool, scope="lifespan")],
    responses={"4XX": {"model": ErrorBody, "description": "요청을 고쳐야 해요"}},
)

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
app.include_router(coupons.router)

app.add_exception_handler(HTTPException, on_http_error)
app.add_exception_handler(RequestValidationError, on_wrong_input)
app.add_exception_handler(PoolTimeout, on_database_down)


@app.post("/order", include_in_schema=False)
def moved():
    return RedirectResponse("/orders", status_code=308)


@app.get("/")
def home():
    return {"message": "우리 문구 API예요"}
