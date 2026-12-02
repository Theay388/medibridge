"""MediBridge – Your Health. Your History. Everywhere.

Run:  streamlit run app.py
Prototype with FICTIONAL data only. Not a certified healthcare system.
"""
from __future__ import annotations

import copy
import os
import random
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

from medibridge import ai, share, store, ui
from medibridge.pdf import read_pdf

# Self-check: make sure the UI module is the current one (guards against a stale deploy).
if not hasattr(ui, "passport_mock"):
    import importlib
    import sys

    for _m in [m for m in sys.modules if m == "medibridge" or m.startswith("medibridge.")]:
        sys.modules.pop(_m, None)
    importlib.invalidate_caches()
    from medibridge import ai, share, store, ui  # noqa: F811
if not hasattr(ui, "passport_mock"):
    import inspect

    st.error("Deployment problem: the loaded ui module is out of date.")
    st.code(f"file: {inspect.getsourcefile(ui)}\nlines: {len(inspect.getsource(ui).splitlines())}\n"
            f"functions: {[n for n in dir(ui) if not n.startswith('_')][:30]}")
    st.stop()

SAMPLE_DIR = Path(__file__).parent / "sample"
PAGES = ["Overview", "Medical Timeline", "My Documents", "Medication History", "AI Medical Summary", "Share Health Passport"]
NAV_LABEL = {"Overview": ":material/space_dashboard: Overview", "Medical Timeline": ":material/timeline: Timeline",
             "My Documents": ":material/description: Documents", "Medication History": ":material/medication: Medications",
             "AI Medical Summary": ":material/auto_awesome: Summary", "Share Health Passport": ":material/qr_code_2: Share"}

st.set_page_config(page_title="MediBridge – Your Health. Your History. Everywhere.", page_icon="🩺", layout="wide",
                   initial_sidebar_state="collapsed")
st.markdown(ui.CSS, unsafe_allow_html=True)


def secret(name: str, default=None):
    v = os.environ.get(name)
    if v:
        return v
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


# =====================================================================================
# Doctor view (opened through the QR code): read-only, token + optional PIN + expiry
# =====================================================================================
DT = {
    "en": {
        "title": "Shared health passport", "ro": "Read-only view shared by the patient", "patient": "Patient",
        "dob": "Date of birth", "sex": "Sex", "expires": "Access expires in", "min": "min", "lang": "Language",
        "pin": "Access PIN (given to you by the patient)", "unlock": "Unlock", "wrong": "Wrong PIN.",
        "locked": "Too many attempts. Please ask the patient for a new link.", "summary": "AI-generated summaries",
        "disc": "Patient-provided records, structured with AI and reviewed by the patient. Verify against the original documents. "
                "Prototype with fictional data – not a certified medical device.",
        "missing_t": "Link not found", "missing_d": "This share link does not exist.",
        "expired_t": "This link has expired", "expired_d": "Access was time-limited. Please ask the patient for a new link.",
        "revoked_t": "Access revoked", "revoked_d": "The patient has revoked access to this health passport.",
        "protected": "This passport is protected", "none": "Nothing was shared in this passport.",
    },
    "de": {
        "title": "Geteilter Gesundheitspass", "ro": "Schreibgeschützte Ansicht, vom Patienten freigegeben", "patient": "Patient/in",
        "dob": "Geburtsdatum", "sex": "Geschlecht", "expires": "Zugriff endet in", "min": "Min.", "lang": "Sprache",
        "pin": "Zugangs-PIN (vom Patienten mitgeteilt)", "unlock": "Entsperren", "wrong": "Falsche PIN.",
        "locked": "Zu viele Versuche. Bitte neuen Link beim Patienten anfragen.", "summary": "KI-generierte Zusammenfassungen",
        "disc": "Vom Patienten bereitgestellte Unterlagen, mit KI strukturiert und vom Patienten geprüft. Bitte mit den Originaldokumenten abgleichen. "
                "Prototyp mit fiktiven Daten – kein zertifiziertes Medizinprodukt.",
        "missing_t": "Link nicht gefunden", "missing_d": "Dieser Freigabe-Link existiert nicht.",
        "expired_t": "Dieser Link ist abgelaufen", "expired_d": "Der Zugriff war zeitlich begrenzt. Bitte neuen Link beim Patienten anfragen.",
        "revoked_t": "Zugriff widerrufen", "revoked_d": "Der Patient hat den Zugriff auf diesen Gesundheitspass widerrufen.",
        "protected": "Dieser Pass ist geschützt", "none": "In diesem Pass wurde nichts freigegeben.",
    },
}


