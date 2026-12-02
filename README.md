# MediBridge – Your Health. Your History. Everywhere.

AI-powered portable health passport: upload medical PDFs → AI extracts a structured, source-linked profile →
patient reviews → multilingual (EN/DE) timeline → share selected items with a doctor through an expiring,
revocable QR link.

> Prototype. **Fictional data only.** Not a certified healthcare system. No diagnosis, no treatment advice.

## Run it (2 minutes)

```bash
cd medibridge
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...        # optional – without it the app runs in offline demo mode
streamlit run app.py
```

* **No API key?** The four bundled fictional sample PDFs still work end to end (cached results), so the demo can't fail on wifi.
* **With a key:** upload any medical PDF (scans too). Untick *"Use cached results"* in the sidebar to run the real pipeline on the samples.
* Model: `claude-sonnet-5-5` by default; override with `MEDIBRIDGE_MODEL`.

## Demo script (≈3 min)

1. **Overview → Try with sample records.** Four messy Indian PDFs (discharge summary, lab report, prescription, vaccination card).
2. **Review step.** Show the table: every row has a verbatim *source excerpt*; the faded MMR date is flagged and un-ticked. Edit one value. *"Nothing enters the passport without patient review."* Click **Add selected**.
3. **Medical Timeline** – the money shot. Toggle **Deutsch**, open a *source excerpt*, filter by *Lab result*.
4. **Share Health Passport.** Defaults to allergies + medications + diagnoses only (never the whole history). Pick *2 minutes (demo)*, generate → show QR + PIN.
5. Open the **doctor view** (phone via QR, or the *Open doctor view* button): PIN gate, read-only, no source files, no labs.
6. Back on the patient side click **Revoke** – the doctor screen flips to *"Access revoked"* within 3 seconds.

## Project layout

```
app.py                      Streamlit app: 6 dashboard sections + doctor view (?share=<token>)
medibridge/ai.py            Claude tool-use extraction & translation, quote verification, offline fixtures
medibridge/pdf.py           PyMuPDF text extraction; page images for scanned PDFs
medibridge/share.py         token + PIN (hashed) + expiry + revoke; QR code; snapshot of shared items only
medibridge/store.py         JSON persistence (data/profile.json, data/docs/*.pdf, data/shares.json)
medibridge/ui.py            CSS + timeline/card HTML
sample/                     fictional PDFs + fixtures.json   (regenerate: python scripts/make_sample_data.py)
tests/                      python tests/test_core.py · python tests/smoke_app.py
```

## Trust & safety design (say this to the judges)

* **Verbatim-quote verification** – the model must return a source excerpt for every item; code checks that excerpt (and any lab value) really exists in the PDF text. Mismatches are auto-flagged *low confidence* and un-ticked.
* **Patient review gate** – extracted items are only added after the patient confirms them.
* **Preserve, don't interpret** – values/units/drug names untouched; diagnoses "as documented"; no advice.
* **Sharing** – QR holds only a random 128-bit token URL (no medical data). Doctor sees a *snapshot* of ticked items only, optional PIN (stored hashed, 5 tries/session), expiry, instant revocation.
* **Prompt-injection aware** – document text is treated as untrusted data in the extraction prompt.

## Deploy (Streamlit Community Cloud)

1. Push this folder to GitHub → *New app* → `app.py`.
2. App secrets:
   ```toml
   ANTHROPIC_API_KEY = "sk-ant-..."
   MEDIBRIDGE_BASE_URL = "https://<your-app>.streamlit.app"
   ```
3. Note: the cloud filesystem is ephemeral – fine for a demo, replace `store.py` with a database for production.

Running locally and want a phone to open the QR? Use your LAN IP (`http://192.168.x.x:8501`) or a tunnel and put it in
*Share → Link settings → Public app URL*.

## Known limits (prototype)

* JSON-file storage, no user accounts, PIN attempt limiting is per browser session.
* Translation covers EN/DE; dosing text such as "SOS" is intentionally left in original wording.
* Scanned PDFs are read via page images; their source excerpts can't be machine-verified, so the UI asks for extra care.
