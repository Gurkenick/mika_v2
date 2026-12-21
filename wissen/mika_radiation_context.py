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

DECAY_STAGES = [
    ("1. Alpha-Zerfall (α)", "Helium-Kern (2p+2n)", "3–5 cm Luft -> gestoppt durch Blatt Papier / Haut"),
    ("2. Beta-Zerfall (β)",  "Schnelles Elektron",  "Wenige Meter Luft -> gestoppt durch dünnes Aluminium"),
    ("3. Gamma-Zerfall (γ)", "Energie-Welle (Licht)", "Große Reichweite -> geschwächt durch Blei / Beton"),
    ("4. Zerfallsreihe",     "Stufenweise bis Blei", "Halbwertszeit halbiert Aktivität Schritt für Schritt")
]

def show_decay_stages():
    print("=== ☢️📉 MIKA STUFEN DES STRAHLUNGSZERFALLS (ALPHA • BETA • GAMMA • REIHE) ===")
    for stage, particle, shield in DECAY_STAGES:
        print(f"  • {stage:21s} | {particle:21s} -> {shield}")

if __name__ == "__main__":
    show_decay_stages()

RADIOMETRIC_CLOCKS = [
    ("Radiokarbon (C-14)", "Halbwertszeit 5.730 J.",  "Datierung von Archäologie & Menschheitsgeschichte (<50.000 J.)"),
    ("Kalium-Argon (K-40)", "Halbwertszeit 1,25 Mrd. J.", "Datierung von Vulkangestein & Erdgeschichte"),
    ("Uran-Blei (U-238)",   "Halbwertszeit 4,47 Mrd. J.", "Altersbestimmung von Erde (4,54 Mrd. J.) & Meteoriten")
]

def show_radiometric_clocks():
    print("=== ⏳☢️ MIKA NATÜRLICHE LANGZEIT-UHREN (RADIOMETRISCHE DATIERUNG) ===")
    for iso, hl, use in RADIOMETRIC_CLOCKS:
        print(f"  • {iso:21s} | {hl:25s} -> {use}")

if __name__ == "__main__":
    show_radiometric_clocks()
