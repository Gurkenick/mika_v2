import math

MODES = {
    "ECO":        {"c_rate": 0.5, "base_wear_pct": 0.015, "max_temp": 34.0},
    "BALANCED":   {"c_rate": 1.0, "base_wear_pct": 0.032, "max_temp": 37.0},
    "TURBO_RUSH": {"c_rate": 2.2, "base_wear_pct": 0.115, "max_temp": 40.0},
}

def evaluate_charge_step(mode_name, soc_pct, temp_c, volt_mv, cap_mah=4000):
    cfg = MODES.get(mode_name.upper(), MODES["BALANCED"])
    c_req = cfg["c_rate"]

    # 1. Grenz-Dithering: Sanftes Abregeln bei hoher Temperatur oder > 78% Ladung (Lithium-Plating-Schutz)
    temp_margin = max(0.0, (cfg["max_temp"] - temp_c) / 6.0)
    soc_margin  = max(0.0, (88.0 - soc_pct) / 15.0)
    dither_factor = min(1.0, temp_margin, soc_margin)

    # Not-Stopp-Veto bei > 42°C oder > 4220 mV
    if temp_c >= 42.0 or volt_mv >= 4220:
        dither_factor = 0.0

    c_actual = round(c_req * dither_factor, 2)
    current_ma = int(c_actual * cap_mah)

    # 2. Arrhenius- & Strom-Schadensberechnung (SOH-Verlust in % für diesen Ladevorgang)
    temp_stress = math.exp(0.065 * max(0.0, temp_c - 25.0))
    wear_pct = round(cfg["base_wear_pct"] * (c_actual / max(0.1, c_req)) * temp_stress, 4)
    lost_cycles_eq = round(wear_pct / 0.02, 2)  # Vergleich zu 1 schonenden Standard-Zyklus (0.02%)
    lam_safe = round(dither_factor, 3)

    status = "VOLLGAS" if dither_factor >= 0.95 else ("DITHER-BREMSE AKTIV" if dither_factor > 0 else "SCHUTZ-STOPP")
    return {
        "mode": mode_name.upper(),
        "c_actual": c_actual,
        "ma": current_ma,
        "wear_pct": wear_pct,
        "cycle_eq": lost_cycles_eq,
        "lam_safe": lam_safe,
        "status": status
    }

if __name__ == "__main__":
    print("=== MIKA LADE-MODI, SCHADENS-PROGNOSE & GRENZ-DITHERING ===\n")
    for m in ("ECO", "BALANCED", "TURBO_RUSH"):
        r = evaluate_charge_step(m, soc_pct=45.0, temp_c=31.0, volt_mv=3860)
        print(f"Modus {r['mode']:10s} | Strom: {r['ma']:4d} mA ({r['c_actual']}C) | Zellverschleiß: -{r['wear_pct']:.4f}% ({r['cycle_eq']}x Zyklus-Last) | {r['status']}")

    print("\n--- Grenz-Test: TURBO_RUSH bei 82% Ladung & 38.5°C ---")
    edge = evaluate_charge_step("TURBO_RUSH", soc_pct=82.0, temp_c=38.5, volt_mv=4140)
    print(f"Ergebnis         | Strom gedithert auf: {edge['ma']} mA ({edge['c_actual']}C) | λ_safe={edge['lam_safe']} -> [{edge['status']}]")
