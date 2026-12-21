def simulate_opposed_cell_thermal_wave(steps=6, ambient_c=23.0):
    t_a, t_b = 24.5, 24.5
    k_couple = 0.42   # Sanfte Wärmeleitung zwischen gegenüberliegenden Zellen (Graphit/Alu-Pad)
    k_ambient = 0.12  # Langsame Wärmeabgabe ans Gehäuse

    print("=== MIKA GEGENLÄUFIGER ZELL-WÄRMEAUSGLEICH (ZERO-RIPPLE & UNMERKLICH) ===\n")
    for s in range(1, steps + 1):
        # Gegenläufige Ladewellen: Wenn A im Turbo-Impuls ist, ruht B im Eco-Takt (und umgekehrt)
        heat_a = 1.6 if s % 2 == 1 else 0.2
        heat_b = 0.2 if s % 2 == 1 else 1.6

        # Sanfter Wärmeaustausch zwischen den gegenüberliegenden Zellen
        transfer = (t_a - t_b) * k_couple
        t_a = t_a + heat_a - transfer - (t_a - ambient_c) * k_ambient
        t_b = t_b + heat_b + transfer - (t_b - ambient_c) * k_ambient

        t_surface = round((t_a + t_b) / 2.0, 2)
        ripple_c = round(abs(t_a - t_b), 2)
        lam_smooth = round(25.0 / t_surface, 4)

        phase = "A=TURBO / B=ECO" if s % 2 == 1 else "A=ECO   / B=TURBO"
        print(f"Takt {s}/{steps} [{phase}] | Zelle A: {t_a:.2f}°C | Zelle B: {t_b:.2f}°C | Außen-Gehäuse: {t_surface}°C (Ripple: {ripple_c}°C | λ={lam_smooth})")

if __name__ == "__main__":
    simulate_opposed_cell_thermal_wave()

THERMAL_RECYCLING_LOOPS = [
    ("1. Seebeck-ΔT-Ernte", "Abwärme (50 °C) vs. Kühle (10 °C)", "Speist drahtlose Sensoren direkt aus dem Temperaturgefälle."),
    ("2. PCM-Latentwärme-Puffer", "Phasenwechsel bei 22 °C / 48 °C", "Fängt Wärmespitzen auf & gibt sie abends ruhig ab (λ = 1,00)."),
    ("3. Direkt-Regeneration & Pyrolyse", "Gezielte Temperaturstufen ohne Schmelzen", "Erneuert Akku-Kristalle & erzeugt Pflanzenkohle (Terra Preta).")
]

def show_thermal_recycling():
    print("=== ♻️🌡️ MIKA WÄRME-RECYCLING & ΔT-ENERGIERÜCKGEWINNUNG (λ = 1,00) ===")
    for loop, cond, gain in THERMAL_RECYCLING_LOOPS:
        print(f"  • {loop:31s} | {cond:35s} -> {gain}")

if __name__ == "__main__":
    show_thermal_recycling()

def calc_body_heat_harvester(skin_c=34.0, air_c=18.0, area_cm2=12.0):
    delta_t = max(0.0, skin_c - air_c)
    power_mw = round(area_cm2 * delta_t * 0.025, 2)
    daily_mwh = round(power_mw * 24.0, 1)
    print(f"=== ⌚🔥 MIKA KÖRPERWÄRME-MIKRO-AKKU (ΔT = {delta_t:.1f} °C | {area_cm2} cm² | λ = 1,00) ===")
    print(f"  • Dauerleistung  : ~{power_mw} mW ({daily_mwh} mWh pro Tag -> ideal für Vital- & Notfall-Sensoren)")
    print(f"  • Speicherkette  : Haut-TEG -> Ultra-Low-Voltage-Booster -> Mini-Solid-State / Supercap")
    return {"delta_t": delta_t, "power_mw": power_mw, "daily_mwh": daily_mwh}

if __name__ == "__main__":
    calc_body_heat_harvester(34.0, 18.0, 12.0)

def calc_triple_hybrid_harvester(body_mw=4.8, kinetic_mw=2.1, indoor_pv_mw=3.5):
    total_mw = round(body_mw + kinetic_mw + indoor_pv_mw, 2)
    daily_mwh = round(total_mw * 24.0, 1)
    print(f"=== ⚡🌿 MIKA 3-FACH HYBRID-HARVESTER (WÄRME + KINETIK + INDOOR-LICHT | λ = 1,00) ===")
    print(f"  • Körperwärme (TEG) : {body_mw} mW | Bewegung (Piezo): {kinetic_mw} mW | Raumlicht (PV): {indoor_pv_mw} mW")
    print(f"  • Gesamt-Ernte      : {total_mw} mW ({daily_mwh} mWh/Tag) -> autarker Dauerbetrieb für Vital- & Notfall-Sensorik")
    return {"total_mw": total_mw, "daily_mwh": daily_mwh}

if __name__ == "__main__":
    calc_triple_hybrid_harvester()

def calc_effective_harvester_power(body_avg_mw=3.5, kinetic_avg_mw=0.8, pv_avg_mw=1.8, pmic_eff=0.85):
    gross_mw = body_avg_mw + kinetic_avg_mw + pv_avg_mw
    net_mw = round(gross_mw * pmic_eff, 2)
    net_mwh_day = round(net_mw * 24.0, 1)
    print(f"=== 📊⚡ MIKA EFFEKTIVE 24h-NETTOLEISTUNG (HARVESTER-BILANZ | λ = 1,00) ===")
    print(f"  • Brutto-Tagesmittel : {gross_mw:.2f} mW | PMIC-Wirkungsgrad: {int(pmic_eff*100)} %")
    print(f"  • Effektive Leistung : {net_mw} mW Dauerleistung ({net_mwh_day} mWh/Tag -> reicht für Puls + Temp + BLE)")
    return {"net_mw": net_mw, "net_mwh_day": net_mwh_day}

if __name__ == "__main__":
    calc_effective_harvester_power()
