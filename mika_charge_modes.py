import math

MODES = {
    "ECO":        {"c_rate": 0.5, "base_wear_pct": 0.015, "max_temp": 35.0},
    "BALANCED":   {"c_rate": 1.0, "base_wear_pct": 0.032, "max_temp": 37.5},
    "TURBO_RUSH": {"c_rate": 2.2, "base_wear_pct": 0.115, "max_temp": 40.5},
}

def evaluate_charge_step(mode_name, soc_pct, temp_c, volt_mv, cap_mah=4000):
    cfg = MODES.get(mode_name.upper(), MODES["BALANCED"])
    c_req = cfg["c_rate"]

    temp_margin = max(0.0, (cfg["max_temp"] - temp_c) / 6.0)
    soc_margin  = max(0.0, (88.0 - soc_pct) / 15.0)
    dither_factor = min(1.0, temp_margin, soc_margin)

    if temp_c >= 42.0 or volt_mv >= 4220:
        dither_factor = 0.0

    c_actual = round(c_req * dither_factor, 2)
    current_ma = int(c_actual * cap_mah)
    temp_stress = math.exp(0.065 * max(0.0, temp_c - 25.0))
    wear_pct = round(cfg["base_wear_pct"] * (c_actual / max(0.1, c_req)) * temp_stress, 4)

    status = "VOLLGAS" if dither_factor >= 0.95 else ("DITHER-BREMSE" if dither_factor > 0 else "STOPP")
    return {"mode": mode_name.upper(), "c": c_actual, "ma": current_ma, "wear": wear_pct, "status": status}

def simulate_turbo_eco_wave(soc_start=20.0, soc_target=80.0, turbo_ratio=0.65, cap_mah=4000):
    # Vergleich: Dauer-Turbo vs. Hybrid-Welle (65% TURBO + 35% ECO-Ausgleich)
    c_turbo = MODES["TURBO_RUSH"]["c_rate"]
    c_eco   = MODES["ECO"]["c_rate"]
    c_eff   = round((turbo_ratio * c_turbo) + ((1.0 - turbo_ratio) * c_eco), 2)

    # Ladezeit für ΔSOC (in Minuten)
    delta_soc = (soc_target - soc_start) / 100.0
    mins_pure_turbo = round((delta_soc / c_turbo) * 60.0, 1)
    mins_wave       = round((delta_soc / c_eff) * 60.0, 1)
    mins_pure_eco   = round((delta_soc / c_eco) * 60.0, 1)

    # Thermischer & chemischer Verschleiß (I²R-Wärme sinkt in Eco-Phase quadratisch!)
    temp_turbo, temp_wave, temp_eco = 39.5, 33.2, 28.5
    wear_turbo = evaluate_charge_step("TURBO_RUSH", 55.0, temp_turbo, 3950, cap_mah)["wear"]
    wear_wave  = round(
        turbo_ratio * evaluate_charge_step("TURBO_RUSH", 55.0, temp_wave, 3920, cap_mah)["wear"] +
        (1.0 - turbo_ratio) * evaluate_charge_step("ECO", 55.0, temp_wave, 3880, cap_mah)["wear"], 4
    )
    wear_eco   = evaluate_charge_step("ECO", 55.0, temp_eco, 3860, cap_mah)["wear"]

    wear_saved_pct = round((1.0 - (wear_wave / wear_turbo)) * 100.0, 1)
    lam_hybrid = round(c_eff / 1.5, 3)

    print(f"=== MIKA HYBRID-WELLE: TURBO ({int(turbo_ratio*100)}%) + ECO-AUSGLEICH ({int((1-turbo_ratio)*100)}%) ===")
    print(f"1. Reiner ECO-Modus     : {mins_pure_eco:5.1f} Min | Temp: {temp_eco}°C | Verschleiß: -{wear_eco:.4f}%")
    print(f"2. Hybrid-Welle (MIKA)  : {mins_wave:5.1f} Min | Temp: {temp_wave}°C | Verschleiß: -{wear_wave:.4f}% (-{wear_saved_pct}% Schaden! | λ={lam_hybrid})")
    print(f"3. Dauer-TURBO (ohne)   : {mins_pure_turbo:5.1f} Min | Temp: {temp_turbo}°C | Verschleiß: -{wear_turbo:.4f}%")

if __name__ == "__main__":
    simulate_turbo_eco_wave(soc_start=20.0, soc_target=80.0, turbo_ratio=0.65)

from mika_battery_guard import PRIME_POWER_SLOTS

PRIME_CHARGE_PROFILES = {
    "eco":        {"primes": [7, 13],  "label": "Eco-Modus (19–44 W Sinus-Glättung)"},
    "wave_80":    {"primes": [7, 29],  "label": "Wellen-Laden (80 % Zellschutz-Puls)"},
    "night_rest": {"primes": [29, 61], "label": "Nacht-Ruhe (Minimaler Tiefschlaf-Takt)"}
}

def apply_prime_charge_profile(mode="wave_80"):
    cfg = PRIME_CHARGE_PROFILES.get(mode, PRIME_CHARGE_PROFILES["wave_80"])
    slot_map = {s[0]: s[1] for s in PRIME_POWER_SLOTS}
    active = [f"{p}s ({slot_map.get(p, 'Takt')})" for p in cfg["primes"]]
    print(f"=== ⚡🔋 MIKA LADE-PROFIL AKTIV: {cfg['label']} | λ = 1,00 ===")
    print(f"  • Aktive Primzahl-Takte : {', '.join(active)}")
    print(f"  • Kollisions-Abstand    : Erst nach {cfg['primes'][0] * cfg['primes'][1]} s gemeinsamer Impuls")
    return cfg

if __name__ == "__main__":
    for m in ("eco", "wave_80", "night_rest"):
        apply_prime_charge_profile(m)

def inspect_liion_cell_curve(voltage_v=3.85):
    pct = max(0, min(100, round((voltage_v - 3.20) / (4.20 - 3.20) * 100)))
    phase = "CC-Schnellaufnahme (Zellschonend)" if pct <= 80 else "CV-Sättigungsphase (Hoher Spannungsstress)"
    print(f"=== 🔋📈 MIKA LADEKURVEN- & SPANNUNGS-CHECK ({voltage_v:.2f} V -> ~{pct} % | λ = 1,00) ===")
    print(f"  • Aktuelle Lade-Phase : {phase}")
    print(f"  • Empfehlung          : 3,50 V–4,05 V (~30–80 %) im Alltag | 1x alle 3 Monate 10%->100% kalibrieren")
    return {"voltage_v": voltage_v, "est_pct": pct, "phase": phase}

if __name__ == "__main__":
    inspect_liion_cell_curve(3.85)
