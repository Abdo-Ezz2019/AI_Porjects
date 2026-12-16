"""
api.py — خدمة FastAPI اللي الموقع بيكلّمها.
تشغيل:  uvicorn api:app --host 0.0.0.0 --port 8000
"""
import os
import time
from collections import defaultdict, deque
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

load_dotenv()
from chatbot_core import chat  # noqa: E402

app = FastAPI(title="Gold Shop Chatbot")

origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["POST", "GET"],
                   allow_headers=["Content-Type"])


class Msg(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=1000)


class ChatIn(BaseModel):
    messages: list[Msg] = Field(max_length=30)


# حد بسيط للطلبات لكل IP (٢٠ في الدقيقة). للإنتاج الكبير استخدم Redis أو الـ proxy.
_hits = defaultdict(deque)
LIMIT, WINDOW = 20, 60


def _client_ip(req: Request):
    fwd = req.headers.get("x-forwarded-for")
    return fwd.split(",")[0].strip() if fwd else (req.client.host if req.client else "?")


@app.post("/api/chat")
def api_chat(body: ChatIn, request: Request):
    ip, now = _client_ip(request), time.time()
    q = _hits[ip]
    while q and now - q[0] > WINDOW:
        q.popleft()
    if len(q) >= LIMIT:
        raise HTTPException(429, "too_many_requests")
    q.append(now)
    try:
        return chat([m.model_dump() for m in body.messages])
    except ValueError:
        raise HTTPException(400, "bad_request")
    except Exception as e:  # noqa: BLE001
        print("chat error:", repr(e))
        raise HTTPException(500, "server_error")


@app.get("/health")
def health():
    return {"ok": True}


pub = Path(__file__).with_name("public")
if pub.exists():
    app.mount("/static", StaticFiles(directory=pub), name="static")  # الويدجت: /static/chatbot.js
