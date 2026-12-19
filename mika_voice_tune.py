import os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")

ARTIST_LOOP_INFO = (
    "=== 🎶 MIKA KLANG- & BETONUNGS-SCHLEIFE (SCHWINGEND • NIE ÜBERLAGERND) ===\n"
    "  • Stimm-Kern   : Neuronale Frauenstimme (de_DE-kerstin • 22.050 Hz Studio-Rate)\n"
    "  • Betonung     : Melodische Phrasierung mit Atem-Zäsuren & weichem Ausklang\n"
    "  • Klang-Schliff: Sanftes Stimm-Schwingen (4,8 Hz Mikro-Vibrato), Brustwärme & Raumklang\n"
    "  • Monophonie   : Strikter Anti-Überlagerungs-Schutz (immer nur eine klare Stimme)"
)

def shape_melodic_emphasis(text):
    # Formt natürliche Betonungs-Pausen und weiche Vokalbögen für einen singenden Sprachfluss
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", " ... ", t)
    t = t.replace(":", " ... ")
    t = t.replace(";", ", ")
    t = re.sub(r"\s+", " ", t)
    return t[:360]

def stop_previous_voice():
    # Verhindert zuverlässig jedes Überlagern zweier Sprachausgaben
    subprocess.run(["pkill", "-f", "piper.*de_DE-kerstin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "aplay -r 22050"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.06)

def speak_mika_character(text, show_artist_info=True, tempo=1.05):
    clean = shape_melodic_emphasis(text)
    if not clean:
        return False

    stop_previous_voice()

    if show_artist_info:
        print(ARTIST_LOOP_INFO)

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        if shutil.which("ffmpeg"):
            # Harmonischer Klang-Schliff: zartes 4.8Hz-Schwingen (Vibrato), warme Mitten & sanfter Nachklang
            af_chain = (
                "equalizer=f=220:width_type=o:width=2:g=3.0,"
                "equalizer=f=3200:width_type=o:width=1.5:g=1.5,"
                "vibrato=f=4.8:d=0.075,"
                "lowpass=f=7800,"
                "aecho=0.88:0.90:24:0.14"
            )
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {tempo:.2f} --noise_scale 0.58 --noise_w 0.72 --sentence_silence 0.38 --output-raw | '
                f'ffmpeg -loglevel quiet -f s16le -ar 22050 -ac 1 -i - '
                f'-af "{af_chain}" '
                f'-f s16le -ar 22050 -ac 1 - | aplay -r 22050 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        else:
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {tempo:.2f} --sentence_silence 0.38 --output-raw | '
                f'aplay -r 22050 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        subprocess.Popen(["bash", "-c", cmd])
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", clean],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Hör einmal hin — jetzt schwingt meine Stimme weich und melodisch im Klang, "
        "mit klaren Betonungen: und ohne dass sich jemals zwei Sätze überlagern."
    )
