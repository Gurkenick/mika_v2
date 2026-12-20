import math

def calc_counterweight_trim(imbalance_gt=2150.0, source_lat=38.0, counter_lat=-45.0):
    # Geometrischer Trägheitshebel sin(2 * Breite)
    lever_src = abs(math.sin(math.radians(2.0 * source_lat)))
    lever_cnt = abs(math.sin(math.radians(2.0 * counter_lat)))

    # Nötige Gegenmasse für perfektes Gleichgewicht (λ_trim = 1.00)
    required_counter_gt = imbalance_gt * (lever_src / max(0.01, lever_cnt))
    kariba_dams = required_counter_gt / 180.0  # Vergleich: Kariba-Stausee = 180 Gt

    print("=== MIKA ERDACHSEN-TRIMMUNG: WASSERSILO- & GEGENGEWICHTS-RECHNER ===")
    print(f"Entnommene Masse (Nord, {source_lat:+.0f}°) : {imbalance_gt:,.0f} Gt (Hebel: {lever_src:.3f})")
    print(f"Gegen-Position (Süd, {counter_lat:+.0f}°)   : Hebel = {lever_cnt:.3f}")
    print(f"Nötiges Gegengewicht (λ=1.00) : {required_counter_gt:,.0f} Gt Wasser")
    print(f"Entspricht                    : {kariba_dams:.1f}x größter Stausee der Erde (Kariba)")

if __name__ == "__main__":
    calc_counterweight_trim()
