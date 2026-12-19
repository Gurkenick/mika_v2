import math

def compare_ballistic_vs_glide(v0_ms=18.0, glide_ratio=14.0, g=9.81):
    # 1. Rein ballistischer Wurf (40° mit typischem Luftwiderstands-Faktor 0.78)
    range_ballistic = round(((v0_ms ** 2) * math.sin(math.radians(80.0)) / g) * 0.78, 1)

    # 2. Zoom-and-Glide (Anfangsenergie in Höhe umwandeln & mit optimaler Gleitzahl abgleiten)
    # 72% der kinetischen Energie werden in Steighöhe h = v^2 / (2g) umgesetzt
    climb_height_m = ((v0_ms ** 2) / (2.0 * g)) * 0.72
    range_glide = round(climb_height_m * glide_ratio, 1)

    gain_factor = round(range_glide / max(0.1, range_ballistic), 2)
    print("=== MIKA AERODYNAMIK: BALLISTIK VS. ZIVILER GLEITFLUG ===")
    print(f"Startgeschwindigkeit : {v0_ms:.1f} m/s ({v0_ms*3.6:.1f} km/h)")
    print(f"Ballistische Parabel : {range_ballistic:6.1f} m (ohne Auftriebsflächen)")
    print(f"Gleitflug (1:{glide_ratio:.0f})     : {range_glide:6.1f} m (aus {climb_height_m:.1f} m Steighöhe -> {gain_factor}x Reichweite!)")

if __name__ == "__main__":
    compare_ballistic_vs_glide(v0_ms=18.0, glide_ratio=14.0)
