"""Run:  MEDIBRIDGE_DATA=$(mktemp -d) python -m pytest -q   (or python tests/test_core.py)"""
import copy
import os
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("MEDIBRIDGE_DATA", tempfile.mkdtemp())
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from medibridge import ai, share  # noqa: E402
from medibridge.pdf import read_pdf  # noqa: E402

SAMPLE = Path(__file__).resolve().parent.parent / "sample"


def _load(name):
    data = (SAMPLE / name).read_bytes()
    return data, read_pdf(data), ai.demo_extraction(name, data)


def test_all_demo_quotes_verify():
    for pdf in SAMPLE.glob("*.pdf"):
        data, info, demo = _load(pdf.name)
        assert not info["scanned"]
        entries = ai.finalize_entries(copy.deepcopy(demo[0]), "d", pdf.name, info)
        assert entries and all(e["verified"] for e in entries), pdf.name


def test_fabricated_quote_and_value_are_flagged():
    _, info, demo = _load("lab_report_bengaluru_2024.pdf")
    raw = copy.deepcopy(demo[0])
    raw["entries"][0]["source_quote"] = "Haemoglobin 19.9 g/dL"
    raw["entries"][1]["value"] = "9.9"
    out = ai.finalize_entries(raw, "d", "x.pdf", info)
    bad = [e for e in out if not e["verified"]]
    assert len(bad) == 2 and all(e["confidence"] == "low" and e["flags"] for e in bad)


def test_invalid_date_dropped_and_flagged():
    _, info, demo = _load("vaccination_record_2023.pdf")
    raw = copy.deepcopy(demo[0])
    raw["entries"][0]["date"] = "12th of May"
    e = [x for x in ai.finalize_entries(raw, "d", "x.pdf", info) if x["title"] == raw["entries"][0]["title"]][0]
    assert e["date"] is None and e["confidence"] == "low"


def test_demo_cache_only_for_identical_bytes():
    data = (SAMPLE / "lab_report_bengaluru_2024.pdf").read_bytes()
    assert ai.demo_extraction("lab_report_bengaluru_2024.pdf", data) is not None
    assert ai.demo_extraction("lab_report_bengaluru_2024.pdf", data + b"x") is None
    assert ai.demo_extraction("other.pdf", data) is None


def test_translations_applied_by_title():
    name = "discharge_summary_bengaluru_2023.pdf"
    _, info, demo = _load(name)
    entries = ai.finalize_entries(copy.deepcopy(demo[0]), "d", name, info)
    summary = ai.apply_translations(entries, ai.demo_result_for(entries, demo[1]))
    assert all(e["t"]["de"]["title"] for e in entries) and "Dengue" in summary["de"]


def test_share_lifecycle():
    ent = [{"id": "a", "type": "allergy", "title": "Penicillin", "source_quote": "SECRET QUOTE", "filename": "f.pdf",
            "flags": ["x"], "date": None}]
    tok = share.create_share({"name": "A"}, ent, [], minutes=1, pin="1234", include_identity=True)
    st, rec = share.get_share(tok)
    assert st == "ok" and rec["patient"]["name"] == "A"
    assert "source_quote" not in rec["entries"][0] and "filename" not in rec["entries"][0]
    assert share.check_pin(rec, "1234") and not share.check_pin(rec, "0000")
    assert "1234" not in str(rec)  # PIN is stored hashed only
    assert share.qr_png(f"http://x/?share={tok}")[:4] == b"\x89PNG"
    share.revoke_share(tok)
    assert share.get_share(tok)[0] == "revoked"
    assert share.get_share("nope")[0] == "missing"


def test_share_expiry():
    tok = share.create_share({}, [], [], minutes=0, pin=None, include_identity=False)
    time.sleep(0.05)
    assert share.get_share(tok)[0] == "expired"


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
