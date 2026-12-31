from fastapi import APIRouter

from models import Alerts, Night

router = APIRouter(tags=["알림"])
BASE = Alerts(mail=True, kinds=["주문 접수", "배송 시작"], night=Night(start=21, end=8))


@router.get("/alerts")
def read_alerts(sale: bool = False) -> Alerts:
    mine = BASE.model_copy(deep=True)
    if sale:
        mine.kinds.append("할인 소식")
    return mine
