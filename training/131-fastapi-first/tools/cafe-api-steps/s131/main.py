from fastapi import FastAPI

app = FastAPI()

menus = [
    {"id": 1, "name": "아메리카노", "price": 4500, "soldOut": False},
    {"id": 2, "name": "라떼", "price": 5000, "soldOut": True},
    {"id": 3, "name": "모카", "price": 5500, "soldOut": False},
    {"id": 4, "name": "녹차", "price": 4800, "soldOut": False},
]


@app.get("/")
def home():
    return {"message": "우리 카페 API예요"}


@app.get("/menus")
def read_menus():
    return menus
