from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

import auth
import delivery
import menus
import orders
import report
from settings import settings

app = FastAPI()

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


@app.get("/")
def home():
    return {"message": "우리 카페 API예요"}
