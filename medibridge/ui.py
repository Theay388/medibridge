"""Styling + HTML building blocks (timeline cards, stat tiles, pills)."""
from __future__ import annotations

from html import escape as _esc

TYPE_COLOR = {
    "diagnosis": "#2563eb", "medication": "#0d9488", "lab": "#7c3aed", "vaccination": "#16a34a",
    "allergy": "#dc2626", "procedure": "#ea580c", "consultation": "#0891b2", "other": "#64748b",
}
TYPE_LABEL = {
    "en": {"diagnosis": "Diagnosis", "medication": "Medication", "lab": "Lab result", "vaccination": "Vaccination",
           "allergy": "Allergy", "procedure": "Procedure", "consultation": "Consultation", "other": "Other"},
    "de": {"diagnosis": "Diagnose", "medication": "Medikament", "lab": "Laborwert", "vaccination": "Impfung",
           "allergy": "Allergie", "procedure": "Eingriff", "consultation": "Konsultation", "other": "Sonstiges"},
}
GROUP_LABEL = {
    "en": {"diagnosis": "Diagnoses", "medication": "Medications", "lab": "Lab results", "vaccination": "Vaccinations",
           "allergy": "Allergies", "procedure": "Procedures", "consultation": "Consultations", "other": "Other"},
    "de": {"diagnosis": "Diagnosen", "medication": "Medikamente", "lab": "Laborwerte", "vaccination": "Impfungen",
           "allergy": "Allergien", "procedure": "Eingriffe", "consultation": "Konsultationen", "other": "Sonstiges"},
}
GROUP_ORDER = ["allergy", "medication", "diagnosis", "lab", "vaccination", "procedure", "consultation", "other"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp button, .stApp input, .stApp textarea, .stApp [data-baseweb] { font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif; }
span[data-testid="stIconMaterial"], .material-symbols-rounded, .material-icons { font-family: 'Material Symbols Rounded' !important; }
.stApp { background: #ffffff; }
#MainMenu, footer, .stAppDeployButton, [data-testid="stAppDeployButton"], .stDeployButton { visibility: hidden; display: none; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.6rem; padding-bottom: 4rem; max-width: 1120px; }
section[data-testid="stSidebar"] { background: #f0fdfa; border-right: 1px solid #ccfbf1; }
section[data-testid="stSidebar"] .block-container { padding-top: 1.2rem; }
h1, h2, h3 { letter-spacing: -0.02em; color: #0f172a; }
.mb-brand { display:flex; align-items:center; gap:10px; margin-bottom:.2rem; }
.mb-logo { width:34px; height:34px; border-radius:10px; background:linear-gradient(135deg,#0d9488,#2563eb);
  display:flex; align-items:center; justify-content:center; color:#fff; font-weight:800; font-size:18px; }
.mb-brand-name { font-weight:800; font-size:1.25rem; color:#0f172a; letter-spacing:-0.02em; }
.mb-tag { color:#475569; font-size:.78rem; margin-bottom:1rem; }
.mb-hero { background:linear-gradient(135deg,#0f766e 0%,#0e7490 55%,#2563eb 100%); color:#fff;
  border-radius:22px; padding:2rem 2.2rem; margin-bottom:1.2rem; box-shadow:0 10px 30px rgba(13,148,136,.18); }
.mb-hero h1 { color:#fff; font-size:2.1rem; margin:0 0 .4rem 0; font-weight:800; }
.mb-hero p { color:rgba(255,255,255,.88); margin:0; font-size:1.02rem; max-width:640px; line-height:1.55; }
.mb-hero .mb-kicker { text-transform:uppercase; letter-spacing:.12em; font-size:.72rem; font-weight:700; opacity:.8; margin-bottom:.5rem; }
.mb-card { background:#fff; border:1px solid #e2e8f0; border-radius:16px; padding:1rem 1.2rem;
  box-shadow:0 1px 2px rgba(15,23,42,.04), 0 4px 16px rgba(15,23,42,.03); height:100%; }
.mb-card h4 { margin:0 0 .5rem 0; font-size:.78rem; text-transform:uppercase; letter-spacing:.08em; color:#64748b; font-weight:700; }
.mb-stat { background:#fff; border:1px solid #e2e8f0; border-radius:16px; padding:.9rem 1.1rem; }
.mb-stat .n { font-size:1.9rem; font-weight:800; color:#0f172a; line-height:1.1; }
.mb-stat .l { font-size:.78rem; color:#64748b; font-weight:600; text-transform:uppercase; letter-spacing:.06em; }
.mb-step { background:#f8fafc; border:1px solid #e2e8f0; border-radius:16px; padding:1rem 1.1rem; }
.mb-step .k { color:#0d9488; font-weight:800; font-size:.8rem; letter-spacing:.08em; }
.mb-step .t { font-weight:700; margin:.2rem 0; color:#0f172a; }
.mb-step .d { color:#475569; font-size:.88rem; line-height:1.45; }
.pill { display:inline-block; padding:2px 10px; border-radius:999px; font-size:.72rem; font-weight:700; letter-spacing:.02em; }
.badge { display:inline-block; padding:2px 8px; border-radius:8px; font-size:.7rem; font-weight:600; }
.b-ok { background:#dcfce7; color:#166534; } .b-mid { background:#fef3c7; color:#92400e; } .b-low { background:#fee2e2; color:#991b1b; }
.tl { position:relative; margin:.4rem 0 0 12px; border-left:2px solid #e2e8f0; padding-left:24px; }
.tl-year { font-weight:800; color:#0f172a; font-size:1.05rem; margin:1.1rem 0 .6rem -24px; padding-left:24px; }
.tl-item { position:relative; margin-bottom:12px; }
.tl-dot { position:absolute; left:-32px; top:20px; width:14px; height:14px; border-radius:50%; background:var(--c);
  border:3px solid #fff; box-shadow:0 0 0 2px var(--c); }
.tl-card { background:#fff; border:1px solid #e2e8f0; border-radius:14px; padding:.8rem 1rem;
  box-shadow:0 1px 2px rgba(15,23,42,.04); }
.tl-top { display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin-bottom:.35rem; }
.tl-date { color:#64748b; font-size:.82rem; font-weight:600; }
.tl-title { font-weight:700; color:#0f172a; font-size:1rem; }
.tl-facts { margin-top:.2rem; color:#0f172a; font-size:.92rem; }
.tl-facts .muted, .muted { color:#64748b; }
.tl-details { margin-top:.2rem; color:#475569; font-size:.88rem; line-height:1.45; }
.tl-flag { margin-top:.4rem; background:#fffbeb; border:1px solid #fde68a; color:#92400e; border-radius:8px;
  padding:3px 8px; font-size:.78rem; display:inline-block; margin-right:6px; }
.tl-src { margin-top:.5rem; font-size:.76rem; color:#64748b; }
.tl-src summary { cursor:pointer; color:#0f766e; font-weight:600; }
.tl-src blockquote { margin:.35rem 0 0 0; padding:.4rem .7rem; border-left:3px solid #99f6e4; background:#f0fdfa;
  color:#134e4a; font-family:ui-monospace,Menlo,monospace; font-size:.76rem; border-radius:0 8px 8px 0; }
.mb-note { background:#f0f9ff; border:1px solid #bae6fd; color:#075985; border-radius:12px; padding:.6rem .9rem; font-size:.84rem; }
.mb-warn { background:#fffbeb; border:1px solid #fde68a; color:#92400e; border-radius:12px; padding:.6rem .9rem; font-size:.84rem; }
.mb-deny { text-align:center; padding:3rem 1rem; border:1px dashed #fca5a5; border-radius:18px; background:#fef2f2; color:#991b1b; }
.mb-deny h2 { color:#991b1b; margin-bottom:.3rem; }
.mb-qr { background:#fff; border:1px solid #e2e8f0; border-radius:18px; padding:1rem; display:inline-block; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] { background:#0d9488; border:0; border-radius:10px; font-weight:600; }
.stButton > button[kind="primary"]:hover { background:#0f766e; }
.stButton > button, .stDownloadButton > button, .stLinkButton > a { border-radius:10px; }
</style>
"""


def esc(x) -> str:
    return _esc("" if x is None else str(x), quote=True)


def fmt_date(d: str | None, lang: str = "en") -> str:
    if not d:
        return "Undated" if lang == "en" else "Ohne Datum"
    parts = d.split("-")
    try:
        if len(parts) == 3:
            y, m, day = parts
            return f"{int(day)} {MONTHS[int(m) - 1]} {y}" if lang == "en" else f"{day}.{m}.{y}"
        if len(parts) == 2:
            y, m = parts
            return f"{MONTHS[int(m) - 1]} {y}" if lang == "en" else f"{m}.{y}"
    except (ValueError, IndexError):
        return d
    return parts[0]


def tr(e: dict, lang: str) -> tuple[str, str | None]:
    t = (e.get("t") or {}).get(lang)
    if t:
        return t.get("title") or e["title"], t.get("details")
    return e["title"], e.get("details")


def pill(type_: str, lang: str = "en") -> str:
    c = TYPE_COLOR.get(type_, "#64748b")
    return f'<span class="pill" style="background:{c}16;color:{c}">{esc(TYPE_LABEL[lang].get(type_, type_))}</span>'


def stat(n, label: str) -> str:
    return f'<div class="mb-stat"><div class="n">{esc(n)}</div><div class="l">{esc(label)}</div></div>'


def _facts(e: dict, lang: str) -> str:
    bits = []
    if e.get("value"):
        v = esc(e["value"]) + (f" {esc(e['unit'])}" if e.get("unit") else "")
        ref = f' <span class="muted">· {"ref" if lang == "en" else "Referenz"} {esc(e["reference_range"])}</span>' if e.get("reference_range") else ""
        bits.append(f"<b>{v}</b>{ref}")
    dose = " · ".join(x for x in (e.get("dosage"), e.get("frequency")) if x)
    if dose:
        bits.append(esc(dose))
    if e.get("provider") and e["type"] != "consultation":
        bits.append(f'<span class="muted">{esc(e["provider"])}</span>')
    return f'<div class="tl-facts">{" &nbsp;|&nbsp; ".join(bits)}</div>' if bits else ""


def entry_card(e: dict, lang: str = "en", show_source: bool = True) -> str:
    title, details = tr(e, lang)
    date = fmt_date(e.get("date"), lang)
    if e.get("end_date"):
        date += f" – {fmt_date(e['end_date'], lang)}"
    badge = ""
    if show_source:
        conf = e.get("confidence", "high")
        if conf == "high" and e.get("verified"):
            badge = '<span class="badge b-ok">✓ matches source</span>'
        elif conf == "high":
            badge = '<span class="badge b-ok">high confidence</span>'
        elif conf == "medium":
            badge = '<span class="badge b-mid">needs a look</span>'
        else:
            badge = '<span class="badge b-low">check carefully</span>'
    det = f'<div class="tl-details">{esc(details)}</div>' if details else ""
    flags = ""
    if show_source:
        flags = "".join(f'<span class="tl-flag">⚑ {esc(f)}</span>' for f in e.get("flags") or [])
    src = ""
    if show_source and e.get("filename"):
        quote = f"<details><summary>source excerpt</summary><blockquote>{esc(e.get('source_quote'))}</blockquote></details>" if e.get("source_quote") else ""
        src = f'<div class="tl-src">{esc(e["filename"])} · p.{esc(e.get("page") or 1)} {quote}</div>'
    c = TYPE_COLOR.get(e["type"], "#64748b")
    return (
        f'<div class="tl-item"><div class="tl-dot" style="--c:{c}"></div><div class="tl-card">'
        f'<div class="tl-top">{pill(e["type"], lang)}<span class="tl-date">{esc(date)}</span>{badge}</div>'
        f'<div class="tl-title">{esc(title)}</div>{_facts(e, lang)}{det}{flags}{src}</div></div>'
    )


def timeline(entries: list[dict], lang: str = "en", show_source: bool = True, group_by_year: bool = True) -> str:
    items = sorted(entries, key=lambda e: e.get("date") or "", reverse=True)
    out, last = ['<div class="tl">'], None
    for e in items:
        year = (e.get("date") or "")[:4] or ("Undated" if lang == "en" else "Ohne Datum")
        if group_by_year and year != last:
            out.append(f'<div class="tl-year">{esc(year)}</div>')
            last = year
        out.append(entry_card(e, lang, show_source))
    out.append("</div>")
    return "".join(out)
