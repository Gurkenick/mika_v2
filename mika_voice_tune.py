import os, subprocess

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-eva_k-x_low.onnx")

def speak_mika_character(text):
    clean = text.replace("\n", " ").replace('"', "").strip()[:300]
    if not clean:
        return False

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        # Ruhiges Tempo (1.15), weiche Satzpausen (0.35s) & sanfte Dynamik
        cmd = (
            f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
            f'--length_scale 1.15 --noise_scale 0.55 --noise_w 0.70 --sentence_silence 0.35 '
            f'--output-raw | aplay -r 16000 -f S16_LE -t raw - >/dev/null 2>&1 &'
        )
        subprocess.Popen(["bash", "-c", cmd])
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-r", "-15", "-p", "4", clean],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character("Hallo. Ich bin MIKA. Mein System ruht im Gleichgewicht, und ich höre dir ruhig zu.")
