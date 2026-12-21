def analyze_strait_bridge_physics(v_open_ms=1.6, blockage_ratio=0.22, pier_width_m=8.0, depth_m=12.0, rho=1015.0):
    # 1. Venturi-Effekt: Strömungsbeschleunigung durch Querschnittsverengung (Dämme + Pfeiler)
    v_pier_ms = v_open_ms / max(0.2, (1.0 - blockage_ratio))

    # 2. Dynamischer Strömungsdruck & Gesamtkraft auf einen Pfeiler (F = 0.5 * rho * v^2 * c_d * A)
    c_d = 1.15
    area_m2 = pier_width_m * depth_m
    force_kn = (0.5 * rho * (v_pier_ms ** 2) * c_d * area_m2) / 1000.0

    # 3. Kolk-Tiefe (Ausspülung im weichen Schlickboden ohne Steinschüttung, nach Breusers-Formel ~ 1.5 * b)
    scour_depth_m = round(1.5 * pier_width_m * min(1.3, v_pier_ms / 1.5), 2)
    lam_stability = round(depth_m / max(1.0, depth_m + scour_depth_m), 3)

    print("=== MIKA MEERENGEN-STRÖMUNGS- & GRÜNDUNGS-ANALYSE ===")
    print(f"Freie Sturm-Strömung     : {v_open_ms:.2f} m/s ({v_open_ms*3.6:.1f} km/h)")
    print(f"Düseneffekt am Pfeiler   : {v_pier_ms:.2f} m/s ({v_pier_ms*3.6:.1f} km/h | Verengung {int(blockage_ratio*100)}%)")
    print(f"Strömungskraft / Pfeiler : {force_kn:,.1f} kN (~{force_kn/9.81:,.0f} Tonnen Seitendruck)")
    print(f"Max. Kolk-Ausspülung     : -{scour_depth_m} m im Schlickboden (Gründungs-λ = {lam_stability})")

if __name__ == "__main__":
    analyze_strait_bridge_physics()
