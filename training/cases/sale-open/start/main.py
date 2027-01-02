from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse

import popular
import products
import sale
from db import pool


@asynccontextmanager
async def lifespan(app):
    with pool:
        yield


app = FastAPI(title="우리 문구", lifespan=lifespan)
app.include_router(popular.router)
app.include_router(products.router)
app.include_router(sale.router)


@app.get("/", include_in_schema=False)
def show_sale_page():
    return FileResponse("sale.html")
