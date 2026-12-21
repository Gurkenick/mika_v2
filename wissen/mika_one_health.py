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
