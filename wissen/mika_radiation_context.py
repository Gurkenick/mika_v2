RADIATION_MEDICAL_FACTS = [
    ("Kropf (Struma) in Bayern", "Hauptursache: Historischer Jodmangel der Böden (gutartig & behandelbar)"),
    ("Jod-131 (Tschernobyl 1986)", "Halbwertszeit 8 Tage; Erhöhung von Schilddrüsenkrebs v.a. in Belarus/Ukraine"),
    ("Langzeitdaten Deutschland",  "Laut BfS/UNSCEAR kein statistisch messbarer Anstieg in Bayern/Deutschland"),
    ("Aktuelle Überwachung",     "BfS ODL-Messnetz (~1.700 Sonden inkl. Raum Altötting/Neuötting)")
]

def show_radiation_medical_context():
    print("=== 🩺📊 MIKA SACH-CHECK: STRAHLUNG, LANGZEITDATEN & SCHILDDRÜSE ===")
    for topic, fact in RADIATION_MEDICAL_FACTS:
        print(f"  • {topic:27s} -> {fact}")

if __name__ == "__main__":
    show_radiation_medical_context()

import json, urllib.request

WHO_API_URL = "https://azureedge.net"

def fetch_who_open_catalog():
    print("=== 🌍🩺 MIKA FREIE WHO-DATEN (GLOBAL HEALTH OBSERVATORY | ON-DEMAND) ===")
    try:
        items = json.loads(urllib.request.urlopen(WHO_API_URL, timeout=5.0).read().decode()).get("value", [])
        for it in items:
            print(f"  • WHO-Indikator [{it.get('IndicatorCode')}]: {it.get('IndicatorName')}")
    except Exception:
        print("  • Offline-Schutzraum aktiv -> WHO GHO API (ghoapi.azureedge.net/api) bereit für On-Demand-Abruf.")

if __name__ == "__main__":
    fetch_who_open_catalog()
