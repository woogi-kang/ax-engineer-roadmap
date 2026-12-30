from random import randint
from uuid import uuid4

from locust import HttpUser, between, events, task

PASSWORD = "cafe-pass-1"


class Guest(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)

    def on_start(self):
        name = f"load-{uuid4().hex[:8]}"
        self.client.post("/users", json={"name": name, "password": PASSWORD})
        res = self.client.post("/token", data={"username": name, "password": PASSWORD})
        token = res.json()["access_token"]
        self.client.headers["Authorization"] = f"Bearer {token}"

    @task(6)
    def read_menus(self):
        self.client.get("/menus")

    @task(3)
    def read_menu(self):
        self.client.get(f"/menus/{randint(1, 4)}", name="/menus/{id}")

    @task(1)
    def order(self):
        self.client.post("/orders", json={"menuId": 1, "qty": 1})
        self.client.get("/orders")


class Viewer(HttpUser):
    host = "http://127.0.0.1:8000"
    wait_time = between(1, 3)
    fixed_count = 10

    @task
    def read_menus(self):
        self.client.get("/menus")


@events.quitting.add_listener
def check(environment, **kwargs):
    menus = environment.stats.get("/menus", "GET")
    slow = menus.get_response_time_percentile(0.95)
    failed = environment.stats.total.fail_ratio
    print(f"메뉴판 느린 5% {slow:.0f}ms, 실패 {failed:.1%}")
    if slow > 500 or failed > 0.01:
        environment.process_exit_code = 1
