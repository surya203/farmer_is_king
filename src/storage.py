import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from src.config import SUBMISSIONS_PATH


def _ensure_file() -> None:
    SUBMISSIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not SUBMISSIONS_PATH.exists():
        SUBMISSIONS_PATH.write_text('{"records": []}', encoding="utf-8")


def load_records() -> list[dict]:
    _ensure_file()
    with open(SUBMISSIONS_PATH, encoding="utf-8") as f:
        data = json.load(f)
    return data.get("records", [])


def save_records(records: list[dict]) -> None:
    _ensure_file()
    with open(SUBMISSIONS_PATH, "w", encoding="utf-8") as f:
        json.dump({"records": records}, f, indent=2, ensure_ascii=False)


def slug_user_id(farmer_name: str) -> str:
    safe = "".join(c if c.isalnum() else "_" for c in farmer_name.strip().lower())
    return safe or "farmer_unknown"


def append_record(
    farmer_name: str,
    form_data: dict,
    recommendations: str,
    kb_matches: list[str],
) -> dict:
    records = load_records()
    now = datetime.now()
    record = {
        "id": f"{slug_user_id(farmer_name)}_{now.strftime('%Y%m%d_%H%M%S')}_{uuid4().hex[:6]}",
        "user_id": slug_user_id(farmer_name),
        "farmer_name": farmer_name,
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "input": form_data,
        "recommendations": recommendations,
        "kb_matches": kb_matches,
    }
    records.append(record)
    save_records(records)
    return record


def get_history(farmer_name: str | None = None, limit: int = 20) -> list[dict]:
    records = load_records()
    if farmer_name:
        uid = slug_user_id(farmer_name)
        records = [r for r in records if r.get("user_id") == uid]
    records.sort(key=lambda r: f"{r.get('date', '')} {r.get('time', '')}", reverse=True)
    return records[:limit]
