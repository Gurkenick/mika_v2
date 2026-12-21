OPEN_DATA_FEEDS = [
    ("1. Wetter & Solarstrahlung", "Open-Meteo / DWD (Neuötting 48.24N, 12.68E)", "Globalstrahlung (W/m²) & Temperatur für Solar-/ΔT-Vorschau."),
    ("2. Pegelstände Inn & Salzach","HND Bayern / Pegelonline (Neuötting/Burghausen)","Echtzeit-Wasserstand & Abfluss für regionale Vorsorge."),
    ("3. Weltraumwetter (Kp-Index)", "NOAA Space Weather Prediction Center",         "Sonnenwind & Erdmagnetfeld für den Kosmos-Monitor."),
    ("4. Seismik & Luftqualität",  "EMSC-FDSN & Sensor.Community (PM2.5/hPa)",     "Bebenwellen & regionale Luftwerte auf ausdrücklichen Abruf (λ = 1,00).")
]

def show_open_telemetry_catalog():
    print("=== 🌍📊 MIKA OFFENER MESSDATEN-KATALOG (ON-DEMAND SCHLEUSE | λ = 1,00) ===")
    for cat, src, use in OPEN_DATA_FEEDS:
        print(f"  • {cat:28s} | {src:45s} -> {use}")

if __name__ == "__main__":
    show_open_telemetry_catalog()
