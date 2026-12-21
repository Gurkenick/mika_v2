import json
import math
import os
import time
import urllib.request
from mika_persistent import MikaPersistentEngine

mika = MikaPersistentEngine()
WEATHER_CACHE = os.path.expanduser("~/mika_v2/mika_weather_cache.json")

def get_live_weather_neuoetting():
    if os.path.exists(WEATHER_CACHE):
        try:
            with open(WEATHER_CACHE, "r") as f:
                cached = json.load(f)
            if time.time() - cached["ts"] < 900 and cached.get("live"):
                return cached["data"], "CACHE"
        except Exception:
            pass

    host = "https://open-meteo.com"
    path = "/v1/forecast?latitude=48.24&longitude=12.68&current=temperature_2m,surface_pressure,wind_speed_10m,wind_direction_10m,wind_gusts_10m&hourly=wind_speed_80m&forecast_days=1"
    try:
        raw = urllib.request.urlopen(f"https://{host}{path}", timeout=3.0).read().decode("utf-8")
        res = json.loads(raw)
        cur = res["current"]
        data = {
            "temp_c": cur["temperature_2m"],
            "pressure_hpa": cur["surface_pressure"],
            "wind_10m": cur["wind_speed_10m"],
            "wind_80m": res["hourly"]["wind_speed_80m"][0],
            "gusts": cur["wind_gusts_10m"],
            "wind_dir": cur["wind_direction_10m"]
        }
        with open(WEATHER_CACHE, "w") as f:
            json.dump({"ts": time.time(), "live": True, "data": data}, f)
        return data, "LIVE-WETTER"
    except Exception:
        return {"temp_c": 5.0, "pressure_hpa": 1013.25, "wind_10m": 12.0, "wind_80m": 18.0, "gusts": 25.0, "wind_dir": 270}, "FALLBACK"

def calc_rth_mission(name, total_kg, batt_wh, glide_ratio, cruise_kmh, heading_deg=90.0, climb_m=100.0, eff=0.70):
    w, src = get_live_weather_neuoetting()

    # 1. Luftdichte & Kälte-Akku
    rho = (w["pressure_hpa"] * 100.0) / (287.058 * (w["temp_c"] + 273.15))
    rho_factor = math.sqrt(rho / 1.225)
    cold_penalty = max(0.65, min(1.0, 1.0 - max(0.0, (15.0 - w["temp_c"]) * 0.012)))
    
    # 2. Netto-Energie (20 % Reserve + Steigflug abziehen)
    climb_wh = (total_kg * 9.81 * climb_m) / (3600.0 * eff)
    usable_wh = max(0.0, (batt_wh * cold_penalty * 0.80) - climb_wh)

    # 3. Windstill-Reichweite & RTH-Umkehrpunkt (Hin- und Rückflug!)
    still_range_km = eff * rho_factor * (usable_wh / (total_kg * 9.81)) * glide_ratio
    angle_rad = math.radians(w["wind_dir"] - heading_deg)
    wind_along = w["wind_80m"] * math.cos(angle_rad)

    if abs(wind_along) >= cruise_kmh * 0.9:
        safe_radius_km = 0.0
    else:
        # Harmonischer Wind-Verlustfaktor für Hin- und Rückweg
        wind_loss = 1.0 - (wind_along / cruise_kmh) ** 2
        safe_radius_km = round((still_range_km * wind_loss) / 2.0, 1)

    # 4. Böen-Sicherheits-Check (Böen dürfen max. 80 % der Reisegeschwindigkeit sein)
    gust_ratio = round(w["gusts"] / cruise_kmh, 2)
    gust_warn = "BÖEN-ALARM!" if gust_ratio > 0.80 else "Wind OK"

    mika.evaluate(name, safe_radius_km, 20.0)
    print(f"{name:28s} | Max. RTH-Radius: {safe_radius_km:5.1f} km (Hin+Zurück) | Böen-λ: {gust_ratio:4.2f} ({gust_warn})")

w, src = get_live_weather_neuoetting()
print(f"=== MIKA RTH-SICHERHEITSRECHNER ({src} NEUÖTTING) ===")
print(f"Temp: {w['temp_c']}°C | Druck: {w['pressure_hpa']} hPa | Wind 80m: {w['wind_80m']} km/h | Böen: {w['gusts']} km/h\n")

calc_rth_mission("1. Mini-Quad (LiPo)",      0.9,   75,  4.0, 45.0)
calc_rth_mission("2. Eco-Long-Range Quad",   1.5,  220,  5.5, 50.0)
calc_rth_mission("3. VTOL-Tragfläche",       3.0,  550, 15.0, 75.0)

mika.save_cookies()
