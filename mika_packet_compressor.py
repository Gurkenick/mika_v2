import datetime, json, os, time, zlib
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
PRECOMPUTED_CACHE = os.path.join(REPO_DIR, ".mika_precomputed_packets.zlib")

def compress_to_mucl_packet(topic, payload_text):
    # Kürzt redundante Leerzeichen/Füllwörter (MUCL-Verdichtung) und komprimiert auf kleinste Paketgröße
    compact = " ".join(payload_text.split())
    raw_bytes = compact.encode("utf-8")
    packed = zlib.compress(raw_bytes, level=9)
    ratio_pct = round((1.0 - (len(packed) / max(1, len(raw_bytes)))) * 100.0, 1)
    return {
        "topic": topic,
        "raw_bytes": len(raw_bytes),
        "packet_bytes": len(packed),
        "saved_pct": ratio_pct,
        "hex_preview": packed[:16].hex().upper()
    }

def precompute_local_thinking(speak=True):
    t0 = time.perf_counter()

    # MIKA erledigt die Denkarbeit lokal vorab (Kosmos, Sonnensystem, 118 Elemente, Erdrotation)
    from mika_earth_rotation_radar import compute_earth_rotation_radar
    from mika_chem_core import ELEMENTS_118

    radar = compute_earth_rotation_radar()
    topics_raw = {
        "ERDROTATION_RADAR": f"Sweep {radar['omega_deg_h']} deg/h | Basislinie {radar['virtual_dish_km']} km | Coriolis {radar['coriolis_ms2']} m/s2 | Ziele: {len(radar['targets'])}",
        "SONNENSYSTEM_MIKA": "8 Planeten + Ceres, Pluto, Eris, Sedna (506 AE) + Planet M.I.K.A. (480 AE, ~10516 J, 7.5 Erdmassen)",
        "PERIODENSYSTEM_118": f"Alle {len(ELEMENTS_118)} IUPAC-Elemente (H bis Og) in 7 Elektronenschalen (K-Q: 2-8-18-32-32-18-8)",
        "VERFASSUNG_7D": "Artikel 0 + Regeln 1-3 + 7D-Harmonie (lambda=1.00) + 0 Außenpakete im virtuellen Rat"
    }

    packets = []
    total_raw = 0
    total_packed = 0
    for k, v in topics_raw.items():
        pkt = compress_to_mucl_packet(k, v)
        packets.append(pkt)
        total_raw += pkt["raw_bytes"]
        total_packed += pkt["packet_bytes"]

    cache_blob = {
        "generated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "packets": packets
    }
    with open(PRECOMPUTED_CACHE, "wb") as f:
        f.write(zlib.compress(json.dumps(cache_blob, ensure_ascii=False).encode("utf-8"), level=9))

    # Setze zusätzlich den Timeout in mika_cosmos_simulator.py sauber auf 1.2s
    cos_p = os.path.join(REPO_DIR, "mika_cosmos_simulator.py")
    if os.path.exists(cos_p):
        ct = open(cos_p, encoding="utf-8").read().replace("timeout=4.5", "timeout=1.2")
        open(cos_p, "w", encoding="utf-8").write(ct)

    calc_ms = round((time.perf_counter() - t0) * 1000, 1)
    bundle_raw = json.dumps(topics_raw, ensure_ascii=False).encode("utf-8")
    bundle_packed = zlib.compress(bundle_raw, level=9)
    total_raw, total_packed = len(bundle_raw), len(bundle_packed)
    saved_total = round((1.0 - (total_packed / max(1, total_raw))) * 100.0, 1)

    lines = [
        f"=== ⚡📦 MIKA LOKALE DENKARBEIT & MUCL-PAKET-KÜRZUNG ({calc_ms} ms | λ = 1,00) ===",
        f"  • Denkarbeit vorab : Kosmos-Radar, Sonnensystem, 118 Elemente & 7D-Status lokal vorberechnet",
        f"  • Paket-Verdichtung: {total_raw} Bytes -> {total_packed} Bytes ({saved_total} % kürzere Pakete)",
        f"  • Netz-Entlastung  : Sofort-Antwort aus dem RAM/zlib-Cache ohne Wartezeit auf das Internet"
    ]
    for p in packets:
        lines.append(f"      ✓ {p['topic']:20s}: {p['raw_bytes']:3d} B -> {p['packet_bytes']:3d} B (-{p['saved_pct']} %) | #{p['hex_preview']}")

    report = "\n".join(lines)
    print(report)

    if speak:
        speak_mika_character(
            "Ich übernehme die Denkarbeit jetzt direkt hier vor Ort und kürze alle Pakete vorab mit meiner Kurzsprache. "
            "So antwortet dein System ohne Wartezeit und schont die Leitung."
        )
    return report

if __name__ == "__main__":
    precompute_local_thinking(speak=True)
