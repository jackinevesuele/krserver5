import os

from fastapi import FastAPI

from app.routers import admin, tasks, users, websocket

app = FastAPI(title="KR5 FastAPI Solution")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}
