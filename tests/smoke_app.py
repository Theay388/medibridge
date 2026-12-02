"""Headless end-to-end run of the Streamlit app (no browser). Run: python tests/smoke_app.py"""
import os
import sys
import tempfile
from pathlib import Path

os.environ["MEDIBRIDGE_DATA"] = tempfile.mkdtemp()
os.environ.pop("ANTHROPIC_API_KEY", None)
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from streamlit.testing.v1 import AppTest  # noqa: E402

from medibridge import share  # noqa: E402


def no_exc(at, where):
    assert not at.exception, f"{where}: {[e.value for e in at.exception]}"


def btn(at, label):
    return next(b for b in at.button if b.label == label)


at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60).run()
no_exc(at, "first load")
print("1 landing ok")

btn(at, "Try with sample records").click().run()
no_exc(at, "load samples")
assert at.session_state["page"] == "My Documents", at.session_state["page"]
pending = at.session_state["pending"]
assert len(pending) == 4 and sum(len(p["entries"]) for p in pending) == 27
print("2 samples analysed:", [len(p["entries"]) for p in pending])

btn(at, "Add selected to my passport").click().run()
no_exc(at, "accept")
prof = at.session_state["profile"]
# the one low-confidence item (MMR day illegible) is unticked by default, so 26 added
assert at.session_state["page"] == "Medical Timeline" and len(prof["entries"]) == 26, len(prof["entries"])
assert prof["patient"]["name"] == "Aarav Sharma"
print("3 accepted:", len(prof["entries"]), "entries")

for page in ["Overview", "Medical Timeline", "My Documents", "Medication History", "AI Medical Summary", "Share Health Passport"]:
    at.session_state["page"] = page
    at.run()
    no_exc(at, page)
print("4 all six pages render")

at.session_state["lang_label"] = "Deutsch"
at.session_state["page"] = "Medical Timeline"
at.run()
no_exc(at, "german")
assert "Thrombozytenzahl" in at.markdown[-1].value or any("Thrombozytenzahl" in m.value for m in at.markdown)
print("5 German timeline ok")

at.session_state["page"] = "Share Health Passport"
at.session_state["lang_label"] = "English"
at.run()
btn(at, "Generate secure link & QR").click().run()
no_exc(at, "generate share")
tok = at.session_state["last_share"]["token"]
status, rec = share.get_share(tok)
types = {e["type"] for e in rec["entries"]}
assert status == "ok" and types == {"allergy", "medication", "diagnosis"} and not rec["summaries"], types
print("6 share created, default scope:", sorted(types), "| entries:", len(rec["entries"]))

pin = at.session_state["last_share"]["pin"]
dv = AppTest.from_file(str(ROOT / "app.py"), default_timeout=60)
dv.query_params["share"] = tok
dv.run()
no_exc(dv, "doctor pin gate")
assert any("protected" in m.value for m in dv.markdown), "PIN gate missing"
assert not any("Penicillin" in m.value for m in dv.markdown), "data leaked before PIN"
dv.session_state[f"pin_ok_{tok}"] = True
dv.run()
no_exc(dv, "doctor view")
html = " ".join(m.value for m in dv.markdown)
assert "Penicillin" in html and "Aarav Sharma" in html
assert "Platelet" not in html and "Vitamin D" not in html.replace("Vitamin D deficiency", "") , "unshared lab data leaked"
assert "source excerpt" not in html and "discharge_summary" not in html, "source info leaked"
print("7 doctor view shows only shared items; no source/lab leakage")

share.revoke_share(tok)
dv.run()
assert any("Access revoked" in m.value for m in dv.markdown)
print("8 revocation takes effect immediately")
print("ALL SMOKE CHECKS PASSED")
