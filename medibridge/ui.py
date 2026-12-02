"""Styling + HTML building blocks (timeline cards, stat tiles, pills)."""
from __future__ import annotations

import base64
from html import escape as _esc

from .share import qr_png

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
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp button, .stApp input, .stApp textarea, .stApp [data-baseweb] { font-family: 'Inter', -apple-system, 'Segoe UI', sans-serif; }
span[data-testid="stIconMaterial"], .material-symbols-rounded, .material-icons { font-family: 'Material Symbols Rounded' !important; }
.stApp { background: #ffffff; }
#MainMenu, footer, .stAppDeployButton, [data-testid="stAppDeployButton"], .stDeployButton { visibility: hidden; display: none; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.6rem; padding-bottom: 4rem; max-width: 1120px; }
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#f8fcfc 0%,#eef6f7 100%); border-right: 1px solid #e3eef0; }
section[data-testid="stSidebar"] .block-container { padding-top: 1.2rem; }
h1, h2, h3 { letter-spacing: -0.02em; color: #0b1f2a; }
.stApp h1 { font-family:'Instrument Serif', Georgia, serif; font-weight:400; font-size:2.9rem; letter-spacing:-0.015em; }
.stApp h3 { font-weight:700; font-size:1.15rem; }
.mb-brand { display:flex; align-items:center; gap:10px; margin-bottom:.2rem; }
.mb-logo { width:34px; height:34px; border-radius:11px; background:linear-gradient(135deg,#14b8a6,#2563eb); box-shadow:0 6px 14px -6px rgba(20,184,166,.7);
  display:flex; align-items:center; justify-content:center; color:#fff; font-weight:800; font-size:18px; }
.mb-brand-name { font-weight:800; font-size:1.25rem; color:#0f172a; letter-spacing:-0.02em; }
.mb-tag { color:#475569; font-size:.78rem; margin-bottom:1rem; }
.mb-hero { position:relative; overflow:hidden; color:#fff; border-radius:28px; padding:3rem 3rem 2.8rem; margin-bottom:1.4rem;
  background: radial-gradient(900px 380px at 88% -25%, rgba(45,212,191,.42), transparent 62%),
              radial-gradient(700px 360px at -5% 125%, rgba(96,165,250,.38), transparent 60%),
              linear-gradient(135deg,#082f3a 0%,#0b3d4a 45%,#12315c 100%);
  box-shadow:0 24px 48px -20px rgba(8,47,58,.55), inset 0 1px 0 rgba(255,255,255,.08); }
.mb-hero::after { content:''; position:absolute; inset:0; pointer-events:none; opacity:.5;
  background-image: linear-gradient(rgba(255,255,255,.04) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.04) 1px, transparent 1px);
  background-size: 44px 44px; mask-image: linear-gradient(120deg, transparent 20%, #000 80%); -webkit-mask-image: linear-gradient(120deg, transparent 20%, #000 80%); }
.mb-hero > * { position:relative; z-index:1; }
.mb-hero h1 { color:#fff; font-family:'Instrument Serif', Georgia, serif; font-weight:400; font-size:3.4rem; line-height:1.04; margin:0 0 .6rem 0; padding:0 !important; letter-spacing:-0.02em; }
.mb-hero p { color:rgba(236,254,255,.84); margin:0; font-size:1.06rem; max-width:620px; line-height:1.6; }
.mb-hero .mb-kicker { display:inline-block; text-transform:uppercase; letter-spacing:.14em; font-size:.68rem; font-weight:700; color:#99f6e4;
  background:rgba(153,246,228,.1); border:1px solid rgba(153,246,228,.25); border-radius:999px; padding:4px 12px; margin-bottom:1.1rem; }
.mb-card { background:#fff; border:1px solid #e6ecf1; border-radius:20px; padding:1.1rem 1.3rem;
  box-shadow:0 1px 0 rgba(15,23,42,.02), 0 14px 30px -18px rgba(15,23,42,.18); height:100%; }
.mb-card h4 { margin:0 0 .5rem 0; font-size:.78rem; text-transform:uppercase; letter-spacing:.08em; color:#64748b; font-weight:700; }
.mb-stat { background:linear-gradient(180deg,#fff,#f8fbfc); border:1px solid #e6ecf1; border-radius:20px; padding:1rem 1.2rem;
  box-shadow:0 14px 30px -20px rgba(15,23,42,.2); }
.mb-stat .n { font-family:'Instrument Serif', Georgia, serif; font-size:2.6rem; font-weight:400; color:#0b1f2a; line-height:1.05; }
.mb-stat .l { font-size:.78rem; color:#64748b; font-weight:600; text-transform:uppercase; letter-spacing:.06em; }
.mb-step { background:#fff; border:1px solid #e6ecf1; border-top:3px solid #14b8a6; border-radius:18px; padding:1.1rem 1.2rem; box-shadow:0 14px 30px -20px rgba(15,23,42,.2); height:100%; }
.mb-step .k { color:#0d9488; font-weight:800; font-size:.8rem; letter-spacing:.08em; }
.mb-step .t { font-weight:700; margin:.2rem 0; color:#0f172a; }
.mb-step .d { color:#475569; font-size:.88rem; line-height:1.45; }
.pill { display:inline-block; padding:2px 10px; border-radius:999px; font-size:.72rem; font-weight:700; letter-spacing:.02em; }
.badge { display:inline-block; padding:2px 8px; border-radius:8px; font-size:.7rem; font-weight:600; }
.b-ok { background:#dcfce7; color:#166534; } .b-mid { background:#fef3c7; color:#92400e; } .b-low { background:#fee2e2; color:#991b1b; }
.tl { position:relative; margin:.4rem 0 0 12px; border-left:2px solid #e2e8f0; padding-left:24px; }
.tl-year { font-family:'Instrument Serif', Georgia, serif; font-weight:400; color:#0b1f2a; font-size:1.7rem; margin:1.1rem 0 .6rem -24px; padding-left:24px; }
.tl-item { position:relative; margin-bottom:12px; }
.tl-dot { position:absolute; left:-32px; top:20px; width:14px; height:14px; border-radius:50%; background:var(--c);
  border:3px solid #fff; box-shadow:0 0 0 2px var(--c); }
.tl-card { background:#fff; border:1px solid #e6ecf1; border-radius:18px; padding:.95rem 1.15rem;
  box-shadow:0 10px 24px -18px rgba(15,23,42,.22); transition:transform .15s ease, box-shadow .15s ease; }
.tl-card:hover { transform:translateY(-1px); box-shadow:0 16px 30px -18px rgba(15,23,42,.3); }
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
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] { background:linear-gradient(135deg,#0d9488,#0e7490); border:0; border-radius:12px; font-weight:600; box-shadow:0 8px 18px -8px rgba(13,148,136,.55); }
.stButton > button[kind="primary"]:hover { filter:brightness(1.07); }
.stButton > button, .stDownloadButton > button, .stLinkButton > a { border-radius:10px; }

/* ---------- Modern health-tech theme (overrides) ---------- */
.stApp { color:#0f172a;
  background: radial-gradient(900px 480px at 100% -8%, rgba(45,212,191,.12), transparent 60%),
              radial-gradient(700px 420px at -8% 8%, rgba(99,102,241,.08), transparent 60%), #f5f8fc; }
section[data-testid="stSidebar"] { background: rgba(255,255,255,.78); backdrop-filter: blur(14px); border-right:1px solid #e2e8f0; }
h1, h2, h3, h4 { font-family:'Plus Jakarta Sans','Inter',sans-serif; color:#0b1220; letter-spacing:-0.03em; }
.stApp h1 { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:2.5rem; letter-spacing:-0.04em; }
.stApp h3 { font-weight:700; font-size:1.15rem; }
.mb-logo { background:linear-gradient(135deg,#14b8a6 0%,#3b82f6 60%,#8b5cf6 100%); box-shadow:0 10px 22px -8px rgba(59,130,246,.65);
  border-radius:12px; font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:17px; color:#fff; }
.mb-brand-name { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:1.3rem; letter-spacing:-0.03em; }
.mb-tag { color:#64748b; }
.mb-hero { position:relative; overflow:hidden; color:#fff; border-radius:28px; padding:3.4rem 3.2rem 3.1rem; margin-bottom:1.4rem;
  border:1px solid rgba(255,255,255,.08);
  background: radial-gradient(520px 280px at 92% -5%, rgba(34,211,238,.50), transparent 62%),
              radial-gradient(560px 340px at 62% 125%, rgba(139,92,246,.45), transparent 60%),
              radial-gradient(480px 300px at -2% 0%, rgba(20,184,166,.40), transparent 60%),
              linear-gradient(160deg,#08101f 0%,#0b1d38 100%);
  box-shadow:0 34px 64px -34px rgba(15,23,42,.7), inset 0 1px 0 rgba(255,255,255,.14); }
.mb-hero h1 { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:3.3rem; line-height:1.04; letter-spacing:-0.045em;
  max-width:780px; margin:0 0 .9rem 0; padding:0 !important;
  background:linear-gradient(90deg,#ffffff 0%,#b6f5ff 55%,#cdbcff 100%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.mb-hero p { color:rgba(222,238,255,.80); font-size:1.08rem; max-width:600px; line-height:1.6; }
.mb-hero .mb-kicker { color:#7dd3fc; background:rgba(125,211,252,.09); border:1px solid rgba(125,211,252,.32); letter-spacing:.16em; }
.mb-card, .mb-stat, .mb-step, .tl-card { background:rgba(255,255,255,.92); border:1px solid #e2e8f0; border-radius:18px;
  box-shadow:0 1px 2px rgba(15,23,42,.04), 0 14px 30px -18px rgba(37,99,235,.22); }
.mb-card h4, .mb-stat .l { color:#64748b; letter-spacing:.1em; font-weight:700; }
.mb-stat .n { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:2.2rem; letter-spacing:-0.04em;
  background:linear-gradient(135deg,#0f766e,#2563eb); -webkit-background-clip:text; background-clip:text; color:transparent; }
.mb-step { position:relative; overflow:hidden; border-top:1px solid #e2e8f0; padding:1.4rem 1.4rem 1.3rem; min-height:190px; }
.mb-step::before { content:''; position:absolute; left:0; right:0; top:0; height:3px; background:linear-gradient(90deg,#14b8a6,#3b82f6,#8b5cf6); }
.mb-step .k { color:#0d9488; letter-spacing:.14em; }
.mb-step .t { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:700; font-size:1.15rem; letter-spacing:-0.02em; color:#0b1220; }
.mb-step .d { color:#64748b; }
.tl { border-left:2px solid #dbe4f0; }
.tl-year { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:1.25rem; letter-spacing:-0.03em; color:#0b1220; }
.tl-dot { width:12px; height:12px; left:-32px; top:22px; border:2px solid #fff; box-shadow:0 0 0 4px rgba(20,184,166,.20); }
.tl-card:hover { transform:translateY(-2px); border-color:#c7d7ef; box-shadow:0 20px 38px -20px rgba(59,130,246,.40); }
.tl-title { font-weight:700; letter-spacing:-0.01em; }
.tl-src summary { color:#0d9488; }
.pill { letter-spacing:.03em; font-weight:700; }
.mb-note { background:#eef6ff; border:1px solid #cfe3ff; color:#1e40af; }
.mb-warn { background:#fff8e6; border:1px solid #fde4a0; color:#8a5a00; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] { background:linear-gradient(135deg,#14b8a6 0%,#3b82f6 100%);
  border:0; border-radius:12px; font-weight:700; padding:.5rem 1.4rem; box-shadow:0 12px 26px -12px rgba(59,130,246,.75); }
.stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover { filter:brightness(1.08); background:linear-gradient(135deg,#14b8a6 0%,#3b82f6 100%); }
.stButton > button:not([kind="primary"]), .stLinkButton > a { border:1px solid #dbe4f0; border-radius:12px; background:#fff; color:#0f172a; }

/* ---------- Layout system (top nav, split hero, bento, rails) ---------- */
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display:none !important; }
.block-container { max-width:1240px; padding-top:3.4rem; }
header[data-testid="stHeader"] { background:transparent; }
.mb-topbrand { display:flex; align-items:center; gap:10px; white-space:nowrap; }
.mb-topbrand .mb-logo { flex:0 0 34px; }
.mb-rule { height:1px; background:linear-gradient(90deg,transparent,#d9e3f0 12%,#d9e3f0 88%,transparent); margin:.2rem 0 1.4rem; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:18px !important; border-color:#e2e8f0 !important;
  background:rgba(255,255,255,.92); box-shadow:0 1px 2px rgba(15,23,42,.04), 0 14px 30px -20px rgba(37,99,235,.22); }
.mb-hero-split { display:flex; gap:2.4rem; align-items:center; justify-content:space-between; flex-wrap:wrap; }
.mb-hero-left { flex:1 1 440px; min-width:300px; }
.mb-hero-left h1 { font-size:3.1rem !important; }
.pm { flex:0 0 340px; background:rgba(255,255,255,.08); border:1px solid rgba(255,255,255,.2); border-radius:24px; padding:20px 22px;
  backdrop-filter:blur(12px); box-shadow:0 30px 50px -30px rgba(0,0,0,.6), inset 0 1px 0 rgba(255,255,255,.18); color:#fff; transform:rotate(1.2deg); }
.pm-top { display:flex; align-items:center; gap:10px; font-weight:700; font-size:.82rem; letter-spacing:.02em; margin-bottom:16px; }
.pm-live { margin-left:auto; font-size:.62rem; letter-spacing:.14em; color:#6ee7b7; font-weight:700; }
.pm-name { font-family:'Plus Jakarta Sans','Inter',sans-serif; font-weight:800; font-size:1.55rem; letter-spacing:-0.03em; }
.pm-sub { color:rgba(226,240,255,.7); font-size:.8rem; margin-bottom:12px; }
.pm-chips { display:flex; flex-wrap:wrap; gap:6px; margin-bottom:16px; }
.pm-chips span { background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.16); border-radius:999px; padding:4px 10px; font-size:.72rem; font-weight:600; }
.pm-qr { display:flex; align-items:center; gap:14px; background:rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.14); border-radius:16px; padding:12px; }
.pm-qr img { width:92px; height:92px; border-radius:10px; background:#fff; padding:5px; }
.pm-k { font-size:.62rem; letter-spacing:.14em; color:#7dd3fc; font-weight:700; }
.pm-t { font-weight:800; font-size:1.05rem; margin:2px 0; }
.pm-s { font-size:.74rem; color:rgba(226,240,255,.7); }
.mb-band { display:flex; align-items:center; justify-content:space-between; gap:1.5rem; flex-wrap:wrap; }
.mb-band .who h1 { color:#fff; margin:0; padding:0 !important; font-size:2.2rem !important; background:none; -webkit-text-fill-color:#fff; }
.mb-band .who p { margin:.2rem 0 0 0; color:rgba(222,238,255,.75); }
.mb-chiprow { display:flex; gap:10px; flex-wrap:wrap; }
.mb-chip { background:rgba(255,255,255,.09); border:1px solid rgba(255,255,255,.16); border-radius:14px; padding:.55rem .9rem; min-width:92px; }
.mb-chip b { display:block; font-family:'Plus Jakarta Sans','Inter',sans-serif; font-size:1.4rem; font-weight:800; letter-spacing:-0.03em; }
.mb-chip span { font-size:.66rem; letter-spacing:.1em; text-transform:uppercase; color:rgba(222,238,255,.7); font-weight:600; }
.mb-trust { display:flex; gap:10px; flex-wrap:wrap; margin:.2rem 0 1.2rem; }
.mb-trust span { background:#fff; border:1px solid #e2e8f0; border-radius:999px; padding:6px 14px; font-size:.8rem; font-weight:600; color:#334155; }
.mb-trust span::before { content:'●'; color:#14b8a6; margin-right:7px; font-size:.65rem; }
.mb-list-row { display:flex; align-items:center; gap:10px; margin-bottom:.45rem; font-size:.92rem; }
.mb-mini { font-size:.78rem; color:#64748b; }
.mb-count { display:flex; justify-content:space-between; padding:.3rem 0; font-size:.9rem; border-bottom:1px dashed #e8edf4; }
.mb-count:last-child { border-bottom:0; }
.mb-count b { font-weight:700; }
.mb-medcard { background:rgba(255,255,255,.95); border:1px solid #e2e8f0; border-radius:18px; padding:1rem 1.1rem; height:100%;
  box-shadow:0 14px 30px -20px rgba(37,99,235,.22); margin-bottom:.9rem; }
.mb-medcard .nm { font-weight:700; font-size:1rem; letter-spacing:-0.01em; margin:.5rem 0 .15rem; }
.mb-medcard .meta { color:#475569; font-size:.86rem; }
.mb-medcard .src { color:#94a3b8; font-size:.74rem; margin-top:.5rem; }

/* ---------- Soft sky theme (Lyra-style): light canvas, floating pill nav, navy pills, serif accent ---------- */
@import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, .stApp, .stApp p, .stApp label, .stApp li, .stApp button, .stApp input, .stApp textarea { font-family:'DM Sans','Inter',sans-serif; }
.stApp { background:linear-gradient(180deg,#eaf4ff 0%,#f6faff 340px,#ffffff 700px) fixed; }
.stApp h1, .stApp h2, .stApp h3 { font-family:'DM Sans','Inter',sans-serif; color:#0b1b3a; }
.stApp h1 { font-weight:600; letter-spacing:-0.03em; }
.stApp h1 em, .mb-hero h1 em { font-family:'Instrument Serif',Georgia,serif; font-style:italic; font-weight:400; letter-spacing:-0.01em; }
.mb-brand-name { font-weight:600; letter-spacing:-0.02em; color:#0b1b3a; }
.mb-logo { background:#0a3d91; box-shadow:none; border-radius:10px; }
/* floating nav pill */
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) { background:rgba(255,255,255,.78); backdrop-filter:blur(10px); border:1px solid rgba(255,255,255,.9);
  border-radius:18px; padding:.55rem .9rem; box-shadow:0 10px 30px -18px rgba(10,61,145,.35); }
.mb-rule { display:none; }
[data-testid="stSegmentedControl"] button, [data-testid="stBaseButton-segmented_control"], [data-testid="stBaseButton-segmented_controlActive"] { border:0 !important; background:transparent !important; box-shadow:none !important; color:#1e293b !important; font-weight:500; }
[data-testid="stBaseButton-segmented_controlActive"] { background:#dbeafe !important; color:#0a3d91 !important; border-radius:999px !important; }
/* hero: soft sky panel, dark text */
.mb-hero { background:linear-gradient(135deg,#bfe0ff 0%,#9fd0ff 55%,#c9e6ff 100%) !important; color:#0b1b3a; border:0; box-shadow:0 30px 60px -40px rgba(10,61,145,.45); }
.mb-hero::before, .mb-hero::after { display:none !important; }
.mb-hero h1, .mb-hero-left h1 { color:#0b1b3a !important; -webkit-text-fill-color:#0b1b3a !important; background:none !important; font-family:'DM Sans','Inter',sans-serif; font-weight:600; letter-spacing:-0.035em; }
.mb-hero p { color:#274066 !important; }
.mb-hero .mb-kicker { color:#0a3d91; background:rgba(255,255,255,.55); border:1px solid rgba(255,255,255,.8); }
.pm { background:rgba(255,255,255,.72); border:1px solid rgba(255,255,255,.9); color:#0b1b3a; backdrop-filter:blur(14px); box-shadow:0 30px 50px -30px rgba(10,61,145,.45); }
.pm-live { color:#0f9f6e; } .pm-sub, .pm-s { color:#475b7a; } .pm-k { color:#0a3d91; }
.pm-chips span { background:#fff; border:1px solid #dbe7f7; color:#17325f; }
.pm-qr { background:#f3f8ff; border:1px solid #dbe7f7; } .pm-qr img { border:1px solid #e2e8f0; }
.mb-band .who h1 { color:#0b1b3a !important; -webkit-text-fill-color:#0b1b3a !important; } .mb-band .who p { color:#274066; }
.mb-chip { background:rgba(255,255,255,.7); border:1px solid rgba(255,255,255,.9); } .mb-chip b { color:#0b1b3a; } .mb-chip span { color:#4a6288; }
/* navy pill buttons */
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] { background:#0a3d91 !important; border:0 !important; border-radius:999px !important; box-shadow:none !important; font-weight:600; padding:.45rem 1.4rem; }
.stButton > button[kind="primary"]:hover { background:#0c4bb0 !important; filter:none; }
.stButton > button:not([kind="primary"]), .stLinkButton > a, .stDownloadButton > button:not([kind="primary"]) { border-radius:999px !important; border:1px solid #cfe0f5; background:#fff; }
.mb-trust span { background:rgba(255,255,255,.8); border-color:#d5e5f8; } .mb-trust span::before { color:#2f80ed; }
.mb-step { border-radius:20px; } 

/* ---------- Floating task bar with effects ---------- */
@keyframes mbDrop { from { opacity:0; transform:translateY(-14px) scale(.985); } to { opacity:1; transform:none; } }
@keyframes mbShine { from { background-position:-200% 0; } to { background-position:200% 0; } }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) { position:sticky; top:.7rem; z-index:999; animation:mbDrop .6s cubic-bezier(.2,.8,.2,1) both;
  background:rgba(255,255,255,.72); backdrop-filter:blur(18px) saturate(1.6); -webkit-backdrop-filter:blur(18px) saturate(1.6);
  border:1px solid rgba(255,255,255,.95); border-radius:20px; padding:.5rem .8rem;
  box-shadow:0 1px 0 rgba(255,255,255,.9) inset, 0 18px 40px -22px rgba(10,61,145,.45); transition:box-shadow .3s ease, background .3s ease; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand):hover { box-shadow:0 1px 0 rgba(255,255,255,.9) inset, 0 24px 50px -22px rgba(10,61,145,.6); background:rgba(255,255,255,.85); }
.mb-topbrand .mb-logo { transition:transform .35s cubic-bezier(.2,.8,.2,1); }
.mb-topbrand:hover .mb-logo { transform:rotate(-8deg) scale(1.08); }
/* nav links: borderless text that glow into a pill */
[data-testid="stSegmentedControl"] { background:transparent !important; }
[data-testid="stSegmentedControl"] > div, [data-testid="stSegmentedControl"] [role="group"] { gap:2px; border:0 !important; background:transparent !important; box-shadow:none !important; }
[data-testid="stBaseButton-segmented_control"], [data-testid="stBaseButton-segmented_controlActive"] { border:0 !important; border-radius:999px !important; padding:.42rem .95rem !important;
  transition:background .25s ease, color .25s ease, transform .25s ease, box-shadow .25s ease; }
[data-testid="stBaseButton-segmented_control"]:hover { background:rgba(10,61,145,.08) !important; color:#0a3d91 !important; transform:translateY(-1px); }
[data-testid="stBaseButton-segmented_controlActive"] { background:#0a3d91 !important; color:#fff !important; box-shadow:0 8px 16px -8px rgba(10,61,145,.8) !important; }
[data-testid="stBaseButton-segmented_controlActive"] * { color:#fff !important; }
/* settings: round ghost pill */
[data-testid="stPopover"] > div > button, [data-testid="stPopoverButton"] { border-radius:999px !important; background:#fff !important; border:1px solid #d5e4f7 !important; transition:all .25s ease; }
[data-testid="stPopover"] > div > button:hover, [data-testid="stPopoverButton"]:hover { border-color:#0a3d91 !important; color:#0a3d91 !important; transform:translateY(-1px); }
/* navy CTA with arrow nudge and shine */
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) .stButton > button[kind="primary"] { position:relative; overflow:hidden;
  background:linear-gradient(110deg,#0a3d91 30%,#2563eb 50%,#0a3d91 70%) !important; background-size:200% 100% !important; animation:mbShine 4.5s linear infinite;
  transition:transform .25s ease, box-shadow .25s ease; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) .stButton > button[kind="primary"]:hover { transform:translateY(-2px) scale(1.03); box-shadow:0 14px 24px -10px rgba(10,61,145,.8) !important; }
@media (prefers-reduced-motion: reduce) { [data-testid="stHorizontalBlock"]:has(.mb-topbrand), [data-testid="stHorizontalBlock"]:has(.mb-topbrand) .stButton > button { animation:none !important; } }

/* ---------- Exact palette sampled from the reference photo ---------- */
:root { --sky-deep:#85d5fa; --sky:#92d7ff; --sky-soft:#bce8fe; --nav:#d1effe; --navy:#072e67; --mist:#ddeaf8; }
.stApp { background:linear-gradient(180deg,#85d5fa 0%,#92d7ff 18%,#bce8fe 55%,#d6efff 100%) fixed !important; }
[data-testid="stHeader"] { background:transparent !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) { background:rgba(209,239,254,.88) !important; border:1px solid rgba(255,255,255,.7) !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand):hover { background:rgba(209,239,254,.97) !important; }
.mb-hero { background:linear-gradient(135deg,#92d7ff 0%,#bce8fe 60%,#ddeaf8 100%) !important; border:1px solid rgba(255,255,255,.55); }
.mb-logo { background:#072e67 !important; }
[data-testid="stBaseButton-segmented_controlActive"] { background:#072e67 !important; box-shadow:0 8px 16px -8px rgba(7,46,103,.8) !important; }
[data-testid="stBaseButton-segmented_control"]:hover { background:rgba(7,46,103,.09) !important; color:#072e67 !important; }
.stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] { background:#072e67 !important; }
.stButton > button[kind="primary"]:hover { background:#0a3d86 !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) .stButton > button[kind="primary"] { background:linear-gradient(110deg,#072e67 30%,#1d5fc4 50%,#072e67 70%) !important; background-size:200% 100% !important; }
.mb-hero .mb-kicker, .pm-k, .mb-hero h1 em { color:#072e67; }
.mb-trust span { background:rgba(255,255,255,.7); border-color:rgba(255,255,255,.9); }
.stApp h1, .stApp h2, .stApp h3, .mb-brand-name { color:#06244f; }

/* ---------- Task-bar tabs: real selectors for this Streamlit build ---------- */
[data-testid="stButtonGroup"] [role="radiogroup"] { overflow:visible !important; -webkit-mask-image:none !important; mask-image:none !important;
  background:transparent !important; border:0 !important; box-shadow:none !important; gap:2px !important; flex-wrap:nowrap; }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"] { border:0 !important; background:transparent !important; box-shadow:none !important;
  border-radius:999px !important; padding:.45rem 1rem !important; color:#0b2a55 !important; font-weight:500; white-space:nowrap;
  transition:background .25s ease, color .25s ease, transform .25s cubic-bezier(.2,.8,.2,1), box-shadow .25s ease; }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"]:hover { background:rgba(7,46,103,.10) !important; color:#072e67 !important; transform:translateY(-1px); }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"][aria-checked="true"] { background:#072e67 !important; color:#fff !important;
  box-shadow:0 10px 18px -10px rgba(7,46,103,.9) !important; transform:none; }
[data-testid="stButtonGroup"] button[data-variant="segmented_control"][aria-checked="true"] * { color:#fff !important; }
/* EN/DE = small white capsule */
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stHorizontalBlock"] [data-testid="stButtonGroup"] [role="radiogroup"] { background:rgba(255,255,255,.75) !important; border-radius:999px !important; padding:3px; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stHorizontalBlock"] button[data-variant="segmented_control"] { padding:.3rem .7rem !important; }

/* ---------- Premium task bar v2 ---------- */
@keyframes mbSheen { 0% { transform:translateX(-120%); } 100% { transform:translateX(220%); } }
@keyframes mbPulse { 0% { box-shadow:0 0 0 0 rgba(16,185,129,.55); } 70% { box-shadow:0 0 0 7px rgba(16,185,129,0); } 100% { box-shadow:0 0 0 0 rgba(16,185,129,0); } }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) { border-radius:999px !important; padding:.5rem .7rem .5rem .9rem !important; position:sticky; overflow:visible;
  background:linear-gradient(180deg,rgba(255,255,255,.82),rgba(209,239,254,.82)) !important;
  border:1px solid transparent !important;
  background-clip:padding-box; box-shadow:0 0 0 1px rgba(255,255,255,.9), 0 0 0 2px rgba(133,213,250,.55), 0 22px 44px -20px rgba(7,46,103,.55), 0 2px 0 rgba(255,255,255,.95) inset !important; }
.mb-topbrand { gap:11px; }
.mb-topbrand .mb-logo { width:40px; height:40px; border-radius:14px; font-size:19px; background:linear-gradient(145deg,#1d5fc4,#072e67) !important;
  box-shadow:0 10px 18px -8px rgba(7,46,103,.8), inset 0 1px 0 rgba(255,255,255,.35) !important; }
.mb-topbrand .mb-brand-name { font-size:1.08rem; line-height:1.1; font-weight:700; }
.mb-status { display:flex; align-items:center; gap:6px; font-size:.64rem; font-weight:700; letter-spacing:.08em; text-transform:uppercase; color:#2f5d8a; margin-top:2px; }
.mb-status i { width:7px; height:7px; border-radius:50%; background:#10b981; animation:mbPulse 2s infinite; display:inline-block; }
/* tabs live in an inset glass track */
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stButtonGroup"] [role="radiogroup"] { background:rgba(7,46,103,.07) !important; border-radius:999px !important; padding:4px !important;
  box-shadow:inset 0 2px 5px rgba(7,46,103,.12), inset 0 -1px 0 rgba(255,255,255,.8) !important; gap:2px !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"] { padding:.46rem .78rem !important; font-weight:600; font-size:.86rem; display:inline-flex; align-items:center; gap:6px; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"][aria-checked="true"] { position:relative; overflow:hidden;
  background:linear-gradient(145deg,#1d5fc4,#072e67) !important; box-shadow:0 10px 20px -8px rgba(7,46,103,.85), inset 0 1px 0 rgba(255,255,255,.3) !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"][aria-checked="true"]::after { content:''; position:absolute; top:0; bottom:0; width:40%; left:0;
  background:linear-gradient(100deg,transparent,rgba(255,255,255,.35),transparent); animation:mbSheen 3.2s ease-in-out infinite; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"] span[data-testid="stIconMaterial"] { font-size:1.15rem; }
/* tune icon + CTA */
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stPopover"] > div > button { width:42px; height:42px; padding:0 !important; justify-content:center; box-shadow:0 6px 14px -8px rgba(7,46,103,.5); }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) .stButton > button[kind="primary"] { height:46px; border-radius:999px !important; font-weight:700; letter-spacing:.01em;
  box-shadow:0 14px 26px -12px rgba(7,46,103,.9), inset 0 1px 0 rgba(255,255,255,.28) !important; }
[role="radiogroup"][aria-label="Navigate"] button:last-child { display:none !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stPopover"] > div > button { width:auto !important; min-width:56px; padding:0 .5rem !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) .stButton > button[kind="primary"] p { white-space:nowrap; overflow:visible; }

/* ---------- Responsive task bar: never overlap ---------- */
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) > div { min-width:0 !important; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stButtonGroup"] { max-width:100%; overflow-x:auto; overflow-y:visible; scrollbar-width:none; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stButtonGroup"]::-webkit-scrollbar { display:none; }
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) [data-testid="stButtonGroup"] [role="radiogroup"] { flex-wrap:nowrap !important; width:max-content; }
.mb-topbrand > div:last-child { min-width:0; overflow:hidden; }
@media (max-width: 1320px) {
  [data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"] span[data-testid="stIconMaterial"] { display:none !important; }
  [data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"] { padding:.42rem .62rem !important; font-size:.82rem !important; }
  .mb-status { display:none; }
}
@media (max-width: 1280px) {
  [data-testid="stHorizontalBlock"]:has(.mb-topbrand) { flex-wrap:wrap !important; border-radius:26px !important; row-gap:.4rem; }
  [data-testid="stHorizontalBlock"]:has(.mb-topbrand) > div:nth-child(1) { flex:1 1 40% !important; width:auto !important; }
  [data-testid="stHorizontalBlock"]:has(.mb-topbrand) > div:nth-child(3) { flex:1 1 55% !important; width:auto !important; }
  [data-testid="stHorizontalBlock"]:has(.mb-topbrand) > div:nth-child(2) { order:3; flex:1 1 100% !important; width:100% !important; }
}
[data-testid="stHorizontalBlock"]:has(.mb-topbrand) button[data-variant="segmented_control"] { padding:.44rem .7rem !important; gap:5px !important; }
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


def passport_mock() -> str:
    qr = base64.b64encode(qr_png("https://medibridge.app/share/demo")).decode()
    return (
        '<div class="pm"><div class="pm-top"><div class="mb-logo" style="width:28px;height:28px;font-size:14px;border-radius:9px">M</div>'
        '<span>Health Passport</span><span class="pm-live">● READ-ONLY</span></div>'
        '<div class="pm-name">Aarav Sharma</div><div class="pm-sub">Born 12 Apr 1998 · Male</div>'
        '<div class="pm-chips"><span>Allergy · Penicillin</span><span>4 medications</span><span>Vitamin D deficiency</span></div>'
        f'<div class="pm-qr"><img src="data:image/png;base64,{qr}" alt="QR"/><div><div class="pm-k">SCAN TO SHARE</div>'
        '<div class="pm-t">Expires in 59:56</div><div class="pm-s">PIN protected · revocable</div></div></div></div>'
    )


def chip(n, label: str) -> str:
    return f'<div class="mb-chip"><b>{esc(n)}</b><span>{esc(label)}</span></div>'


def counts_list(entries: list[dict], lang: str = "en") -> str:
    rows = []
    for t in GROUP_ORDER:
        n = sum(1 for e in entries if e["type"] == t)
        if n:
            rows.append(f'<div class="mb-count"><span>{pill(t, lang)}</span><b>{n}</b></div>')
    return "".join(rows) or '<span class="mb-mini">Nothing yet</span>'
