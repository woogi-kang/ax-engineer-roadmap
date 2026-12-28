import asyncio

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from auth import get_user
from db import connect

router = APIRouter(prefix="/chat", tags=["문의"])
rooms = {}


def find_user(token):
    with connect() as conn:
        return get_user(token, conn)


async def send_all(people, message):
    for person in list(people):
        try:
            await person.send_json(message)
        except (RuntimeError, WebSocketDisconnect):
            people.discard(person)


@router.get("")
def show_chat():
    return FileResponse("chat.html")


@router.websocket("/{guest_id}")
async def talk(socket: WebSocket, guest_id: int):
    await socket.accept()
    people = set()
    try:
        user = await asyncio.to_thread(find_user, await socket.receive_text())
        if not user["isAdmin"] and user["id"] != guest_id:
            await socket.close(1008, "내 대화방이 아니에요")
            return
        people = rooms.setdefault(guest_id, set())
        people.add(socket)
        while True:
            text = await socket.receive_text()
            await send_all(people, {"name": user["name"], "text": text})
    except HTTPException as error:
        await socket.close(1008, error.detail)
    except WebSocketDisconnect:
        pass
    finally:
        people.discard(socket)
