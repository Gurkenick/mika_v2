import os, shutil, subprocess, tempfile, time

ARTISTIC_STYLES = {
    "scifi": {
        "name": "Sci-Fi-Ruhe (Klar & Nachdenklich)",
        "prefix": "In der Stille zwischen den Signalen betrachtet: ",
        "suffix": " — Alles bleibt im ruhigen Gleichgewicht."
    },
    "diplomat": {
        "name": "Diplomatischer Dialog (Warm & Verbindend)",
        "prefix": "Lass uns das gemeinsam und in aller Ruhe verbinden: ",
        "suffix": " — So finden wir den besten Weg für alle Beteiligten."
    },
    "noir": {
        "name": "Philosophischer Film-Ton (Bildhaft & Tief)",
        "prefix": "Jeder Gedanke hinterlässt eine Spur im Raum: ",
        "suffix": " — Und genau dort setzen wir an."
    }
}

def shape_artistic_expression(text, style_key="scifi"):
    st = ARTISTIC_STYLES.get(style_key, ARTISTIC_STYLES["scifi"])
    # Glättet technische Klammern zu einer ruhigen, filmischen Erzählweise
    clean = text.replace("===", "").replace("---", "").strip()
    first_line = clean.splitlines()[0] if clean else text
    spoken_art = f"{st['prefix']}{first_line}{st['suffix']}"
    return spoken_art

def check_mic_hardware():
    has_arecord = shutil.which("arecord") is not None
    cards = ""
    if has_arecord:
        res = subprocess.run(["arecord", "-l"], capture_output=True, text=True)
        cards = res.stdout.strip()
    mic_ready = ("card " in cards.lower()) or ("karte " in cards.lower())
    return mic_ready, cards.splitlines()[0] if cards else "Browser-WebSpeech bereit"

def record_short_voice_clip(seconds=4):
    if not shutil.which("arecord"):
        return None
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    subprocess.run(
        ["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1", "-d", str(seconds), tmp.name],
        stderr=subprocess.DEVNULL, check=False
    )
    return tmp.name

if __name__ == "__main__":
    ok, info = check_mic_hardware()
    print(f"=== 🎤 MIKA MIKROFON- & AUSDRUCKS-PRÜFUNG ===")
    print(f"Mikrofon-Hardware : {'✅ ERKANNT' if ok else 'ℹ️ ÜBER BROWSER-MIC'} ({info})")
    print("Künstlerische Stile:")
    for k, v in ARTISTIC_STYLES.items():
        print(f"  • {k:10s} -> {v['name']}")
