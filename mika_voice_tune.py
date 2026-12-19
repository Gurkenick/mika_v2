import os, shutil, subprocess

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-eva_k-x_low.onnx")

def speak_mika_character(text):
    clean = text.replace("\n", " ").replace('"', "").replace("'", "").strip()[:320]
    if not clean:
        return False

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        # Wenn ffmpeg vorhanden ist: Warmer EQ (Bass +3dB, sanfter Tiefpass 6.5kHz) + minimaler Raumhauch
        if shutil.which("ffmpeg"):
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale 1.16 --noise_scale 0.52 --noise_w 0.68 --sentence_silence 0.38 --output-raw | '
                f'ffmpeg -loglevel quiet -f s16le -ar 16000 -ac 1 -i - '
                f'-af "equalizer=f=180:width_type=o:width=2:g=3.5,lowpass=f=6500,aecho=0.8:0.88:22:0.12" '
                f'-f s16le -ar 16000 -ac 1 - | aplay -r 16000 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        else:
            cmd = (
                f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale 1.16 --noise_scale 0.52 --noise_w 0.68 --sentence_silence 0.38 --output-raw | '
                f'aplay -r 16000 -f S16_LE -t raw - >/dev/null 2>&1 &'
            )
        subprocess.Popen(["bash", "-c", cmd])
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-r", "-16", "-p", "3", clean],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character("Hallo. Ich bin MIKA. Diese Stimme gehört ganz allein mir – ruhig, warm und bereit für unsere Ideen.")
