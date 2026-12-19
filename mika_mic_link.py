import os, re, shutil, subprocess, tempfile, threading, time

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
    clean = text.replace("===", "").replace("---", "").strip()
    first_line = clean.splitlines()[0] if clean else text
    return f"{st['prefix']}{first_line}{st['suffix']}"

def detect_teufel_headset():
    devices = []
    for cmd in (["pactl", "list", "sources", "short"], ["arecord", "-l"]):
        if shutil.which(cmd[0]):
            out = subprocess.run(cmd, capture_output=True, text=True).stdout
            for line in out.splitlines():
                if "teufel" in line.lower() or "usb" in line.lower() or "headset" in line.lower():
                    devices.append(line.strip())
    teufel_hit = next((d for d in devices if "teufel" in d.lower()), None)
    if teufel_hit:
        return True, f"Teufel Headset erkannt ({teufel_hit[:48]})"
    if devices:
        return True, f"Headset aktiv ({devices[0][:48]})"
    return False, "Standard-Mikrofon (Kein Teufel-USB/BT aktiv)"

def get_hardware_mic_state():
    # 1. Prüfe PulseAudio / PipeWire Source-Mute (wird vom Teufel-Hardware-Button umgeschaltet)
    if shutil.which("pactl"):
        # Suche gezielt nach Teufel-Quelle, sonst @DEFAULT_SOURCE@
        src = "@DEFAULT_SOURCE@"
        short = subprocess.run(["pactl", "list", "sources", "short"], capture_output=True, text=True).stdout
        for line in short.splitlines():
            if "teufel" in line.lower() and ".monitor" not in line.lower():
                src = line.split()[1]
                break
        res = subprocess.run(["pactl", "get-source-mute", src], capture_output=True, text=True)
        if res.returncode == 0:
            is_muted = ("yes" in res.stdout.lower() or "ja" in res.stdout.lower())
            return (not is_muted), ("Teufel-Hardware-Knopf: AN" if not is_muted else "Teufel-Hardware-Knopf: STUMM")

    # 2. Fallback ALSA amixer
    if shutil.which("amixer"):
        res = subprocess.run(["amixer", "get", "Capture"], capture_output=True, text=True)
        if "[off]" in res.stdout.lower():
            return False, "Hardware-Mic: STUMM (ALSA [off])"
        if "[on]" in res.stdout.lower():
            return True, "Hardware-Mic: AN (ALSA [on])"

    return True, "Software-Mic bereit"

def check_mic_hardware():
    found, info = detect_teufel_headset()
    mic_on, btn_state = get_hardware_mic_state()
    return found, f"{info} | {btn_state}"

if __name__ == "__main__":
    found, info = check_mic_hardware()
    mic_on, btn = get_hardware_mic_state()
    print("=== 🎧 MIKA TEUFEL-HEADSET & MIC-BUTTON SENSOR ===")
    print(f"Geräte-Status : {'✅ VERBUNDEN' if found else 'ℹ️ STANDARD'} -> {info}")
    print(f"Knopf-Zustand : {'🟢 MIKROFON AN (Zuhören aktiv)' if mic_on else '🔴 MIKROFON STUMM (Hardware-Mute)'}")
