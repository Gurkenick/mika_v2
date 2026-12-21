def classify_and_cluster_cells(cell_tests):
    class_a, class_b, scrap = [], [], []

    print("=== MIKA SECOND-LIFE ZELL-SORTIERUNG & RESSOURCEN-RECYCLING ===\n")
    for cid, rest_mv, load_drop_mv, temp_c in cell_tests:
        # Sicherheits-Gate: Hitze oder Tiefentladung -> sofort aussortieren
        if rest_mv < 2800 or temp_c > 42.0 or load_drop_mv > 350:
            scrap.append((cid, rest_mv, load_drop_mv))
            print(f"  [RECYCLING/STOP] {cid}: {rest_mv} mV | Einbruch -{load_drop_mv} mV | {temp_c}°C -> Sicherheits-Ausschluss")
        elif load_drop_mv <= 90 and rest_mv >= 3800:
            class_a.append((cid, rest_mv, load_drop_mv))
            print(f"  [KLASSE A - HOCH] {cid}: {rest_mv} mV | Einbruch -{load_drop_mv} mV -> Mobil / Lastspitzen")
        else:
            class_b.append((cid, rest_mv, load_drop_mv))
            print(f"  [KLASSE B - 2ND ] {cid}: {rest_mv} mV | Einbruch -{load_drop_mv} mV -> Parallel-Heimspeicher / USV")

    # Durch Parallelschaltung von N Second-Life-Zellen sinkt der Last-Einbruch auf 1/N!
    if class_b:
        n = len(class_b)
        avg_drop = sum(c[2] for c in class_b) / n
        parallel_drop = round(avg_drop / n, 1)
        lam_2nd = round(1.0 - (parallel_drop / 3800.0), 4)
        print(f"\nSecond-Life-Verbund ({n}x parallel): Last-Einbruch sinkt von -{avg_drop:.0f} mV auf -{parallel_drop} mV (λ_Cluster={lam_2nd})")

if __name__ == "__main__":
    sample_cells = [
        ("Zelle-01", 3950,  55, 24.0),
        ("Zelle-02", 3820, 180, 25.5),  # hoher Innenwiderstand, aber sicher -> perfekt für Parallel-Puffer!
        ("Zelle-03", 3790, 210, 26.0),  # hoher Innenwiderstand -> Parallel-Puffer
        ("Zelle-04", 3810, 195, 25.0),  # hoher Innenwiderstand -> Parallel-Puffer
        ("Zelle-05", 2450, 480, 44.5),  # tiefentladen & heiß -> sicher aussortieren
    ]
    classify_and_cluster_cells(sample_cells)
