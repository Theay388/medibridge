"""Access-controlled sharing: unguessable token + optional PIN + expiry + revocation.

The QR code only contains a URL with a random token – never medical data.
A share stores a *snapshot* of exactly the entries the patient selected, so the
doctor view can never reach anything else in the patient's profile.
"""
from __future__ import annotations

import hashlib
import hmac
import io
import secrets
from datetime import datetime, timedelta, timezone

import qrcode

from .store import DATA_DIR, atomic_write_json, now_iso

SHARES_FILE = DATA_DIR / "shares.json"

SHARE_FIELDS = [
    "id", "type", "date", "end_date", "title", "details", "value", "unit",
    "reference_range", "dosage", "frequency", "provider", "t",
]


def _load() -> dict:
    import json

    if SHARES_FILE.exists():
        try:
            return json.loads(SHARES_FILE.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    return {}


def _hash_pin(pin: str, salt: str) -> str:
    return hashlib.sha256((salt + pin).encode()).hexdigest()


def create_share(
    patient: dict,
    entries: list[dict],
    summaries: list[dict],
    minutes: int,
    pin: str | None,
    include_identity: bool,
    label: str = "",
) -> str:
    token = secrets.token_urlsafe(16)
    salt = secrets.token_hex(8)
    shares = _load()
    shares[token] = {
        "created_at": now_iso(),
        "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=minutes)).isoformat(timespec="seconds"),
        "revoked": False,
        "views": 0,
        "label": label,
        "pin_salt": salt,
        "pin_hash": _hash_pin(pin, salt) if pin else None,
        "patient": (
            {"name": patient.get("name", ""), "date_of_birth": patient.get("date_of_birth", ""), "sex": patient.get("sex", "")}
            if include_identity
            else {}
        ),
        "entries": [{k: e.get(k) for k in SHARE_FIELDS} for e in entries],
        "summaries": summaries,
    }
    atomic_write_json(SHARES_FILE, shares)
    return token


def get_share(token: str) -> tuple[str, dict | None]:
    """Return (status, record). status: ok | expired | revoked | missing."""
    rec = _load().get(token)
    if not rec:
        return "missing", None
    if rec.get("revoked"):
        return "revoked", rec
    if datetime.fromisoformat(rec["expires_at"]) <= datetime.now(timezone.utc):
        return "expired", rec
    return "ok", rec


def check_pin(rec: dict, pin: str) -> bool:
    if not rec.get("pin_hash"):
        return True
    return hmac.compare_digest(rec["pin_hash"], _hash_pin(pin, rec["pin_salt"]))


def record_view(token: str) -> None:
    shares = _load()
    if token in shares:
        shares[token]["views"] = shares[token].get("views", 0) + 1
        atomic_write_json(SHARES_FILE, shares)


def revoke_share(token: str) -> None:
    shares = _load()
    if token in shares:
        shares[token]["revoked"] = True
        atomic_write_json(SHARES_FILE, shares)


def list_shares() -> list[tuple[str, dict]]:
    items = list(_load().items())
    items.sort(key=lambda kv: kv[1]["created_at"], reverse=True)
    return items


def share_status(rec: dict) -> str:
    if rec.get("revoked"):
        return "revoked"
    if datetime.fromisoformat(rec["expires_at"]) <= datetime.now(timezone.utc):
        return "expired"
    return "active"


def qr_png(url: str) -> bytes:
    qr = qrcode.QRCode(box_size=9, border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f766e", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
