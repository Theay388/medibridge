"""Tiny JSON-file persistence. No database, no auth – prototype only."""
from __future__ import annotations

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path

DATA_DIR = Path(os.environ.get("MEDIBRIDGE_DATA", Path(__file__).resolve().parent.parent / "data"))
DOCS_DIR = DATA_DIR / "docs"
PROFILE_FILE = DATA_DIR / "profile.json"


def _ensure() -> None:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)


def atomic_write_json(path: Path, obj) -> None:
    _ensure()
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def empty_profile() -> dict:
    return {"patient": {"name": "", "date_of_birth": "", "sex": ""}, "documents": [], "entries": []}


def load_profile() -> dict:
    _ensure()
    if PROFILE_FILE.exists():
        try:
            return json.loads(PROFILE_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return empty_profile()


def save_profile(profile: dict) -> None:
    atomic_write_json(PROFILE_FILE, profile)


def reset_profile() -> None:
    """Delete profile and stored PDFs (shares are kept so revocation still works)."""
    if PROFILE_FILE.exists():
        PROFILE_FILE.unlink()
    if DOCS_DIR.exists():
        for f in DOCS_DIR.glob("*.pdf"):
            f.unlink()


def new_id() -> str:
    return uuid.uuid4().hex[:10]


def save_pdf(doc_id: str, data: bytes) -> Path:
    _ensure()
    path = DOCS_DIR / f"{doc_id}.pdf"
    path.write_bytes(data)
    return path


def pdf_path(doc_id: str) -> Path:
    return DOCS_DIR / f"{doc_id}.pdf"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
