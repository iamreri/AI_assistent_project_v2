import json
import uuid
from datetime import datetime
from pathlib import Path

CHATS_DIR = Path("data/chats")
CHATS_DIR.mkdir(parents=True, exist_ok=True)

def _path(chat_id: str) -> Path:
    return CHATS_DIR / f"{chat_id}.json"

def list_chats() -> list[dict]:
    chats = []
    for p in CHATS_DIR.glob("*.json"):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        chats.append({"id": p.stem, "title": data.get("title", "Без названия"), "updated": data.get("updated", "")})
    chats.sort(key=lambda c: c["updated"], reverse=True)
    return chats

def load_chat(chat_id: str) -> dict:
    p = _path(chat_id)
    if not p.exists():
        return {"title": "Новый чат", "messages": []}
    return json.loads(p.read_text(encoding="utf-8"))

def save_chat(chat_id: str, chat: dict) -> None:
    chat["updated"] = datetime.now().isoformat(timespec="seconds")
    _path(chat_id).write_text(json.dumps(chat, ensure_ascii=False, indent=2), encoding="utf-8")

def new_chat() -> tuple[str, dict]:
    return uuid.uuid4().hex[:8], {"title": "Новый чат", "messages": []}

def delete_chat(chat_id: str) -> None:
    p = _path(chat_id)
    if p.exists():
        p.unlink()
