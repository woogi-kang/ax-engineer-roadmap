from fastapi import APIRouter
from fastapi.responses import FileResponse

router = APIRouter(tags=["주문 화면"])


@router.get("/shop")
def show_shop():
    return FileResponse("shop.html")


@router.get("/my-orders")
def show_orders():
    return FileResponse("orders.html")
