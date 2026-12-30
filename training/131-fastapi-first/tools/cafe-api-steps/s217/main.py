from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

import auth
import chat
import delivery
import health
import kitchen
import menus
import orders
import photos
import report
from db import open_pool
from logs import write_log
from settings import settings

app = FastAPI(
    dependencies=[Depends(open_pool, scope="lifespan")],
    max_body_size=10 * 1024 * 1024,
)

app.middleware("http")(write_log)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.allow_origin],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(menus.router)
app.include_router(orders.router)
app.include_router(delivery.router)
app.include_router(report.router)
app.include_router(kitchen.router)
app.include_router(chat.router)
app.include_router(health.router)
app.include_router(photos.router)


@app.get("/")
def home():
    return {"message": "우리 카페 API예요"}
