ONE_HEALTH_STRATEGIES = [
    ("1. Schraubenwurm-Prinzip (SIT)", "Sterile Insekten & Wolbachia-Mücken", "Stoppt Schädlinge & Dengue biologisch ohne flächige Gifte."),
    ("2. Abwasser-Frühwarnung",        "PCR/Sequenzierung im Klärwerk",      "Erkennt Viruswellen 5–10 Tage vor Klinik-Belastung."),
    ("3. One-Health-Vernetzung",       "Mensch + Tier + Umwelt (WHO GHO)",   "Verbindet Zoonose-Überwachung & gezielte Schnelltests.")
]

def show_one_health_strategies():
    print("=== 🦟🌍 MIKA ONE-HEALTH & PRÄZISIONS-ABWEHR (SCHRAUBENWURM-LEHRE) ===")
    for name, tech, gain in ONE_HEALTH_STRATEGIES:
        print(f"  • {name:30s} | {tech:35s} -> {gain}")

if __name__ == "__main__":
    show_one_health_strategies()

def detect_subtle_anomaly(baseline, current, label="Signal"):
    diff = round(current - baseline, 2)
    pct = round((abs(diff) / max(0.01, abs(baseline))) * 100, 1)
    status = "🔍 KLEINE BESONDERHEIT ERKANNT -> Ruhig beobachten & abgleichen" if pct >= 12.0 else "🟢 IM NORMALEN RAHMEN"
    print(f"=== 🔬🎯 MIKA BESONDERHEITEN-CHECK ({label}: Basis {baseline} -> Aktuell {current} | Δ {diff:+} / {pct}%) ===")
    print(f"  • Bewertung : {status}")
    return pct >= 12.0

if __name__ == "__main__":
    detect_subtle_anomaly(100.0, 115.0, "Umwelt-/Biomarker")

TARGETED_WHO_INDICATORS = {
    "ZOONOTIC_DISEASES_SPILLOVER": ("Zoonose-Übertritt", 10.0, 11.8),
    "SDGPM25":                     ("Feinstaub PM2.5 (µg/m³)", 9.5, 10.1),
    "RADON_Q201":                  ("Radon-Schutzstatus", 1.0, 1.0),
    "WSH_WATER_SAFELY_MANAGED":    ("Trinkwasser-Sicherheit (%)", 99.0, 99.0)
}

def targeted_indicator_scan():
    print("=== 🎯🔍 MIKA GEZIELTE INDIKATOR-SUCHE (WHO GHO ANKER) ===")
    for code, (label, base, cur) in TARGETED_WHO_INDICATORS.items():
        print(f"  • Indikator [{code}] ({label}):")
        detect_subtle_anomaly(base, cur, label)

if __name__ == "__main__":
    targeted_indicator_scan()
