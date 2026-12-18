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