@st.fragment(run_every=3)
def doctor_body(token: str, lang: str) -> None:
    """Re-checks the share every 3 s, so revocation / expiry take effect live on screen."""
    L = DT[lang]
    status, rec = share.get_share(token)
    if status != "ok":
        st.markdown(f'<div class="mb-deny"><h2>{L[status + "_t"]}</h2><p>{L[status + "_d"]}</p></div>', unsafe_allow_html=True)
        return

    if rec.get("pin_hash") and not st.session_state.get(f"pin_ok_{token}"):
        tries = st.session_state.get(f"tries_{token}", 0)
        st.markdown(f'<div class="mb-card"><h4>{L["protected"]}</h4></div>', unsafe_allow_html=True)
        if tries >= 5:
            st.error(L["locked"])
            return
        with st.form(f"pin_form_{token}"):
            pin = st.text_input(L["pin"], type="password", max_chars=8)
            if st.form_submit_button(L["unlock"], type="primary"):
                if share.check_pin(rec, pin):
                    st.session_state[f"pin_ok_{token}"] = True
                    st.rerun()
                st.session_state[f"tries_{token}"] = tries + 1
                st.error(L["wrong"])
        return

    if not st.session_state.get(f"viewed_{token}"):
        share.record_view(token)
        st.session_state[f"viewed_{token}"] = True

    remaining = datetime.fromisoformat(rec["expires_at"]) - datetime.now(timezone.utc)
    mins, secs = divmod(max(0, int(remaining.total_seconds())), 60)
    p = rec.get("patient") or {}
    ident = ""
    if p.get("name"):
        ident = (f'<div style="font-size:1.35rem;font-weight:800;color:#0f172a">{ui.esc(p["name"])}</div>'
                 f'<div class="muted">{L["dob"]}: {ui.esc(ui.fmt_date(p.get("date_of_birth"), lang))} · {L["sex"]}: {ui.esc(p.get("sex") or "–")}</div>')
    st.markdown(
        f'<div class="mb-card" style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap">'
        f'<div><h4>{L["patient"]}</h4>{ident or "<div class=muted>–</div>"}</div>'
        f'<div style="text-align:right"><h4>{L["expires"]}</h4><div style="font-size:1.35rem;font-weight:800;color:#0d9488">{mins}:{secs:02d} {L["min"]}</div></div>'
        f"</div>",
        unsafe_allow_html=True,
    )
    entries = rec.get("entries", [])
    if not entries:
        st.info(L["none"])
    for t in ui.GROUP_ORDER:
        group = [e for e in entries if e["type"] == t]
        if group:
            st.markdown(f'<h3 style="margin-top:1.4rem">{ui.GROUP_LABEL[lang][t]}</h3>', unsafe_allow_html=True)
            st.markdown(ui.timeline(group, lang, show_source=False, group_by_year=False), unsafe_allow_html=True)
    if rec.get("summaries"):
        st.markdown(f'<h3 style="margin-top:1.4rem">{L["summary"]}</h3>', unsafe_allow_html=True)
        for s in rec["summaries"]:
            st.markdown(f'<div class="mb-card" style="margin-bottom:.6rem"><h4>{ui.esc(s["title"])}</h4>{ui.esc(s["text"].get(lang, ""))}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="mb-note" style="margin-top:1.4rem">{L["disc"]}</div>', unsafe_allow_html=True)


def doctor_view(token: str) -> None:
    st.markdown(
        '<div class="mb-hero" style="padding:1.2rem 1.6rem"><div class="mb-kicker">MediBridge · Doctor view</div>'
        '<h1 style="font-size:1.6rem;margin:0">Shared health passport</h1></div>',
        unsafe_allow_html=True,
    )
    choice = st.radio("Language / Sprache", ["English", "Deutsch"], horizontal=True, key="dv_lang")
    doctor_body(token, "en" if choice == "English" else "de")


_token = st.query_params.get("share")
if _token:
    doctor_view(_token)
    st.stop()

# =====================================================================================
# Patient app
# =====================================================================================
if "profile" not in st.session_state:
    st.session_state.profile = store.load_profile()
    st.session_state.pending = []
    st.session_state.share_pin = f"{random.randint(0, 9999):04d}"
profile = st.session_state.profile

