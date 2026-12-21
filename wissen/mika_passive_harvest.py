def calc_passive_thermal_harvest(delta_t_k=14.0, area_cm2=16.0, sensor_load_mw=35.0):
    # Typischer TEG-Ertrag bei kleinem ΔT: ca. 0.18 mW pro cm² und Kelvin²/100
    harvest_mw = round(area_cm2 * 0.18 * ((delta_t_k / 10.0) ** 2), 1)
    net_mw = round(harvest_mw - sensor_load_mw, 1)
    lam_autark = round(harvest_mw / max(0.1, sensor_load_mw), 2)

    print("=== MIKA PASSIVES LADEN (THERMISCHES ENERGY HARVESTING) ===")
    print(f"Temperatur-Gefälle ΔT : {delta_t_k} K (Fläche: {area_cm2} cm²)")
    print(f"Passive Ladeleistung  : {harvest_mw} mW ({harvest_mw/1000:.3f} W)")
    print(f"Verbrauch Sensor-Node : {sensor_load_mw} mW")
    print(f"Energie-Bilanz        : {net_mw:+.1f} mW | Autarkie-Faktor λ = {lam_autark} ({'AUTARK / LÄDT' if lam_autark >= 1.0 else 'NUR ERHALTUNG'})")

if __name__ == "__main__":
    calc_passive_thermal_harvest(delta_t_k=14.0, area_cm2=16.0, sensor_load_mw=35.0)
