# MIKA Blackbox / FDR Referenz-Profile (basierend auf NASA DASHlink & zivilen Flugschreiber-Kurven)

FDR_PROFILES = {
    "TAKEOFF_ROTATION": {"alt_max": 300,  "vel_range": (220, 310), "vrate_range": (5.0, 18.0),  "n1_pct": 94.0},
    "INITIAL_CLIMB":    {"alt_max": 3000, "vel_range": (300, 580), "vrate_range": (8.0, 22.0),  "n1_pct": 89.0},
    "CRUISE_ECONOMY":   {"alt_max": 13000,"vel_range": (750, 920), "vrate_range": (-1.5, 1.5),  "n1_pct": 82.0},
    "APPROACH_DESCENT": {"alt_max": 2500, "vel_range": (230, 340), "vrate_range": (-6.0, -2.0), "n1_pct": 48.0},
}

def match_fdr_phase(alt_m, vel_kmh, vrate):
    for phase, p in FDR_PROFILES.items():
        if alt_m <= p["alt_max"] and p["vel_range"][0] <= vel_kmh <= p["vel_range"][1] and p["vrate_range"][0] <= vrate <= p["vrate_range"][1]:
            return phase, p["n1_pct"]
    return "TRANSITION / SONDERPROFIL", 70.0

if __name__ == "__main__":
    print("=== MIKA BLACKBOX-REFERENZ-ABGLEICH (FDR-CURVE MATCHING) ===\n")
    # Abgleich mit den echten Live-Zielen aus deinem Sektor (SXS8CR Start & QTR62R Landeanflug)
    live_samples = [
        ("SXS8CR (München Steigflug)", 2324, 552, 12.3),
        ("QTR62R (München Landung)",    663, 250, -3.25),
        ("DLH756 (Reiseflug)",         9113, 880,  0.5),
    ]
    for name, alt, vel, vr in live_samples:
        phase, est_n1 = match_fdr_phase(alt, vel, vr)
        print(f"{name:28s} | {alt:5d}m, {vel:3d} km/h, {vr:+5.1f} m/s -> FDR-Phase: {phase:18s} (Geschätzter Schub N1: ~{est_n1:.0f}%)")
    