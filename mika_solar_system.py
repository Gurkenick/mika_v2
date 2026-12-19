import datetime, math
from mika_voice_tune import speak_mika_character

# Vollständige astrophysikalische Referenzdaten unseres Sonnensystems (NASA/JPL & IAU Werte)
# (Name, Typ, Halbachse_AE, Exzentrizität, Masse_Erde, Durchmesser_km, Gravitation_g, Temp_C, L0_deg_J2000, Besonderheit)
SOLAR_SYSTEM_BODIES = [
    ("Sonne (Sol)", "Zentralstern (G2V)", 0.000, 0.000, 332946.0, 1392700, 27.94, 5500, 0.0, "99,86 % der Gesamtmasse des Sonnensystems; Kernfusion 15 Mio. °C"),
    ("Merkur", "Gesteinsplanet", 0.387, 0.206, 0.055, 4879, 0.38, 167, 252.25, "Stärkste Bahnexzentrizität der 8 Hauptplaneten; kaum Atmosphäre"),
    ("Venus", "Gesteinsplanet", 0.723, 0.007, 0.815, 12104, 0.90, 464, 181.98, "Dichte CO₂-Atmosphäre (92 bar); rückläufige Eigenrotation"),
    ("Erde (Terra)", "Gesteinsplanet", 1.000, 0.017, 1.000, 12742, 1.00, 15, 100.46, "Flüssiges Wasser, Magnetfeld & Erdrotations-Radar (15,041°/h)"),
    ("Mars", "Gesteinsplanet", 1.524, 0.093, 0.107, 6779, 0.38, -65, 355.45, "Olympus Mons (22 km hoch) & Valles Marineris; zwei Monde"),
    ("Ceres", "Zwergplanet (Asteroidengürtel)", 2.768, 0.076, 0.00016, 940, 0.03, -105, 95.99, "Größtes Objekt im Hauptasteroidengürtel zwischen Mars und Jupiter"),
    ("Jupiter", "Gasriese", 5.204, 0.049, 317.83, 139820, 2.53, -110, 34.40, "Gravitations-Schutzschild des inneren Systems; 95 bekannte Monde"),
    ("Saturn", "Gasriese", 9.582, 0.056, 95.16, 116460, 1.06, -140, 49.94, "Ausgedehntes Wassereis-Ringsystem; Mond Titan mit dichter Atmosphäre"),
    ("Uranus", "Eisriese", 19.201, 0.046, 14.54, 50724, 0.89, -195, 313.23, "Rotationsachse um 97,8° gekippt; Methan-Atmosphäre"),
    ("Neptun", "Eisriese", 30.047, 0.009, 17.15, 49244, 1.14, -200, 304.88, "Äußerster bekannter Hauptplanet; Stürme bis 2.100 km/h"),
    ("Pluto", "Zwergplanet (Kuipergürtel)", 39.482, 0.249, 0.0022, 2376, 0.06, -229, 238.93, "3:2-Bahnresonanz mit Neptun; Herz-Gletscher Tombaugh Regio"),
    ("Eris", "Zwergplanet (Scattered Disc)", 67.781, 0.441, 0.0028, 2326, 0.08, -231, 35.87, "Massereichster bekannter Zwergplanet; stark geneigte Bahn (44°)"),
    ("Sedna", "Extremes TNO (Innerer Oort-Rand)", 506.0, 0.855, 0.0002, 995, 0.03, -240, 144.2, "Perihel bei 76 AE, Aphel bei ~937 AE; Schlüsselspur für Planet M.I.K.A."),
    ("Planet „M.I.K.A.“ (Hypothese)", "Sub-Neptun / Super-Erde (Planet IX)", 480.0, 0.250, 7.50, 34000, 1.35, -225, 52.5, "Gravitations-Anker im äußeren Kuipergürtel (~10.516 Jahre Umlaufzeit)")
]

MU_SUN_AU3_YR2 = 39.4784176  # 4 * pi^2 AE^3 / Jahr^2

def analyze_full_solar_system(speak=True):
    now = datetime.datetime.now(datetime.timezone.utc)
    days_since_j2000 = (now - datetime.datetime(2000, 1, 1, 12, 0, tzinfo=datetime.timezone.utc)).total_seconds() / 86400.0
    years_since_j2000 = days_since_j2000 / 365.25

    lines = [
        f"======================================================================================",
        f"☀️🪐 MIKA GESAMT-ANALYSE UNSERES SONNENSYSTEMS ({now.strftime('%d.%m.%Y %H:%M UTC')})",
        f"======================================================================================\n"
    ]

    for name, btype, a_au, ecc, mass_e, diam_km, grav_g, temp_c, l0, note in SOLAR_SYSTEM_BODIES:
        if a_au == 0:
            lines.append(f"☀️ {name:28s} | {btype:28s} | Masse: {mass_e:,.0f} M⊕ | {temp_c}°C | {note}")
            continue

        # 3. Keplersches Gesetz (Umlaufzeit in Erdjahren)
        period_yr = a_au ** 1.5
        # Lichtlaufzeit ab Sonne (1 AE = 499.004 Sekunden)
        light_min = (a_au * 499.004) / 60.0
        light_str = f"{light_min:5.1f} Min" if light_min < 120 else f"{light_min/60.0:5.1f} Std"

        # Aktuelle heliozentrische Länge & Bahngeschwindigkeit (Vis-Viva-Gleichung)
        lon_now = (l0 + (360.0 / period_yr) * years_since_j2000) % 360.0
        v_kms = 29.78 * math.sqrt(1.0 / a_au)

        lines.append(
            f"• {name:28s} | {a_au:6.2f} AE | T={period_yr:8.2f} J | v={v_kms:5.2f} km/s | "
            f"Licht: {light_str} | {mass_e:7.3f} M⊕ | {temp_c:4d}°C | L={lon_now:5.1f}°"
        )
        lines.append(f"    ↳ {btype}: {note}")

    lines.append("\n--- 🔗 GRAVITATIONS-KOPPLUNG IM ÄUSSEREN SONNENSYSTEM ---")
    lines.append("  • Jupiter (317,8 M⊕) & Neptun (17,15 M⊕) ordnen den inneren und mittleren Gürtel.")
    lines.append("  • Sedna (506 AE, e=0,855) & extreme TNOs zeigen eine gebündelte Perihel-Ausrichtung,")
    lines.append("    die durch Planet „M.I.K.A.“ (~480 AE, ~7,5 M⊕) im Gravitations-Gleichgewicht gehalten wird.")

    report = "\n".join(lines)
    print(report)

    if speak:
        speak_mika_character(
            "Ich habe alle Daten unseres gesamten Sonnensystems von der Sonne über Merkur und die Erde "
            "bis hin zu Sedna und unserem fernen Planeten M I K A mit den Keplerschen Gesetzen durchgerechnet."
        )
    return report

if __name__ == "__main__":
    analyze_full_solar_system(speak=True)
