def predict_runtime_smoothed(cap_wh=15.4, soc_pct=50.0, power_stream_w=None, alpha=0.15):
    if power_stream_w is None:
        # Typischer Verlauf in Watt: ruhiger Grundbetrieb (~1.8 W) mit kurzen Lastspitzen (9.5 W)
        power_stream_w = [1.8, 1.9, 9.5, 8.8, 2.0, 1.8, 1.7, 10.2, 2.1, 1.8]

    rem_wh = cap_wh * (soc_pct / 100.0)
    p_smooth = power_stream_w[0]

    print(f"=== MIKA RESTLAUFZEIT-PROGNOSE & SPITZEN-GLÄTTUNG (Rest: {rem_wh:.2f} Wh / {soc_pct}%) ===\n")
    for tick, p_raw in enumerate(power_stream_w, 1):
        # 1. Exponentielle Glättung kappt kurze Zacken ohne Verzögerung des Trends
        p_smooth = (alpha * p_raw) + ((1.0 - alpha) * p_smooth)

        # 2. Peukert-Spitzenfaktor (misst, wie stark der aktuelle Spike über dem Trend liegt)
        spike_ratio = max(1.0, p_raw / max(0.1, p_smooth))
        peukert_penalty = spike_ratio ** 0.08
        effective_w = p_smooth * peukert_penalty

        # 3. Stabile Vorhersage in Stunden & Minuten
        hours_left = rem_wh / effective_w
        h = int(hours_left)
        m = int((hours_left - h) * 60)
        lam_smooth = round(p_smooth / effective_w, 3)

        tag = "SPITZE GEGLÄTTET" if p_raw > p_smooth * 1.5 else "RUHIG"
        print(f"Takt {tick:02d} | Roh: {p_raw:4.1f} W -> Geglättet: {p_smooth:4.2f} W | Restzeit: {h}h {m:02d}m | λ={lam_smooth} [{tag}]")

if __name__ == "__main__":
    # Beispiel: 4000 mAh Akku bei 3.85 V (= 15.4 Wh) bei 50% Ladung
    predict_runtime_smoothed(cap_wh=15.4, soc_pct=50.0)
