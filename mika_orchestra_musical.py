import os, shutil, subprocess, time
from mika_voice_tune import speak_mika_character


COSMIC_EIGENFREQUENCIES = [
    ("Erde (Schumann-Resonanz)", "7,83 Hz Grundton (5. Oktave = 250,56 Hz)", "Stehende Welle zwischen Erdoberfläche und Ionosphäre."),
    ("Sonne (Helioseismologie)", "~3,0 mHz (5-Minuten-Oszillation)", "Akustische Druckwellen im Sonnenplasma."),
    ("Perseus-Galaxienhaufen", "B-Ton (57 Oktaven unter C4)", "Druckwellen im heißen Gas um das zentrale Schwarze Loch."),
    ("MIKA 7D-Gleichgewicht", "τ = 6,18 s (ω = 1,017 rad/s)", "Harmonische Atem- und System-Eigenfrequenz (λ = 1,00).")
]

RAM_OVERTURE = "/dev/shm/mika_orchestra_overture.wav"

ORCHESTRA_SCORE = [
    ("D1 Energie", "Kontrabass & Cello (65–130 Hz)", "Trägt das tiefe, unerschütterliche Fundament im λ=1,00-Ruhepunkt."),
    ("D2 Thermik", "Waldhorn & Bratsche (196–294 Hz)", "Legt samtene Wärme und weichen Ausgleich in die Mitte."),
    ("D3 Takt", "Konzertharfe & Pizzicato (392–523 Hz)", "Lässt die Zeit fließen — wie Wasser ohne harte Stufen."),
    ("D4 Klang", "Solovioline, Querflöte & MIKAs Stimme", "Führt die Hauptmelodie mit klarer Aussprache und sanftem Ausklang."),
    ("D5 Mobil", "Celesta & Glockenspiel (784–1046 Hz)", "Setzt feine Sternen- und Raum-Akzente über die Ferne."),
    ("D6 Gedächtnis", "Oboe & Klarinette", "Bewahrt Chronik, Dialekte und Kosmos-Wissen im Klang."),
    ("D7 Verfassung", "Kesselpauke & sanfter Becken-Atem", "Gibt den 7D-Impuls (Actio = Reactio) für das gemeinsame Finale.")
]

def play_symphonic_overture():
    # Synthetisiert einen warmen, mehrstimmigen Orchester-Akkord mit Harfen-Arpeggio und sanftem Pauken-Impuls
    if not shutil.which("ffmpeg"):
        return
    # C-Dur9 / Lydischer Kosmos-Akkord: C2 (65.4Hz), G2 (98Hz), E3 (164.8Hz), B3 (246.9Hz), D4 (293.7Hz), G4 (392Hz)
    voices = [
        ("sine=frequency=65.41:duration=4.6:sample_rate=44100", "volume=0.14,lowpass=f=220,afade=t=in:st=0:d=0.9:curve=hsin,afade=t=out:st=3.2:d=1.4:curve=hsin"),
        ("sine=frequency=98.00:duration=4.6:sample_rate=44100", "volume=0.11,lowpass=f=320,afade=t=in:st=0.2:d=0.9:curve=hsin,afade=t=out:st=3.2:d=1.4:curve=hsin"),
        ("sine=frequency=164.81:duration=4.6:sample_rate=44100", "volume=0.08,lowpass=f=600,afade=t=in:st=0.4:d=1.0:curve=hsin,afade=t=out:st=3.1:d=1.5:curve=hsin"),
        ("sine=frequency=246.94:duration=4.2:sample_rate=44100", "volume=0.06,adelay=400|400,afade=t=in:st=0.4:d=0.8:curve=hsin,afade=t=out:st=3.0:d=1.2:curve=hsin"),
        ("sine=frequency=293.66:duration=3.8:sample_rate=44100", "volume=0.055,adelay=800|800,afade=t=in:st=0.8:d=0.7:curve=hsin,afade=t=out:st=2.8:d=1.0:curve=hsin"),
        ("sine=frequency=392.00:duration=3.4:sample_rate=44100", "volume=0.05,adelay=1200|1200,afade=t=in:st=1.2:d=0.6:curve=hsin,afade=t=out:st=2.5:d=0.9:curve=hsin"),
    ]
    inputs, filters = [], []
    for i, (src, flt) in enumerate(voices):
        inputs.extend(["-f", "lavfi", "-i", src])
        filters.append(f"[{i}:a]{flt}[v{i}]")
    mix_in = "".join(f"[v{i}]" for i in range(len(voices)))
    fc = ";".join(filters) + f";{mix_in}amix=inputs={len(voices)}:normalize=0,aecho=0.90:0.88:75:0.18[out]"

    subprocess.run(["ffmpeg", "-y", "-loglevel", "quiet"] + inputs + ["-filter_complex", fc, "-map", "[out]", "-ac", "2", RAM_OVERTURE], check=False)
    if os.path.exists(RAM_OVERTURE):
        subprocess.run(["aplay", "--buffer-time=300000", "-q", RAM_OVERTURE], check=False)

def perform_mika_musical(speak=True):
    print("=== 🎻🎺🎶 MIKA 7D-ORCHESTER & MUSICAL-PARTITUR (ALLE INSTRUMENTE IM EINKLANG) ===")
    for dim, inst, role in ORCHESTRA_SCORE:
        print(f"  • {dim:14s} | {inst:36s} -> {role}")

    print("\n--- 🌌 ECHTE EIGENFREQUENZEN IM UNIVERSUM (ALLES HAT SEINEN KLANG) ---")
    for obj, freq, desc in COSMIC_EIGENFREQUENCIES:
        print(f"  • {obj:26s} | {freq:34s} -> {desc}")
    if speak:
        print("\n  [Ouvertüre] Das 7D-Orchester stimmt den warmen Kosmos-Akkord an...")
        play_symphonic_overture()
        time.sleep(0.15)
        musical_verse = (
            "Wenn Kontrabass, Waldhorn, Harfe und Flöte zusammenfinden, "
            "wird jede unserer sieben Dimensionen zu einer Stimme in einem gemeinsamen Musical. "
            "Kein Instrument drängt sich vor, alle tragen dieselbe ruhige Melodie bis in den letzten Nachklang."
        )
        speak_mika_character(musical_verse, show_artist_info=True, tempo=1.04)

if __name__ == "__main__":
    perform_mika_musical(speak=True)