if "goto" in st.session_state:
    st.session_state["page"] = st.session_state.pop("goto")
st.session_state.setdefault("page", "Overview")
st.session_state.setdefault("lang_label", "EN")

client = ai.get_client(secret("ANTHROPIC_API_KEY"))
model = secret("MEDIBRIDGE_MODEL", ai.DEFAULT_MODEL)

# ------------------------------------------------------------------ top navigation bar
nav_brand, nav_mid, nav_right = st.columns([1.55, 5.65, 2.8], vertical_alignment="center")
nav_brand.markdown(
    '<div class="mb-topbrand"><div class="mb-logo">M</div><div><div class="mb-brand-name">MediBridge</div>'
    f'<div class="mb-status"><i></i>{"Claude live" if client else "Offline demo"}</div></div></div>',
    unsafe_allow_html=True,
)
with nav_mid:
    picked_page = st.segmented_control("Navigate", PAGES, key="page", format_func=lambda p: NAV_LABEL[p],
                                       label_visibility="collapsed")
page = picked_page or "Overview"
with nav_right:
    lc, sc, cta = st.columns([1.0, 0.75, 1.35], vertical_alignment="center")
    picked_lang = lc.segmented_control("Language", ["EN", "DE"], key="lang_label", label_visibility="collapsed")
    with sc.popover(":material/tune:", help="Settings"):
        use_cache = st.checkbox("Use cached results for the sample files", value=True, key="use_cache",
                                help="Instant and works offline. Untick to run the real AI pipeline on the samples.")
        if client:
            st.caption(f"● AI: Claude live ({model})")
        else:
            st.caption("● Offline demo mode (no ANTHROPIC_API_KEY set)")
        if st.button("Reset demo data", use_container_width=True):
            store.reset_profile()
            st.session_state.profile = store.empty_profile()
            st.session_state.pending = []
            st.rerun()
        st.caption("Prototype · fictional data only · not a certified healthcare system.")
    if cta.button("Share ↗", type="primary", key="nav_share", use_container_width=True):
        st.session_state["goto"] = "Share Health Passport"
        st.rerun()
