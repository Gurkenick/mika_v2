def simulate_active_cell_flow(cells_mv=None, nominal_ah=5.0, cycles=6):
    if cells_mv is None:
        # Ungleicher Ausgangszustand (Zelle 3 hängt hinterher -> begrenzt das ganze Paket!)
        cells_mv = [3920.0, 3890.0, 3680.0, 3910.0]

    def usable_ah(c_list):
        # Schwächste Zelle bestimmt die nutzbare Gesamtkapazität (3000 mV = 0%, 4200 mV = 100%)
        min_soc = max(0.0, (min(c_list) - 3000.0) / 1200.0)
        return round(nominal_ah * min_soc, 3)

    ah_before = usable_ah(cells_mv)
    print("=== MIKA ZELL-FLIESSZYKLUS (ACTIVE CELL BALANCING -> λ = 1.00) ===")
    print(f"Start-Zellen (mV)  : {[round(c, 1) for c in cells_mv]} -> Nutzbar: {ah_before} Ah")

    # Fließzyklen: Energie fließt von stärkster zu schwächster Zelle (94% Wirkungsgrad)
    for step in range(1, cycles + 1):
        hi = cells_mv.index(max(cells_mv))
        lo = cells_mv.index(min(cells_mv))
        delta = (cells_mv[hi] - cells_mv[lo]) * 0.35
        cells_mv[hi] -= delta
        cells_mv[lo] += delta * 0.94

        avg_mv = sum(cells_mv) / len(cells_mv)
        lam_spread = round(min(cells_mv) / avg_mv, 4)
        print(f"Fließ-Takt {step}/{cycles}     : {[round(c, 1) for c in cells_mv]} | Balance λ={lam_spread}")

    ah_after = usable_ah(cells_mv)
    gain_pct = round(((ah_after - ah_before) / max(0.01, ah_before)) * 100.0, 1)
    print(f"\nErgebnis nach Ausgleich: {ah_after} Ah (+{gain_pct}% mehr nutzbare Kapazität ohne neue Zellen!)")

if __name__ == "__main__":
    simulate_active_cell_flow()
