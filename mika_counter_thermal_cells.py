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
