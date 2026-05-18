from collections import defaultdict
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.schemas import RoomUsers

router = APIRouter(tags=["websocket"])


class RoomManager:
    def __init__(self) -> None:
        self.rooms: dict[str, dict[str, set[WebSocket]]] = defaultdict(lambda: defaultdict(set))

    async def connect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms[room_id][username].add(websocket)
        await self.broadcast(
            room_id,
            {"type": "user_joined", "room_id": room_id, "username": username},
        )

    async def disconnect(self, room_id: str, username: str, websocket: WebSocket) -> None:
        user_connections = self.rooms.get(room_id, {}).get(username)
        if user_connections is not None:
            user_connections.discard(websocket)
            if not user_connections:
                self.rooms[room_id].pop(username, None)
        if room_id in self.rooms and not self.rooms[room_id]:
            self.rooms.pop(room_id, None)
        elif room_id in self.rooms:
            await self.broadcast(
                room_id,
                {"type": "user_left", "room_id": room_id, "username": username},
            )

    async def broadcast(self, room_id: str, payload: dict[str, Any]) -> None:
        for user_connections in list(self.rooms.get(room_id, {}).values()):
            for websocket in list(user_connections):
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> list[str]:
        return sorted(self.rooms.get(room_id, {}).keys())

    def reset(self) -> None:
        self.rooms.clear()


room_manager = RoomManager()


@router.websocket("/ws/rooms/{room_id}")
async def websocket_room(websocket: WebSocket, room_id: str, username: str | None = None):
    if username is None or not username.strip():
        await websocket.close(code=1008)
        return

    username = username.strip()
    await room_manager.connect(room_id, username, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            if payload.get("type") != "message":
                await websocket.send_json({"type": "error", "detail": "Unsupported message type"})
                continue

            text = str(payload.get("text", ""))
            if len(text) > 300:
                await websocket.send_json({"type": "error", "detail": "Message is too long"})
                continue

            await room_manager.broadcast(
                room_id,
                {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text,
                },
            )
    except WebSocketDisconnect:
        await room_manager.disconnect(room_id, username, websocket)


@router.get("/rooms/{room_id}/users", response_model=RoomUsers)
def get_room_users(room_id: str):
    return {"room_id": room_id, "users": room_manager.get_users(room_id)}