lang = "de" if (picked_lang or "EN") == "DE" else "en"
st.markdown('<div class="mb-rule"></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ pipeline helpers
def clean(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    v = str(v).strip()
    return v or None


def process_files(files: list[tuple[str, bytes]]) -> None:
    existing = {d["filename"] for d in profile["documents"]} | {p["filename"] for p in st.session_state.pending}
    with st.status("Analysing documents…", expanded=True) as status:
        for name, data in files:
            if name in existing:
                st.write(f"Skipped {name} (already added)")
                continue
            try:
                st.write(f"Reading {name}")
                info = read_pdf(data)
                doc_id = store.new_id()
                demo = ai.demo_extraction(name, data) if use_cache else None
                if demo:
                    raw, tr_raw = copy.deepcopy(demo[0]), demo[1]
                elif client:
                    st.write("Extracting medical information with Claude…")
                    raw, tr_raw = ai.extract_document(client, name, info, model), None
                else:
                    st.error(f"{name}: offline demo mode only knows the bundled sample files. Set ANTHROPIC_API_KEY to analyse other PDFs.")
                    continue
                entries = ai.finalize_entries(raw, doc_id, name, info)
                if tr_raw:
                    result = ai.demo_result_for(entries, tr_raw)
                elif entries:
                    st.write("Translating to English and German…")
                    result = ai.translate_entries(client, entries, model)
                else:
                    result = {"summary_en": "", "summary_de": "", "items": []}
                summary = ai.apply_translations(entries, result)
                st.session_state.pending.append({
                    "doc_id": doc_id, "filename": name, "data": data, "meta": raw.get("document", {}),
                    "patient": raw.get("patient") or {}, "entries": entries, "summary": summary, "scanned": info["scanned"],
                })
                st.write(f"✓ {name}: {len(entries)} items found")
            except Exception as ex:  # noqa: BLE001 – show any failure to the user instead of crashing the demo
                st.error(f"{name}: {type(ex).__name__}: {ex}")
        status.update(label="Analysis complete – please review below", state="complete")


def sample_files() -> list[tuple[str, bytes]]:
    return [(p.name, p.read_bytes()) for p in sorted(SAMPLE_DIR.glob("*.pdf"))]


def review_section() -> None:
    pending = st.session_state.pending
    if not pending:
        return
    st.subheader("Review extracted information")
    st.markdown('<div class="mb-note">Nothing is added to your passport until you review it. Fix any value, untick anything wrong, '
                "and check items marked ⚑. Original wording and values are preserved.</div>", unsafe_allow_html=True)
    edited: dict[str, pd.DataFrame] = {}
    for p in pending:
        n_check = sum(1 for e in p["entries"] if e["confidence"] != "high")
        with st.expander(f"{p['filename']} — {len(p['entries'])} items · {n_check} to double-check", expanded=True):
            if p["scanned"]:
                st.markdown('<div class="mb-warn">Scanned document – read from page images. Source excerpts cannot be machine-verified, so please check every value.</div>', unsafe_allow_html=True)
            df = pd.DataFrame([{
                "Add": e["confidence"] != "low", "Type": e["type"], "Date": e.get("date") or "", "Title": e["title"],
                "Details": e.get("details") or "", "Value": e.get("value") or "", "Unit": e.get("unit") or "",
                "Dosage": e.get("dosage") or "", "Frequency": e.get("frequency") or "", "Confidence": e["confidence"],
                "Flags": "; ".join(e["flags"]), "Source excerpt": e.get("source_quote") or "",
            } for e in p["entries"]])
            edited[p["doc_id"]] = st.data_editor(
                df, key=f"ed_{p['doc_id']}", hide_index=True,
                disabled=["Confidence", "Flags", "Source excerpt"],
                column_config={
                    "Add": st.column_config.CheckboxColumn("Add", width="small"),
                    "Type": st.column_config.SelectboxColumn("Type", options=ai.ENTRY_TYPES, width="medium"),
                    "Date": st.column_config.TextColumn("Date", help="YYYY-MM-DD, YYYY-MM or YYYY", width="small"),
                    "Title": st.column_config.TextColumn("Title", width="large"),
                },
            )
    c1, c2, _ = st.columns([1.4, 1, 3])
    if c1.button("Add selected to my passport", type="primary"):
        accept_pending(edited)
    if c2.button("Discard"):
        st.session_state.pending = []
        st.rerun()


def accept_pending(edited: dict[str, pd.DataFrame]) -> None:
    n_added = 0
    for p in st.session_state.pending:
        df = edited[p["doc_id"]].reset_index(drop=True)
        accepted = []
        for i, row in df.iterrows():
            if not row["Add"]:
                continue
            e = copy.deepcopy(p["entries"][i])
            changed = False
            for col, key in [("Type", "type"), ("Title", "title"), ("Details", "details"), ("Value", "value"),
                             ("Unit", "unit"), ("Dosage", "dosage"), ("Frequency", "frequency")]:
                new = clean(row[col])
                if key in ("title", "type") and not new:
                    continue
                if new != e.get(key):
                    e[key] = new
                    changed = changed or key in ("title", "details", "type")
            new_date = clean(row["Date"])
            if new_date != e.get("date"):
                if new_date is None or ai.DATE_RE.match(new_date):
                    e["date"] = new_date
                else:
                    st.warning(f"Date '{new_date}' ignored (use YYYY-MM-DD, YYYY-MM or YYYY).")
            if changed:
                e.pop("t", None)
                e["flags"] = [*e["flags"], "edited by patient (translation removed)"]
            e["reviewed"] = True
            accepted.append(e)
        if not accepted:
            continue
        store.save_pdf(p["doc_id"], p["data"])
        profile["entries"].extend(accepted)
        m = p["meta"]
        profile["documents"].append({
            "id": p["doc_id"], "filename": p["filename"], "doc_type": m.get("doc_type", "other"), "language": m.get("language"),
            "facility": m.get("facility"), "doc_date": m.get("doc_date"), "added_at": store.now_iso(),
            "n_entries": len(accepted), "scanned": p["scanned"], "summary": p["summary"],
        })
        for k in ("name", "date_of_birth", "sex"):
            if not profile["patient"].get(k) and p["patient"].get(k):
                profile["patient"][k] = p["patient"][k]
        n_added += len(accepted)
    st.session_state.pending = []
    store.save_profile(profile)
    st.toast(f"Added {n_added} reviewed items to your passport")
    st.session_state["goto"] = "Medical Timeline"
    st.rerun()


def counts() -> dict:
    c = {t: 0 for t in ai.ENTRY_TYPES}
    for e in profile["entries"]:
        c[e["type"]] = c.get(e["type"], 0) + 1
    return c


def title_of(e: dict) -> str:
    return ui.tr(e, lang)[0]


def summary_text() -> str:
    p = profile["patient"]
    lines = ["MediBridge – Health summary" if lang == "en" else "MediBridge – Gesundheitszusammenfassung",
             f"{p.get('name', '')}  ({ui.fmt_date(p.get('date_of_birth'), lang)})", ""]
    for d in sorted(profile["documents"], key=lambda d: d.get("doc_date") or ""):
        lines += [f"{d['filename']} – {d.get('facility') or ''}", d["summary"].get(lang, ""), ""]
    lines.append("Prototype with fictional data. Not medical advice." if lang == "en" else "Prototyp mit fiktiven Daten. Keine medizinische Beratung.")
    return "\n".join(lines)


def list_card(heading: str, type_: str, items: list[dict], empty: str, limit: int = 6) -> str:
    rows = "".join(
        f'<div class="mb-list-row">{ui.pill(type_, "en")}<span>{ui.esc(title_of(e))}</span></div>' for e in items[:limit]
    ) or f'<span class="mb-mini">{empty}</span>'
    return f'<div class="mb-card" style="margin-bottom:.9rem;height:auto"><h4>{heading}</h4>{rows}</div>'


# ------------------------------------------------------------------ pages
if page == "Overview":
    if not profile["entries"]:
        st.markdown(
            '<div class="mb-hero"><div class="mb-hero-split"><div class="mb-hero-left">'
            '<div class="mb-kicker">AI health passport</div><h1>Your health. <em>Your history, everywhere.</em></h1>'
            "<p>Moving countries shouldn't mean losing your medical memory. MediBridge turns scattered PDFs into a verified, "
            "multilingual timeline you can share with any doctor – securely, and only what you choose.</p></div>"
            f"{ui.passport_mock()}</div></div>",
            unsafe_allow_html=True,
        )
        a, b = st.columns([1.3, 4], vertical_alignment="center")
        if a.button("Try with sample records", type="primary", use_container_width=True):
            process_files(sample_files())
            st.session_state["goto"] = "My Documents"
            st.rerun()
        b.caption("Loads four fictional documents from India: hospital discharge, lab report, prescription, vaccination card.")
        st.markdown('<div class="mb-trust"><span>Every value linked to its source</span><span>Patient reviews before anything is saved</span>'
                    "<span>Read-only QR sharing with expiry</span><span>English ⇄ Deutsch</span></div>", unsafe_allow_html=True)
        s1, s2, s3 = st.columns(3)
        for col, (k, t, d) in zip((s1, s2, s3), [
            ("01 · UPLOAD", "Drop in your medical PDFs", "Discharge summaries, lab reports, prescriptions – in any language, even scans."),
            ("02 · REVIEW", "AI structures it, you confirm", "Every value links to its source excerpt. Uncertain items are flagged, never guessed."),
            ("03 · SHARE", "QR link with expiry & revoke", "Choose exactly what a doctor sees. Read-only, PIN-protected, time-limited."),
        ]):
            col.markdown(f'<div class="mb-step"><div class="k">{k}</div><div class="t">{t}</div><div class="d">{d}</div></div>', unsafe_allow_html=True)
        if st.session_state.pending:
            st.info("Documents are waiting for your review in **Documents**.")
    else:
        p = profile["patient"]
        c = counts()
        flagged = sum(1 for e in profile["entries"] if e["confidence"] != "high")
        st.markdown(
            '<div class="mb-hero" style="padding:2rem 2.4rem"><div class="mb-band"><div class="who">'
            f'<div class="mb-kicker">Health passport</div><h1>{ui.esc(p.get("name") or "Your passport")}</h1>'
            f"<p>Born {ui.esc(ui.fmt_date(p.get('date_of_birth'), 'en'))} · {ui.esc(p.get('sex') or '')}</p></div>"
            f'<div class="mb-chiprow">{ui.chip(len(profile["documents"]), "Documents")}{ui.chip(len(profile["entries"]), "Entries")}'
            f'{ui.chip(c["medication"], "Medications")}{ui.chip(c["lab"], "Lab results")}</div></div></div>',
            unsafe_allow_html=True,
        )
        left, right = st.columns([2.1, 1], gap="large")
        with left:
            st.markdown("### Recent activity")
            st.markdown(ui.timeline(sorted(profile["entries"], key=ai.sort_key, reverse=True)[:4], lang, group_by_year=False), unsafe_allow_html=True)
            if st.button("Open full timeline"):
                st.session_state["goto"] = "Medical Timeline"
                st.rerun()
        with right:
            st.markdown(list_card("Allergies", "allergy", [e for e in profile["entries"] if e["type"] == "allergy"], "None recorded"), unsafe_allow_html=True)
            st.markdown(list_card("Medications on record", "medication", sorted([e for e in profile["entries"] if e["type"] == "medication"], key=ai.sort_key, reverse=True), "None recorded", 5), unsafe_allow_html=True)
            st.markdown(f'<div class="mb-card" style="margin-bottom:.9rem;height:auto"><h4>To double-check</h4><div style="font-size:1.6rem;font-weight:800">{flagged}</div>'
                        '<span class="mb-mini">entries with lower confidence or flags</span></div>', unsafe_allow_html=True)
            with st.container(border=True):
                st.markdown("**Ready to see a doctor?**")
                st.caption("Create an expiring QR link with only the items you choose.")
                if st.button("Share passport", type="primary", use_container_width=True):
                    st.session_state["goto"] = "Share Health Passport"
                    st.rerun()
            with st.expander("Patient details"):
                with st.form("patient_form"):
                    nm = st.text_input("Name", profile["patient"].get("name", ""))
                    dob = st.text_input("Date of birth (YYYY-MM-DD)", profile["patient"].get("date_of_birth", ""))
                    sx = st.text_input("Sex", profile["patient"].get("sex", ""))
                    if st.form_submit_button("Save"):
                        profile["patient"] = {"name": nm, "date_of_birth": dob, "sex": sx}
                        store.save_profile(profile)
                        st.rerun()

elif page == "Medical Timeline":
    st.title("Medical Timeline")
    if not profile["entries"]:
        st.info("Your timeline is empty. Add documents in **Documents** first.")
    else:
        rail, mid, side = st.columns([1.1, 3.1, 1.25], gap="large")
        with rail:
            with st.container(border=True):
                st.markdown("**Filter**")
                picked = st.pills("Type", ui.GROUP_ORDER, selection_mode="multi", key="tl_filter",
                                  format_func=lambda t: ui.GROUP_LABEL[lang][t], label_visibility="collapsed")
                q = st.text_input("Search", placeholder="Search entries…", label_visibility="collapsed").strip().lower()
            st.markdown(f'<div class="mb-card" style="margin-top:.9rem;height:auto"><h4>By type</h4>{ui.counts_list(profile["entries"], lang)}</div>', unsafe_allow_html=True)
        shown = [e for e in profile["entries"]
                 if (not picked or e["type"] in picked)
                 and (not q or q in (title_of(e) + " " + (ui.tr(e, lang)[1] or "") + " " + e["title"]).lower())]
        with mid:
            st.caption(f"{len(shown)} of {len(profile['entries'])} entries · each links back to its source document")
            st.markdown(ui.timeline(shown, lang), unsafe_allow_html=True)
        with side:
            st.markdown(list_card("Allergies", "allergy", [e for e in profile["entries"] if e["type"] == "allergy"], "None recorded"), unsafe_allow_html=True)
            docs = sorted(profile["documents"], key=lambda d: d.get("doc_date") or "", reverse=True)
            if docs:
                st.markdown(f'<div class="mb-card" style="height:auto"><h4>Latest summary</h4><div style="font-size:.9rem;line-height:1.5">{ui.esc(docs[0]["summary"].get(lang, ""))}</div>'
                            f'<div class="mb-mini" style="margin-top:.5rem">{ui.esc(docs[0]["filename"])}</div></div>', unsafe_allow_html=True)

elif page == "My Documents":
    st.title("Documents")
    left, right = st.columns([2, 1.1], gap="large")
    with left:
        with st.container(border=True):
            up = st.file_uploader("Upload medical PDFs", type=["pdf"], accept_multiple_files=True)
            b1, b2, _ = st.columns([1.3, 1.5, 2])
            if b1.button("Analyse documents", type="primary", disabled=not up):
                process_files([(f.name, f.getvalue()) for f in up])
            if b2.button("Load sample records"):
                process_files(sample_files())
    with right:
        st.markdown('<div class="mb-card" style="height:auto"><h4>How it works</h4>'
                    '<div class="mb-list-row"><b>1</b><span>Upload PDFs or scans</span></div>'
                    '<div class="mb-list-row"><b>2</b><span>AI extracts values with source quotes</span></div>'
                    '<div class="mb-list-row"><b>3</b><span>You review, edit and confirm</span></div>'
                    '<div class="mb-list-row"><b>4</b><span>Entries join your timeline</span></div></div>', unsafe_allow_html=True)
    review_section()
    if profile["documents"]:
        st.subheader("In your passport")
        docs = profile["documents"]
        for i in range(0, len(docs), 2):
            cols = st.columns(2, gap="large")
            for col, d in zip(cols, docs[i:i + 2]):
                with col, st.container(border=True):
                    st.markdown(f"**{d['filename']}**")
                    st.caption(f"{d.get('facility') or ''}  ·  {d.get('doc_type', '').replace('_', ' ').title()}  ·  "
                               f"{ui.fmt_date(d.get('doc_date'), 'en')}  ·  {d['n_entries']} items")
                    path = store.pdf_path(d["id"])
                    a, b = st.columns(2)
                    if path.exists():
                        a.download_button("Original PDF", path.read_bytes(), file_name=d["filename"], mime="application/pdf", key=f"dl_{d['id']}", use_container_width=True)
                    if b.button("Remove", key=f"rm_{d['id']}", use_container_width=True):
                        profile["documents"] = [x for x in profile["documents"] if x["id"] != d["id"]]
                        profile["entries"] = [e for e in profile["entries"] if e["doc_id"] != d["id"]]
                        if path.exists():
                            path.unlink()
                        store.save_profile(profile)
                        st.rerun()
    elif not st.session_state.pending:
        st.info("No documents yet. Upload PDFs or load the sample records.")

elif page == "Medication History":
    st.title("Medications")
    meds = sorted([e for e in profile["entries"] if e["type"] == "medication"], key=ai.sort_key, reverse=True)
    allergies = [e for e in profile["entries"] if e["type"] == "allergy"]
    if allergies:
        st.markdown('<div class="mb-warn"><b>Allergies:</b> ' + "; ".join(ui.esc(title_of(e)) for e in allergies) + "</div>", unsafe_allow_html=True)
        st.write("")
    if not meds:
        st.info("No medications recorded yet.")
    else:
        for i in range(0, len(meds), 3):
            cols = st.columns(3, gap="medium")
            for col, e in zip(cols, meds[i:i + 3]):
                dose = " · ".join(x for x in (e.get("dosage"), e.get("frequency")) if x)
                det = ui.tr(e, lang)[1]
                col.markdown(
                    f'<div class="mb-medcard">{ui.pill("medication", lang)}<div class="nm">{ui.esc(title_of(e))}</div>'
                    f'<div class="meta">{ui.esc(dose)}</div><div class="meta">{ui.esc(det or "")}</div>'
                    f'<div class="meta" style="margin-top:.35rem"><b>{ui.esc(ui.fmt_date(e.get("date"), lang))}</b></div>'
                    f'<div class="src">{ui.esc(e.get("filename", ""))} · p.{ui.esc(e.get("page", 1))}</div></div>',
                    unsafe_allow_html=True)
        st.caption("Medication names, doses and frequencies are shown exactly as documented.")

elif page == "AI Medical Summary":
    st.title("AI Medical Summary")
    st.markdown('<div class="mb-note">Summaries only restate what the documents say. MediBridge does not diagnose or recommend treatment.</div>', unsafe_allow_html=True)
    st.write("")
    if not profile["documents"]:
        st.info("Add documents first.")
    else:
        main_col, snap = st.columns([2.2, 1], gap="large")
        with main_col:
            st.subheader("Per document")
            for d in sorted(profile["documents"], key=lambda d: d.get("doc_date") or "", reverse=True):
                st.markdown(f'<div class="mb-card" style="margin-bottom:.8rem;height:auto"><h4>{ui.esc(d["filename"])} · {ui.esc(ui.fmt_date(d.get("doc_date"), lang))}</h4>{ui.esc(d["summary"].get(lang, ""))}</div>', unsafe_allow_html=True)
        with snap:
            for t, heading in [("allergy", "Allergies"), ("diagnosis", "Diagnoses (as documented)"), ("medication", "Medications")]:
                items = sorted([e for e in profile["entries"] if e["type"] == t], key=ai.sort_key, reverse=True)
                if items:
                    st.markdown(list_card(heading, t, items, "None", 6), unsafe_allow_html=True)
            st.download_button("Download summary (.txt)", summary_text(), file_name=f"medibridge_summary_{lang}.txt", type="primary", use_container_width=True)

elif page == "Share Health Passport":
    st.title("Share passport")
    if not profile["entries"]:
        st.info("Add documents first.")
        st.stop()
    st.markdown('<div class="mb-note">The QR code contains only a random access link – never medical data. The doctor sees exactly the items you tick, read-only, until the link expires or you revoke it.</div>', unsafe_allow_html=True)
    st.write("")
    ents = sorted(profile["entries"], key=ai.sort_key, reverse=True)
    default_types = {"allergy", "medication", "diagnosis"}
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown("#### 1 · Choose what to share")
        df = pd.DataFrame([{"Share": e["type"] in default_types, "Type": ui.TYPE_LABEL["en"][e["type"]],
                            "Date": ui.fmt_date(e.get("date"), "en"), "Item": title_of(e)} for e in ents])
        sel = st.data_editor(df, key="share_sel", hide_index=True, disabled=["Type", "Date", "Item"])
        chosen = [e for e, s in zip(ents, sel["Share"].tolist()) if s]
        st.caption(f"{len(chosen)} of {len(ents)} items selected – nothing else is reachable through the link.")
        st.markdown("#### 2 · Access rules")
        o1, o2 = st.columns(2)
        durations = {"2 minutes (demo)": 2, "15 minutes": 15, "1 hour": 60, "24 hours": 1440, "7 days": 10080}
        dur = o1.selectbox("Link expires after", list(durations), index=2)
        pin = o2.text_input("Access PIN (optional)", value=st.session_state.share_pin, max_chars=8,
                            help="The doctor must enter this PIN. Tell it to them in person.")
        ident = st.checkbox("Include name & date of birth", value=True)
        inc_sum = st.checkbox("Also include AI document summaries", value=False,
                              help="Summaries cover whole documents and may mention items you did not tick above.")
        with st.expander("Link settings"):
            base = st.text_input("Public app URL", value=secret("MEDIBRIDGE_BASE_URL", "http://localhost:8501"),
                                 help="Must be reachable from the doctor's phone (your deployed URL, or a tunnel / LAN address when running locally).")
        if st.button("Generate secure link & QR", type="primary", disabled=not chosen):
            summaries = [{"title": d["filename"], "text": d["summary"]} for d in profile["documents"]] if inc_sum else []
            token = share.create_share(profile["patient"], chosen, summaries, durations[dur], pin.strip() or None, ident)
            st.session_state.last_share = {"token": token, "pin": pin.strip(), "base": base}
    with right:
        st.markdown("#### What the doctor will see")
        st.markdown(f'<div class="mb-card" style="height:auto;margin-bottom:.9rem"><h4>Selected items</h4>{ui.counts_list(chosen, "en")}</div>', unsafe_allow_html=True)
        last = st.session_state.get("last_share")
        if last:
            status, rec = share.get_share(last["token"])
            url = f"{last['base'].rstrip('/')}/?share={last['token']}"
            with st.container(border=True):
                st.image(share.qr_png(url), width=220)
                st.markdown(f"**Status:** {status}" + (f" · expires {ui.esc(rec['expires_at'][11:16])} UTC" if rec else ""))
                st.code(url, language=None)
                if last["pin"]:
                    st.markdown(f"**PIN:** `{last['pin']}`")
                st.link_button("Open doctor view", url, use_container_width=True)
        else:
            st.caption("Generate a link to see the QR code here.")

    st.markdown("#### 3 · Active & past links")
    shares = share.list_shares()
    if not shares:
        st.caption("No links created yet.")
    for tok, rec in shares[:8]:
        stt = share.share_status(rec)
        r1, r2, r3, r4, r5 = st.columns([1.2, 2.4, 1, 1, 1])
        colr = {"active": "b-ok", "expired": "b-mid", "revoked": "b-low"}[stt]
        r1.markdown(f'<span class="badge {colr}">{stt}</span>', unsafe_allow_html=True)
        r2.markdown(f"Created {rec['created_at'][11:16]} UTC · expires {rec['expires_at'][11:16]}")
        r3.markdown(f"{len(rec['entries'])} items")
        r4.markdown(f"{rec.get('views', 0)} views")
        if stt == "active" and r5.button("Revoke", key=f"rev_{tok}"):
            share.revoke_share(tok)
            st.rerun()