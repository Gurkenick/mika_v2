# Lokale Flugzeug-Tech-Datenbank (0ms Offline-Zuordnung über ICAO24-Hex & Callsign)
TECH_SPECS = {
    "A320": {"modell": "Airbus A320-200",     "mtow_t": 78.0,  "triebwerk": "2x CFM56-5B",        "schub_kn": 240},
    "A321": {"modell": "Airbus A321-200",     "mtow_t": 93.5,  "triebwerk": "2x IAE V2533",       "schub_kn": 294},
    "A359": {"modell": "Airbus A350-900",     "mtow_t": 280.0, "triebwerk": "2x Trent XWB-84",    "schub_kn": 748},
    "B738": {"modell": "Boeing 737-800",      "mtow_t": 79.0,  "triebwerk": "2x CFM56-7B",        "schub_kn": 242},
    "B77W": {"modell": "Boeing 777-300ER",    "mtow_t": 351.5, "triebwerk": "2x GE90-115B",       "schub_kn": 1024},
    "C172": {"modell": "Cessna 172 Skyhawk",  "mtow_t": 1.11,  "triebwerk": "1x Lycoming IO-360", "schub_kn": 2.5},
    "ULAC": {"modell": "Ultraleicht (D-Mxxx)","mtow_t": 0.47,  "triebwerk": "1x Rotax 912 ULS",   "schub_kn": 1.4},
}

def identify_aircraft(hex_code, callsign):
    hx, cs = hex_code.lower(), callsign.strip().upper()
    # 1. Praezise Zuordnung ueber deutsche D-Kennungen & Airline-Flottenbloecke
    if cs.startswith("DM") or hx.startswith(("3fe", "3ff")): tcode = "ULAC"
    elif cs.startswith(("DE", "DK", "DH")) or hx.startswith(("3d", "3e")): tcode = "C172"
    elif cs.startswith("SXS") or hx.startswith("4bc"): tcode = "B738"
    elif cs.startswith("QTR") or hx.startswith("06a"): tcode = "B77W"
    elif cs.startswith(("DLH", "LHX")) and hx.startswith("3c6"): tcode = "A321"
    elif cs.startswith(("DLH", "LHX")): tcode = "A320"
    elif cs.startswith(("UAL", "FDX")): tcode = "B77W"
    else: tcode = "A320"
    return tcode, TECH_SPECS[tcode]

if __name__ == "__main__":
    print("=== MIKA OFFLINE-TECH-DATENBANK & SCHUB-GEWICHTS-ANALYSE ===\n")
    for cs, hx in [("SXS8CR", "4bcda5"), ("QTR62R", "06a106"), ("DELRE", "3d2372"), ("DLH756", "3c4a24"), ("DMFSI", "3ffa44")]:
        tc, sp = identify_aircraft(hx, cs)
        tw_ratio = sp["schub_kn"] / (sp["mtow_t"] * 9.81)  # Schub-Gewichts-Verhaeltnis F / (m*g)
        print(f"{cs:8s} [{hx}] -> {tc:5s} ({sp['modell']:20s}) | MTOW: {sp['mtow_t']:5.1f}t | {sp['triebwerk']:18s} | Schub/Gewicht: {tw_ratio:.2f}")
    