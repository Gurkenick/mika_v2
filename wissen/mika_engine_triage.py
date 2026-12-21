# MIKA Triebwerks-Signatur-Klassifizierer & Ressourcen-Triage

def classify_and_prioritize(ir_um, power_w, acoustic_hz, has_transponder):
    if has_transponder and 2.8 <= ir_um <= 3.6:
        return "TURBOFAN (Zivilflug)", "PRIO 0 -> Verwerfen (0% Last)"
    if ir_um < 2.2 and power_w > 100000 and acoustic_hz < 30:
        return "HOCHLEISTUNGS-TRIEBWERK", "PRIO 2 -> Halb-Bahn + 3-Kanal-Voting aktiv"
    if 5.0 <= ir_um <= 7.5 and 90 <= acoustic_hz <= 450:
        return "KOLBENMOTOR / ROTOR", "PRIO 1 -> Akustik-Fokus (Eco-Tracking)"
    return "UNBEKANNT / HINTERGRUND", "PRIO 0 -> Beobachten"

print("=== MIKA TRIEBWERKS-TRIAGE & RESSOURCEN-SPARMODUS ===\n")
events = [
    ("Objekt A (DLH9913)",  3.14,  32945.0,  180.0, True),
    ("Objekt B (Tiefflug)", 6.39,    119.6,  240.0, False),
    ("Objekt C (Stark-IR)", 1.55, 837689.7,   12.4, False),
]

for name, lam, pwr, hz, xpdr in events:
    etype, action = classify_and_prioritize(lam, pwr, hz, xpdr)
    print(f"{name:20s} | IR: {lam:4.2f} µm ({pwr:9,.1f} W) | Ton: {hz:5.1f} Hz -> {etype:24s} | {action}")
