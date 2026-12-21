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

import json, urllib.request

METEO_URL = "https://open-meteo.com"
INN_URL = "https://wsv.de"

def fetch_neuoetting_live():
    print("=== 🌤️🌊 MIKA LIVE-TELEMETRIE NEUÖTTING (STUFE 2/3 ON-DEMAND | λ = 1,00) ===")
    try:
        cur = json.loads(urllib.request.urlopen(METEO_URL, timeout=4.0).read().decode()).get("current", {})
        t_air = cur.get("temperature_2m", "?")
        print(f"  • Wetter Neuötting : {t_air} °C | Druck {cur.get('surface_pressure')} hPa | Solar {cur.get('shortwave_radiation')} W/m² | Wind {cur.get('wind_speed_10m')} km/h")
    except Exception:
        print("  • Wetter Neuötting : Offline-Schutzraum aktiv (kein Außennetz) -> Richtwert Dezember: ~2.0 °C (ΔT = 32 °C)")
    try:
        inn = json.loads(urllib.request.urlopen(INN_URL, timeout=4.0).read().decode())
        print(f"  • Inn-Pegel Neuötting: {inn.get('value')} cm (Stand: {inn.get('timestamp', 'aktuell')[:16]})")
    except Exception:
        print("  • Inn-Pegel Neuötting: Offline / HND Bayern Referenz aktiv (Normalwasserstand)")

if __name__ == "__main__":
    fetch_neuoetting_live()
