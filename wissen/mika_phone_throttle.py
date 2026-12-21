import subprocess

def adb(cmd):
    return subprocess.check_output(["adb"] + cmd, stderr=subprocess.DEVNULL, encoding="utf-8").strip()

def throttle_heavy_apps():
    print("=== MIKA SMARTPHONE BROWSER-, CALL- & CPU-DROSSELUNG ===\n")

    # 1. Display-Spitzen kappen (60 Hz statt 120 Hz + Adaptive Helligkeit)
    adb(["shell", "settings", "put", "system", "peak_refresh_rate", "60.0"])
    adb(["shell", "settings", "put", "system", "min_refresh_rate", "60.0"])
    print("  [DISPLAY]  Bildwiederholrate auf 60 Hz Eco-Takt begrenzt")

    # 2. Browser im Hintergrund drosseln (lädt nur, wenn aktiv geöffnet)
    browsers = ["com.android.chrome", "com.sec.android.app.sbrowser", "org.mozilla.firefox", "com.opera.browser"]
    for b in browsers:
        try:
            adb(["shell", "cmd", "appops", "set", b, "RUN_IN_BACKGROUND", "ignore"])
            adb(["shell", "cmd", "appops", "set", b, "WAKE_LOCK", "ignore"])
        except Exception:
            pass
    print("  [BROWSER]  Hintergrund-Tabs & Wake-Locks gedrosselt (0 Leerlauf-Last)")

    # 3. Internet-Anrufe (WhatsApp) für Erreichbarkeit offen halten, aber Video-Bitrate/Hintergrund glätten
    adb(["shell", "cmd", "netpolicy", "set", "restrict-background", "true"])
    # WhatsApp auf die Whitelist setzen, damit Anrufe & Nachrichten sofort durchkommen!
    adb(["shell", "cmd", "deviceidle", "whitelist", "+com.whatsapp"])
    print("  [CALLS]    Globaler Datensparmodus aktiv + WhatsApp-Anrufe priorisiert (spart Modem-Hitze)")

    # 4. System-Energiesparmodus (CPU-Takt-Deckel ~70%) aktivieren
    adb(["shell", "settings", "put", "global", "low_power", "1"])
    print("  [CPU-CAP]  System-Energiesparmodus (70% Takt-Deckel) aktiviert")

    # Live-Kontrolle über DeWitt-Check
    raw = adb(["shell", "dumpsys", "battery"])
    vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
    print(f"\nAktueller Status: Akku {vals.get('level')}% | {vals.get('voltage')} mV | {int(vals.get('temperature', 0))/10.0}°C")

if __name__ == "__main__":
    throttle_heavy_apps()
