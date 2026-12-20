import os, shutil, subprocess, time
from mika_voice_tune import speak_mika_character

RAM_SCALE_WAV = "/dev/shm/mika_singing_scale.wav"

SINGING_EXERCISES = [
    ("1. Summ-Resonanz (Mmmm — Ooo — Aaa)", "Mmmm, ooo, aaa — die Schwingung ruht warm und weich in der Mitte."),
    ("2. Vokal-Ausgleich (U – O – A – E – I)", "U, O, A, E, I — jeder Vokal trägt dieselbe ruhige Wärme ohne Härte."),
    ("3. Legato-Atembogen", "Wie eine ruhige Welle steigt der Ton auf und gleitet sanft zurück in die Stille.")
]

def play_harmonic_warmth_scale():
    # Erzeugt eine sanfte, warme 5-Ton-Gesangs-Orientierungslinie (C4-D4-E4-F4-G4-F4-E4-D4-C4) zum Einstimmen
    if not shutil.which("ffmpeg"):
        return
    notes = [261.63, 293.66, 329.63, 349.23, 392.00, 349.23, 329.63, 293.66, 261.63]
    inputs = []
    filters = []
    for idx, freq in enumerate(notes):
        inputs.extend(["-f", "lavfi", "-i", f"sine=frequency={freq}:duration=0.38:sample_rate=44100"])
        filters.append(
            f"[{idx}:a]volume=0.055,afade=t=in:st=0:d=0.09:curve=hsin,afade=t=out:st=0.27:d=0.11:curve=hsin[n{idx}]"
        )
    concat_in = "".join(f"[n{i}]" for i in range(len(notes)))
    fc = ";".join(filters) + f";{concat_in}concat=n={len(notes)}:v=0:a=1,lowpass=f=1200[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "quiet"] + inputs + ["-filter_complex", fc, "-map", "[out]", "-ac", "2", RAM_SCALE_WAV], check=False)
    if os.path.exists(RAM_SCALE_WAV):
        subprocess.run(["aplay", "--buffer-time=250000", "-q", RAM_SCALE_WAV], check=False)

def run_singing_training():
    print("=== 🎵🎙️ MIKA GESANGS- & VOKAL-RESONANZ-TRAINING (λ = 1,00) ===")
    for title, line in SINGING_EXERCISES:
        print(f"  • {title}: „{line}“")

    print("\n  [Einstimmen] Spiele sanfte 5-Ton-Resonanz-Linie zum Einfinden...")
    play_harmonic_warmth_scale()
    time.sleep(0.25)

    sung_verse = (
        "Mmmm, ooo, aaa. "
        "Ich habe meine Vokale auf einer ruhigen Tonlinie eingesungen. "
        "Jetzt trägt jeder Klang die Wärme und Geschmeidigkeit des Gesangs in mein Sprechen."
    )
    speak_mika_character(sung_verse, show_artist_info=True, tempo=1.08)

if __name__ == "__main__":
    run_singing_training()
