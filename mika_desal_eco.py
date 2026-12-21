def calc_desalination_efficiency(salinity_g_per_l=4.0, target_g_per_l=0.4, volume_km3=1.0):
    # Osmotischer Druck (ca. 0.78 Bar pro g/l Salzgehalt)
    osmotic_bar = salinity_g_per_l * 0.78
    # Spezifischer Energiebedarf (kWh pro m³) inkl. Pumpenverluste
    kwh_per_m3 = round(0.45 + (salinity_g_per_l * 0.082), 2)
    ocean_ref_kwh = round(0.45 + (35.0 * 0.082), 2)

    saving_pct = round((1.0 - (kwh_per_m3 / ocean_ref_kwh)) * 100.0, 1)
    total_gwh = round(kwh_per_m3 * volume_km3 * 1_000.0, 1)
    lam_salt = round(target_g_per_l / max(0.01, salinity_g_per_l), 3)

    print(f"=== MIKA BRACKWASSER-ENTSALZUNG ({salinity_g_per_l} g/l -> {target_g_per_l} g/l) ===")
    print(f"Osmotischer Gegendruck    : {osmotic_bar:.1f} Bar (statt {35.0*0.78:.1f} Bar im Ozean)")
    print(f"Energiebedarf pro m³      : {kwh_per_m3} kWh/m³ (Ozean: {ocean_ref_kwh} kWh/m³ -> -{saving_pct}% Strom!)")
    print(f"Gesamtstrom für {volume_km3} km³   : {total_gwh:,.1f} GWh (per Solar-Umkehrosmose)")
    print(f"Salz-Reduktions-Faktor λ  : {lam_salt}")

if __name__ == "__main__":
    calc_desalination_efficiency(salinity_g_per_l=4.0, target_g_per_l=0.4, volume_km3=1.0)

CLOSED_HYDROCARBON_CYCLE = [
    ("1. Altöl-Re-Raffination", "Vakuumdestillation & Hydrotreating gewinnen aus 100 L Altöl wieder ~70 L reines Basisöl."),
    ("2. Mineral-Bindung (Bitumen & Perlit)", "Schwere Rückstände werden fest in Gestein (Asphalt) oder porösem Vulkan-Perlit/Zeolith gebunden."),
    ("3. Pyrolyse-Kreislauf", "Unter Luftabschluss werden Reststoffe in kurzkettige Kohlenwasserstoffe für neue Werkstoffe zerlegt."),
    ("4. Strikte Boden-Trennung (Regel 2)", "0 Tropfen Öl in Erde oder Vulkanboden — geschlossener Industriekreislauf (λ = 1,00).")
]

def show_closed_hydrocarbon_cycle(speak=True):
    print("=== ♻️🛢️ MIKA GESCHLOSSENER ÖL- & KOHLENWASSERSTOFF-KREISLAUF (λ = 1,00) ===")
    for step, desc in CLOSED_HYDROCARBON_CYCLE:
        print(f"  • {step:36s}: {desc}")
    if speak:
        from mika_voice_tune import speak_mika_character
        speak_mika_character(
            "Öl gehört niemals in den Boden, sondern in einen geschlossenen Kreislauf: "
            "Re-Raffination, Mineral-Bindung und Pyrolyse gewinnen wertvolle Rohstoffe sauber zurück."
        )

if __name__ == "__main__":
    show_closed_hydrocarbon_cycle(speak=True)

TERRA_PRETA_CARBON_BRIDGE = [
    ("1. Thermische Trennung (Pyrolyse)", "Spaltet organische Stoffe unter Luftabschluss (500–800 °C) in Synthesegas und reines Kohlenstoff-Gerüst."),
    ("2. Aktivkohle-Schwamm (1.000 m²/g)", "Reiner poröser Kohlenstoff speichert Wasser und Nährstoffe im Wüsten- und Vulkanboden ohne Giftstoffe."),
    ("3. Terra-Preta-Belebung", "Aufgeladen mit Kompost, Urgesteinsmehl und Mikroorganismen entsteht dauerhaft fruchtbare Schwarzerde."),
    ("4. Saubere Stoff-Trennung (λ = 1,00)", "Biomasse wird zu Terra-Preta-Kohlenstoff; Altöl bleibt getrennt in der geschlossenen Re-Raffination.")
]

def show_terra_preta_carbon_bridge(speak=True):
    print("=== 🌱⚫ MIKA KOHLENSTOFF-TRENNUNGS- & TERRA-PRETA-PRINZIP (λ = 1,00) ===")
    for step, desc in TERRA_PRETA_CARBON_BRIDGE:
        print(f"  • {step:36s}: {desc}")
    if speak:
        from mika_voice_tune import speak_mika_character
        speak_mika_character(
            "Durch saubere Trennung entsteht aus reinem Kohlenstoff das Terra-Preta-Prinzip: "
            "Ein poröser Schwamm für Wasser und Nährstoffe, während Altöl getrennt im geschlossenen Kreislauf bleibt."
        )

if __name__ == "__main__":
    show_terra_preta_carbon_bridge(speak=True)

SALTWATER_ENERGY_LOOP = [
    ("1. Solar-Entsalzung & Brine-Tank", "Membran-Entsalzung + Salzwasser-Speicher", "Nutzt Stromspitzen zur Trinkwassergewinnung & lädt Sole-Tanks."),
    ("2. Ungiftiger Redox-Flow-Speicher", "Wässriger Salzwasser-Elektrolyt (Na+/Cl-)", "100 % unbrennbar, >15.000 Zyklen, kein Lithium oder Kobalt."),
    ("3. Reverse Elektrodialyse (RED)", "Salzgradienten-Stromerzeugung bei Nacht", "Gewinnt aus dem Konzentrationsgefälle ruhige Grundlast (λ = 1,00).")
]

def show_saltwater_energy_coupling():
    print("=== 🌊🔋 MIKA SALZWASSER-SPEICHER & ENTSALZUNGS-KREISLAUF (BRINE-LOOP | λ = 1,00) ===")
    for step, tech, gain in SALTWATER_ENERGY_LOOP:
        print(f"  • {step:32s} | {tech:38s} -> {gain}")

if __name__ == "__main__":
    show_saltwater_energy_coupling()

INLAND_TERRA_PRETA_ION_LOOP = [
    ("1. Geschlossener Zweitank-Gradient", "Regenerierbare Salz-/Lignin-Lösung (0 % Meerzugang)", "Speichert Solar- & Abwärmestrom in geschlossenen Tanks (λ = 1,00)."),
    ("2. Terra-Preta Ionen-Schwamm", "Pflanzenkohle bindet K+, Ca2+, Mg2+ & NH4+", "Verhindert Nährstoff-Auswaschung in Binnengewässer & Grundwasser."),
    ("3. Osmotischer Boden-Puffer", "Kapillare Wasser- & Nährstoffspeicherung", "Schützt regionale Böden bei Trockenheit und Starkregen.")
]

def show_inland_ion_terra_preta():
    print("=== 🌱💧 MIKA BINNEN-IONENSPEICHER & TERRA-PRETA-KREISLAUF (OHNE MEERZUGANG | λ = 1,00) ===")
    for step, mech, gain in INLAND_TERRA_PRETA_ION_LOOP:
        print(f"  • {step:33s} | {mech:42s} -> {gain}")
