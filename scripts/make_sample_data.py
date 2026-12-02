"""Generate the FICTIONAL sample PDFs (sample/*.pdf) and the cached offline-demo
fixtures (sample/fixtures.json) from one spec, so quotes always match the PDF text.

Run:  python scripts/make_sample_data.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from medibridge.ai import finalize_entries  # noqa: E402
from medibridge.pdf import read_pdf  # noqa: E402

SAMPLE = ROOT / "sample"
PATIENT = {"name": "Aarav Sharma", "date_of_birth": "1998-04-12", "sex": "Male"}
FOOTER = "FICTIONAL DOCUMENT - generated for the MediBridge hackathon demo. Not a real patient record."


def E(type_, date, title, de_title, quote, *, end=None, details=None, de_details=None, value=None, unit=None,
      ref=None, dosage=None, freq=None, provider=None, conf="high", flags=None):
    return {
        "type": type_, "date": date, "end_date": end, "title": title, "details": details, "value": value,
        "unit": unit, "reference_range": ref, "dosage": dosage, "frequency": freq, "provider": provider,
        "source_quote": quote, "page": 1, "confidence": conf, "flags": flags or [],
        "_de_title": de_title, "_de_details": de_details,
    }


DATE_FLAG = "test date not stated; admission date used"

DOCS = [
    {
        "filename": "discharge_summary_bengaluru_2023.pdf",
        "meta": {"doc_type": "discharge_summary", "language": "English", "facility": "Sunrise Multispeciality Hospital, Bengaluru", "doc_date": "2023-03-18"},
        "lines": [
            ("title", "SUNRISE MULTISPECIALITY HOSPITAL"),
            ("sub", "Koramangala, Bengaluru - 560034, Karnataka, India"),
            ("gap", 8),
            ("h", "DISCHARGE SUMMARY"),
            ("gap", 4),
            ("kv", "Patient Name: Aarav Sharma        Age / Sex: 25 Y / Male        DOB: 12/04/1998"),
            ("kv", "UHID: SMH-2023-48213"),
            ("kv", "Date of Admission: 14/03/2023        Date of Discharge: 18/03/2023"),
            ("kv", "Consultant: Dr. Meera Iyer (General Medicine)"),
            ("gap", 8),
            ("kv", "Diagnosis: Dengue fever (NS1 antigen positive) with thrombocytopenia"),
            ("kv", "Known allergy: Penicillin - skin rash (patient reported)"),
            ("kv", "Presenting complaints: Fever for 4 days, body ache, headache."),
            ("gap", 8),
            ("h", "INVESTIGATIONS"),
            ("mono", "Test                      Result     Unit      Reference"),
            ("mono", "Platelet Count (adm.)     82,000     /cumm     150,000 - 450,000"),
            ("mono", "Platelet Count (disch.)   141,000    /cumm     150,000 - 450,000"),
            ("mono", "Haemoglobin               14.2       g/dL      13.0 - 17.0"),
            ("mono", "WBC Count                 3,800      /cumm     4,000 - 11,000"),
            ("mono", "Dengue NS1 Antigen        Positive   -         Negative"),
            ("gap", 8),
            ("h", "HOSPITAL COURSE"),
            ("kv", "Managed with IV fluids and symptomatic treatment. Platelets monitored daily;"),
            ("kv", "no bleeding manifestations. Discharged in stable condition."),
            ("gap", 8),
            ("h", "DISCHARGE MEDICATION"),
            ("mono", "Tab Paracetamol 500 mg   1 tablet SOS for fever (max 3 per day)   5 days"),
            ("mono", "ORS sachet   1 sachet in 1 litre water, sip through the day   3 days"),
            ("gap", 8),
            ("kv", "Follow-up: Review with Dr. Meera Iyer after 5 days with repeat CBC."),
        ],
        "entries": [
            E("consultation", "2023-03-14", "Hospital admission - Sunrise Multispeciality Hospital",
              "Stationäre Aufnahme - Sunrise Multispeciality Hospital", "Date of Admission: 14/03/2023", end="2023-03-18",
              details="Admitted 14/03/2023, discharged 18/03/2023. Consultant: Dr. Meera Iyer (General Medicine)",
              de_details="Aufnahme 14.03.2023, Entlassung 18.03.2023. Behandelnde Ärztin: Dr. Meera Iyer (Innere Medizin)",
              provider="Dr. Meera Iyer (General Medicine)"),
            E("diagnosis", "2023-03-14", "Dengue fever (NS1 antigen positive) with thrombocytopenia",
              "Dengue-Fieber (NS1-Antigen positiv) mit Thrombozytopenie",
              "Diagnosis: Dengue fever (NS1 antigen positive) with thrombocytopenia",
              details="Presenting complaints: fever for 4 days, body ache, headache",
              de_details="Vorstellungsgrund: Fieber seit 4 Tagen, Gliederschmerzen, Kopfschmerzen"),
            E("allergy", None, "Penicillin - skin rash (patient reported)", "Penicillin - Hautausschlag (vom Patienten angegeben)",
              "Known allergy: Penicillin - skin rash (patient reported)", conf="medium",
              flags=["patient-reported; no allergy test documented"]),
            E("lab", "2023-03-14", "Platelet Count (admission)", "Thrombozytenzahl (Aufnahme)",
              "Platelet Count (adm.) 82,000 /cumm", value="82,000", unit="/cumm", ref="150,000 - 450,000"),
            E("lab", "2023-03-18", "Platelet Count (discharge)", "Thrombozytenzahl (Entlassung)",
              "Platelet Count (disch.) 141,000 /cumm", value="141,000", unit="/cumm", ref="150,000 - 450,000"),
            E("lab", "2023-03-14", "Haemoglobin", "Hämoglobin", "Haemoglobin 14.2 g/dL", value="14.2", unit="g/dL",
              ref="13.0 - 17.0", conf="medium", flags=[DATE_FLAG]),
            E("lab", "2023-03-14", "WBC Count", "Leukozytenzahl", "WBC Count 3,800 /cumm", value="3,800", unit="/cumm",
              ref="4,000 - 11,000", conf="medium", flags=[DATE_FLAG]),
            E("lab", "2023-03-14", "Dengue NS1 Antigen", "Dengue-NS1-Antigen", "Dengue NS1 Antigen Positive", value="Positive",
              ref="Negative", details="Result: Positive", de_details="Ergebnis: positiv", conf="medium", flags=[DATE_FLAG]),
            E("medication", "2023-03-18", "Paracetamol 500 mg (tablet)", "Paracetamol 500 mg (Tablette)",
              "Tab Paracetamol 500 mg 1 tablet SOS for fever (max 3 per day) 5 days", dosage="1 tablet",
              freq="SOS for fever (max 3 per day)", details="Duration: 5 days", de_details="Dauer: 5 Tage"),
            E("medication", "2023-03-18", "ORS sachet", "ORS-Beutel (orale Rehydrationslösung)",
              "ORS sachet 1 sachet in 1 litre water, sip through the day 3 days", dosage="1 sachet in 1 litre water",
              freq="sip through the day", details="Duration: 3 days", de_details="Dauer: 3 Tage"),
        ],
        "summary_en": "Inpatient stay from 14/03/2023 to 18/03/2023 with a documented diagnosis of dengue fever (NS1 antigen positive) with thrombocytopenia. Platelet count was 82,000 /cumm on admission and 141,000 /cumm at discharge. Managed with IV fluids and symptomatic treatment and discharged in stable condition with paracetamol as needed and ORS. A penicillin allergy (skin rash, patient reported) is recorded.",
        "summary_de": "Stationärer Aufenthalt vom 14.03.2023 bis 18.03.2023 mit dokumentierter Diagnose Dengue-Fieber (NS1-Antigen positiv) mit Thrombozytopenie. Die Thrombozytenzahl betrug 82.000 /cumm bei Aufnahme und 141.000 /cumm bei Entlassung. Behandlung mit Infusionen und symptomatischer Therapie; Entlassung in stabilem Zustand mit Paracetamol bei Bedarf und ORS. Eine Penicillin-Allergie (Hautausschlag, vom Patienten angegeben) ist vermerkt.",
    },
    {
        "filename": "lab_report_bengaluru_2024.pdf",
        "meta": {"doc_type": "lab_report", "language": "English", "facility": "MetroCare Diagnostics, Bengaluru", "doc_date": "2024-08-03"},
        "lines": [
            ("title", "METROCARE DIAGNOSTICS"),
            ("sub", "Indiranagar, Bengaluru - 560038, Karnataka, India"),
            ("gap", 8),
            ("h", "LABORATORY REPORT - ROUTINE HEALTH CHECK"),
            ("gap", 4),
            ("kv", "Patient Name: Aarav Sharma        Age / Sex: 26 Y / Male"),
            ("kv", "Sample Collected: 02/08/2024        Report Date: 03/08/2024"),
            ("kv", "Referred by: Dr. Ramesh Kulkarni"),
            ("gap", 8),
            ("mono", "Test                  Result    Unit     Reference Range    Flag"),
            ("mono", "Haemoglobin           15.1      g/dL     13.0 - 17.0"),
            ("mono", "HbA1c                 5.4       %        4.0 - 5.6"),
            ("mono", "Total Cholesterol     212       mg/dL    < 200              HIGH"),
            ("mono", "LDL Cholesterol       138       mg/dL    < 100              HIGH"),
            ("mono", "HDL Cholesterol       46        mg/dL    > 40"),
            ("mono", "Triglycerides         128       mg/dL    < 150"),
            ("mono", "25-OH Vitamin D       14.6      ng/mL    30 - 100           LOW"),
            ("mono", "Vitamin B12           318       pg/mL    200 - 900"),
            ("gap", 10),
            ("kv", "Pathologist remarks: Vitamin D deficiency noted. Clinical correlation advised."),
        ],
        "entries": [
            E("lab", "2024-08-02", "Haemoglobin", "Hämoglobin", "Haemoglobin 15.1 g/dL", value="15.1", unit="g/dL", ref="13.0 - 17.0"),
            E("lab", "2024-08-02", "HbA1c", "HbA1c", "HbA1c 5.4 %", value="5.4", unit="%", ref="4.0 - 5.6"),
            E("lab", "2024-08-02", "Total Cholesterol", "Gesamtcholesterin", "Total Cholesterol 212 mg/dL", value="212", unit="mg/dL",
              ref="< 200", details="Flagged HIGH by laboratory", de_details="Vom Labor als ERHÖHT markiert"),
            E("lab", "2024-08-02", "LDL Cholesterol", "LDL-Cholesterin", "LDL Cholesterol 138 mg/dL", value="138", unit="mg/dL",
              ref="< 100", details="Flagged HIGH by laboratory", de_details="Vom Labor als ERHÖHT markiert"),
            E("lab", "2024-08-02", "HDL Cholesterol", "HDL-Cholesterin", "HDL Cholesterol 46 mg/dL", value="46", unit="mg/dL", ref="> 40"),
            E("lab", "2024-08-02", "Triglycerides", "Triglyceride", "Triglycerides 128 mg/dL", value="128", unit="mg/dL", ref="< 150"),
            E("lab", "2024-08-02", "25-OH Vitamin D", "25-OH-Vitamin D", "25-OH Vitamin D 14.6 ng/mL", value="14.6", unit="ng/mL",
              ref="30 - 100", details="Flagged LOW by laboratory. Pathologist remarks: Vitamin D deficiency noted. Clinical correlation advised.",
              de_details="Vom Labor als ERNIEDRIGT markiert. Anmerkung des Pathologen: Vitamin-D-Mangel festgestellt. Klinische Korrelation empfohlen."),
            E("lab", "2024-08-02", "Vitamin B12", "Vitamin B12", "Vitamin B12 318 pg/mL", value="318", unit="pg/mL", ref="200 - 900"),
        ],
        "summary_en": "Routine blood tests collected on 02/08/2024. Total cholesterol and LDL cholesterol are flagged HIGH and 25-OH Vitamin D is flagged LOW by the laboratory; the other values (haemoglobin, HbA1c, HDL cholesterol, triglycerides, vitamin B12) are not flagged. The pathologist notes vitamin D deficiency.",
        "summary_de": "Routine-Blutuntersuchung, Probenentnahme am 02.08.2024. Gesamtcholesterin und LDL-Cholesterin sind vom Labor als ERHÖHT, 25-OH-Vitamin D als ERNIEDRIGT markiert; die übrigen Werte (Hämoglobin, HbA1c, HDL-Cholesterin, Triglyceride, Vitamin B12) sind nicht markiert. Der Pathologe vermerkt einen Vitamin-D-Mangel.",
    },
    {
        "filename": "prescription_dr_kulkarni_2024.pdf",
        "meta": {"doc_type": "prescription", "language": "English", "facility": "Kulkarni Family Clinic, Bengaluru", "doc_date": "2024-08-05"},
        "lines": [
            ("title", "KULKARNI FAMILY CLINIC"),
            ("sub", "Dr. Ramesh Kulkarni, MBBS - Family Physician - Reg. No. KMC-48291"),
            ("gap", 8),
            ("h", "PRESCRIPTION"),
            ("gap", 4),
            ("kv", "Date: 05/08/2024        Patient: Aarav Sharma, 26 Y / Male"),
            ("kv", "Impression: Vitamin D deficiency"),
            ("gap", 8),
            ("h", "Rx"),
            ("mono", "1. Cholecalciferol 60,000 IU sachet   Once weekly   8 weeks"),
            ("mono", "2. Calcium carbonate 500 mg tablet    Once daily after lunch   8 weeks"),
            ("gap", 8),
            ("kv", "Advice: Increase dietary fibre; reduce fried food. Repeat lipid profile in 3 months."),
        ],
        "entries": [
            E("consultation", "2024-08-05", "Consultation - Dr. Ramesh Kulkarni (Family Physician)",
              "Konsultation - Dr. Ramesh Kulkarni (Hausarzt)", "Advice: Increase dietary fibre; reduce fried food.",
              details="Advice: increase dietary fibre; reduce fried food. Repeat lipid profile in 3 months.",
              de_details="Rat: mehr Ballaststoffe, weniger frittierte Speisen. Lipidprofil in 3 Monaten wiederholen.",
              provider="Dr. Ramesh Kulkarni"),
            E("diagnosis", "2024-08-05", "Vitamin D deficiency", "Vitamin-D-Mangel", "Impression: Vitamin D deficiency"),
            E("medication", "2024-08-05", "Cholecalciferol 60,000 IU sachet", "Cholecalciferol 60.000 IE Beutel",
              "Cholecalciferol 60,000 IU sachet Once weekly 8 weeks", dosage="60,000 IU sachet", freq="Once weekly",
              details="Duration: 8 weeks", de_details="Dauer: 8 Wochen"),
            E("medication", "2024-08-05", "Calcium carbonate 500 mg tablet", "Calciumcarbonat 500 mg Tablette",
              "Calcium carbonate 500 mg tablet Once daily after lunch 8 weeks", dosage="500 mg tablet", freq="Once daily after lunch",
              details="Duration: 8 weeks", de_details="Dauer: 8 Wochen"),
        ],
        "summary_en": "Consultation on 05/08/2024 with the documented impression of vitamin D deficiency. Prescribed: cholecalciferol 60,000 IU sachet once weekly and calcium carbonate 500 mg once daily after lunch, each for 8 weeks. Dietary advice given and a repeat lipid profile is advised in 3 months.",
        "summary_de": "Konsultation am 05.08.2024 mit dokumentiertem Befund Vitamin-D-Mangel. Verordnet: Cholecalciferol 60.000 IE Beutel einmal wöchentlich und Calciumcarbonat 500 mg einmal täglich nach dem Mittagessen, jeweils für 8 Wochen. Ernährungsberatung erfolgt; Wiederholung des Lipidprofils in 3 Monaten empfohlen.",
    },
    {
        "filename": "vaccination_record_2023.pdf",
        "meta": {"doc_type": "vaccination_record", "language": "English", "facility": "Rao Child & Adult Immunisation Clinic, Bengaluru", "doc_date": "2023-01-10"},
        "lines": [
            ("title", "IMMUNISATION RECORD"),
            ("sub", "Rao Child & Adult Immunisation Clinic - Bengaluru, Karnataka, India"),
            ("gap", 8),
            ("kv", "Name: Aarav Sharma        DOB: 12/04/1998        Issued: 10/01/2023"),
            ("gap", 8),
            ("mono", "Vaccine                  Dose     Date         Remarks"),
            ("mono", "Hepatitis B             Dose 3   22/03/2016"),
            ("mono", "MMR                     Dose 2   __/07/2005   (faded - day illegible)"),
            ("mono", "Typhoid Conjugate       Dose 1   14/02/2019"),
            ("mono", "Covishield (COVID-19)   Dose 1   12/06/2021   Batch 4121MZ007"),
            ("mono", "Covishield (COVID-19)   Dose 2   04/09/2021   Batch 4121MZ019"),
        ],
        "entries": [
            E("vaccination", "2016-03-22", "Hepatitis B vaccine - Dose 3", "Hepatitis-B-Impfung - Dosis 3", "Hepatitis B Dose 3 22/03/2016"),
            E("vaccination", "2005-07", "MMR vaccine - Dose 2", "MMR-Impfung (Masern-Mumps-Röteln) - Dosis 2",
              "MMR Dose 2 __/07/2005 (faded - day illegible)", conf="low", flags=["day illegible in the document; only month and year recorded"],
              details="Remarks: faded - day illegible", de_details="Anmerkung: verblasst - Tag unleserlich"),
            E("vaccination", "2019-02-14", "Typhoid conjugate vaccine - Dose 1", "Typhus-Konjugatimpfstoff - Dosis 1", "Typhoid Conjugate Dose 1 14/02/2019"),
            E("vaccination", "2021-06-12", "COVID-19 vaccine (Covishield) - Dose 1", "COVID-19-Impfung (Covishield) - Dosis 1",
              "Covishield (COVID-19) Dose 1 12/06/2021", details="Batch 4121MZ007", de_details="Charge 4121MZ007"),
            E("vaccination", "2021-09-04", "COVID-19 vaccine (Covishield) - Dose 2", "COVID-19-Impfung (Covishield) - Dosis 2",
              "Covishield (COVID-19) Dose 2 04/09/2021", details="Batch 4121MZ019", de_details="Charge 4121MZ019"),
        ],
        "summary_en": "Immunisation record issued 10/01/2023 listing hepatitis B dose 3 (22/03/2016), typhoid conjugate dose 1 (14/02/2019), two Covishield COVID-19 doses (12/06/2021 and 04/09/2021) and MMR dose 2 in July 2005 (day illegible in the document).",
        "summary_de": "Impfausweis, ausgestellt am 10.01.2023, mit Hepatitis B Dosis 3 (22.03.2016), Typhus-Konjugatimpfstoff Dosis 1 (14.02.2019), zwei COVID-19-Impfungen mit Covishield (12.06.2021 und 04.09.2021) sowie MMR Dosis 2 im Juli 2005 (Tag im Dokument unleserlich).",
    },
]


def draw_pdf(path: Path, lines: list) -> None:
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    teal = (0.05, 0.58, 0.53)
    page.draw_rect(pymupdf.Rect(0, 0, 595, 10), color=teal, fill=teal)
    y = 56.0
    for style, text in lines:
        if style == "gap":
            y += float(text)
            continue
        if style == "title":
            page.insert_text((50, y), text, fontname="hebo", fontsize=16, color=teal)
            y += 18
        elif style == "sub":
            page.insert_text((50, y), text, fontname="helv", fontsize=9, color=(0.4, 0.4, 0.4))
            y += 13
        elif style == "h":
            page.insert_text((50, y), text, fontname="hebo", fontsize=11, color=(0.1, 0.2, 0.35))
            y += 16
        elif style == "kv":
            page.insert_text((50, y), text, fontname="helv", fontsize=10, color=(0.1, 0.1, 0.1))
            y += 15
        elif style == "mono":
            page.insert_text((50, y), text, fontname="cour", fontsize=8.6, color=(0.1, 0.1, 0.1))
            y += 14
    page.insert_text((50, 810), FOOTER, fontname="helv", fontsize=7.5, color=(0.6, 0.2, 0.2))
    doc.save(str(path))
    doc.close()


def main() -> None:
    SAMPLE.mkdir(exist_ok=True)
    fixtures = {}
    for d in DOCS:
        pdf_path = SAMPLE / d["filename"]
        draw_pdf(pdf_path, d["lines"])
        info = read_pdf(pdf_path.read_bytes())

        raw_entries, items = [], []
        for e in d["entries"]:
            clean = {k: v for k, v in e.items() if not k.startswith("_")}
            raw_entries.append(clean)
            items.append({
                "title": e["title"], "title_en": e["title"], "details_en": e["details"],
                "title_de": e["_de_title"], "details_de": e["_de_details"],
            })
        extraction = {"document": d["meta"], "patient": PATIENT, "entries": raw_entries}

        # Every non-flagged entry must verify against the real PDF text.
        checked = finalize_entries(extraction, "x", d["filename"], info)
        bad = [e["title"] for e in checked if e["verified"] is False]
        assert not bad, f"{d['filename']}: quotes not found in PDF text: {bad}"
        assert len({e["title"] for e in d["entries"]}) == len(d["entries"]), "titles must be unique per doc"

        fixtures[d["filename"]] = {
            "extraction": extraction,
            "translations": {"summary_en": d["summary_en"], "summary_de": d["summary_de"], "items": items},
        }
        print(f"{d['filename']}: {len(raw_entries)} entries, all quotes verified")

    (SAMPLE / "fixtures.json").write_text(json.dumps(fixtures, indent=2, ensure_ascii=False), encoding="utf-8")
    print("wrote sample/fixtures.json")


if __name__ == "__main__":
    main()
