import math

def calc_wave7_resonance_saving(static_mass_gt=2086.0, cycles=7, damping_q=0.92):
    # Statisches Gegengewicht (1 Takt) vs. phasenrichtige 7-Wellen-Resonanzdämpfung
    effective_gain = sum(damping_q ** k for k in range(cycles))
    mass_per_wave_gt = static_mass_gt / effective_gain
    saving_pct = (1.0 - (mass_per_wave_gt / static_mass_gt)) * 100.0
    lam_res = round((mass_per_wave_gt * effective_gain) / static_mass_gt, 3)

    print("=== MIKA 7-WELLEN-RESONANZ-DÄMPFER (CHANDLER-WOBBLE) ===")
    print(f"Statisches Einzel-Gegengewicht : {static_mass_gt:,.1f} Gt")
    print(f"Resonanz-Verstärkung ({cycles} Wellen) : {effective_gain:.2f}x (Gütefaktor Q={damping_q})")
    print(f"Nötige Takt-Masse pro Welle    : {mass_per_wave_gt:,.1f} Gt (-{saving_pct:.1f}% Masse pro Impuls)")
    print(f"Resonanz-Harmonie λ_wave7      : {lam_res} (phasensynchron)")

if __name__ == "__main__":
    calc_wave7_resonance_saving()
