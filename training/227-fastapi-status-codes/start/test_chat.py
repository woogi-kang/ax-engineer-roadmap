import pytest
from starlette.websockets import WebSocketDisconnect


def token_of(headers):
    return headers["Authorization"].removeprefix("Bearer ")


def test_customer_and_admin_talk(client, customer, admin):
    room = client.get("/users/me", headers=customer).json()["id"]
    with client.websocket_connect(f"/chat/{room}") as mine:
        with client.websocket_connect(f"/chat/{room}") as shop:
            mine.send_text(token_of(customer))
            shop.send_text(token_of(admin))
            shop.send_text("무엇을 도와드릴까요?")
            assert shop.receive_json()["text"] == "무엇을 도와드릴까요?"
            mine.send_text("몇 시까지 해요?")
            assert shop.receive_json() == {"name": "하늘", "text": "몇 시까지 해요?"}


@pytest.mark.parametrize("who, reason", [("customer", "내 대화방이 아니에요"), ("nobody", "다시 로그인해 주세요")])
def test_strangers_are_closed(client, customer, who, reason):
    with client.websocket_connect("/chat/0") as socket:
        socket.send_text(token_of(customer) if who == "customer" else "틀린 토큰")
        with pytest.raises(WebSocketDisconnect) as error:
            socket.receive_text()
    assert (error.value.code, error.value.reason) == (1008, reason)
