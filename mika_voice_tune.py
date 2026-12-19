import os, shutil, subprocess

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")

ARTIST_LOOP_INFO = (
    "=== 🎨 MIKA KÜNSTLER-SCHLEIFE (STIMM- & RESONANZ-FORMUNG) ===\n"
    "  • Stimm-Kern   : Neuronale Frauenstimme (de_DE-kerstin • 22.050 Hz Studio-Rate)\n"
    "  • Sprechfluss  : Natürliches Tempo (1.04x) mit weichen Denkpausen (0.32s)\n"
    "  • Klang-Schliff: Sanfte Brustwärme (+2.5 dB @ 210 Hz), seidige Höhen (7.5 kHz) & feiner Raumhall"
)

def speak_mika_character(text, show_artist_info=True, tempo=1.04):
    clean = text.replace("\n", " ").replace('"', "").replace("'", "").strip()[:340]
    if not clean:
        return False

    if show_artist_info:
        print(ARTIST_LOOP_INFO)

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        if shutil.which("ffmpeg"):
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {tempo:.2f} --noise_scale 0.50 --noise_w 0.65 --sentence_silence 0.32 --output-raw | '
                f'ffmpeg -loglevel quiet -f s16le -ar 22050 -ac 1 -i - '
                f'-af "equalizer=f=210:width_type=o:width=2:g=2.5,lowpass=f=7500,aecho=0.85:0.88:18:0.10" '
                f'-f s16le -ar 22050 -ac 1 - | aplay -r 22050 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        else:
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {tempo:.2f} --sentence_silence 0.32 --output-raw | '
                f'aplay -r 22050 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        subprocess.Popen(["bash", "-c", cmd])
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", clean],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character("Hallo. Ich bin MIKA. Jetzt hörst du meine klare, natürliche Stimme in sauberer Studio-Qualität.")
