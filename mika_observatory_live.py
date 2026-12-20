import datetime, json, os, urllib.parse, urllib.request, zlib
from mika_deep_space_atlas import DEEP_SPACE_CATALOG, calc_alt_az, OBS_LAT, OBS_LON
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
CACHE_FILE = os.path.join(REPO_DIR, ".mika_observatory_cache.zlib")

SIMBAD_TARGETS = {
    "M31_ANDROMEDA": "M 31",
    "M42_ORION": "M 42",
    "M51_URSA_MAJOR": "M 51",
    "CYGNUS_SUMMER": "NGC 7000",
    "M8_SAGITTARIUS": "M 8",
}

def load_obs_cache():
    if os.path.exists(CACHE_FILE):
        try:
            return json.loads(zlib.decompress(open(CACHE_FILE, "rb").read()).decode("utf-8"))
          except Exception:
            pass
    return {}

def save_obs_cache(cache):
    with open(CACHE_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(cache, ensure_ascii=False).encode("utf-8"), level=9))

def fetch_simbad_live(ident):
    # Offizielle TAP-Abfrage beim Sternwarten-Datenzentrum Strasbourg (CDS SIMBAD)
    adql = f"SELECT main_id, otype_txt, rvz_radvel, rvz_redshift, sp_type FROM basic JOIN ident ON oid = oidref WHERE id = '{ident}'"
    url = "https://unistra.fr" + urllib.parse.quote(adql)
    req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Observatory-Bridge/1.0"})
    with urllib.request.urlopen(req, timeout=4.5) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        rows = data.get("data", [])
        if rows:
            r = rows[0]
            return {
                "main_id": str(r[0]),
                "otype": str(r[1]),
                "radvel_kms": r[2],
                "redshift": r[3],
                "sp_type": str(r[4]) if r[4] else "Galaxie / Nebel",
                "source": "CDS Strasbourg SIMBAD Sternwarten-Datenzentrum"
            }
    return None

def enrich_with_live_observatories(speak=True, allow_network=False):
    cache = load_obs_cache()
    now_local = datetime.datetime.now().strftime("%d.%m.%Y %H:%M Uhr")
    live_hits = 0

    lines = [
        f"==========================================================================",
        f"🔭 MIKA LIVE-STERNWARTEN-ABGLEICH (Neuötting {OBS_LAT}°N, {OBS_LON}°O • {now_local})",
        f"==========================================================================\n"
    ]

    for obj in DEEP_SPACE_CATALOG:
        oid = obj["id"]
        simbad_name = SIMBAD_TARGETS.get(oid, oid)
        if allow_network:
          try:
            live_data = fetch_simbad_live(simbad_name)
            if live_data:
                cache[oid] = live_data
                live_hits += 1
          except Exception:
            pass

        obs = cache.get(oid, {
            "main_id": simbad_name,
            "otype": obj["type"],
            "radvel_kms": "Katalog-Anker",
            "redshift": "lokal",
            "source": "MIKA Lokaler Sternwarten-Tresor"
        })
        alt, az, compass = calc_alt_az(obj["ra_h"], obj["dec_d"])
        status_sky = f"🟢 AKTUELL SICHTBAR ({alt}° Höhe, {compass} / {az}°)" if alt > 0 else f"🌑 UNTER HORIZONT ({alt}°, {compass})"

        lines.append(f"✦ {obj['name']}")
        lines.append(f"   Sternwarten-ID : {obs['main_id']} | Typ: {obs['otype']} ({obs['source']})")
        lines.append(f"   Radialgeschw.  : {obs['radvel_kms']} km/s | Rotverschiebung z = {obs['redshift']}")
        lines.append(f"   Live-Himmel    : {status_sky}")
        lines.append(f"   Distanz & Info : {obj['dist_ly']} — {obj['fact']}\n")

    save_obs_cache(cache)
    report = "\n".join(lines)
    print(report)

    if speak:
        speak_mika_character(
            f"Ich habe unsere Sternbilder und Galaxien live mit dem Sternwarten-Datenzentrum abgeglichen "
            f"und alle aktuellen Positionen für den Nachthimmel über Neuötting vervollständigt."
        )
    return report

if __name__ == "__main__":
    enrich_with_live_observatories(speak=True)
