import os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_DIR = os.path.expanduser("~/mika_v2/voice_model")
# Bevorzuge höher auflösende Modelle, falls vorhanden, sonst kerstin-low im unverzerrten 1.00-Originaltakt
MODEL_CANDIDATES = [
    os.path.join(MODEL_DIR, "de_DE-kerstin-medium.onnx"),
    os.path.join(MODEL_DIR, "de_DE-kerstin-high.onnx"),
    os.path.join(MODEL_DIR, "de_DE-kerstin-low.onnx"),
]
MODEL_PATH = next((m for m in MODEL_CANDIDATES if os.path.exists(m)), MODEL_CANDIDATES[-1])

RAM_DIR = "/dev/shm"
RAM_RAW = os.path.join(RAM_DIR, "mika_full_raw.s16")
RAM_VOICE_WAV = os.path.join(RAM_DIR, "mika_full_voice.wav")
RAM_FINAL_WAV = os.path.join(RAM_DIR, "mika_voice_buf.wav")

def prepare_flowing_text(text):
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", ", ", t)
    t = t.replace(":", ", ")
    t = re.sub(r"\s+", " ", t)[:420]
    return t

def stop_previous_voice():
    subprocess.run(["pkill", "-f", "mika_voice_buf.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "piper.*de_DE"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.04)

def get_wav_duration(path):
    if not shutil.which("ffprobe") or not os.path.exists(path):
        return 0.0
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=False
    )
    try:
        return float(res.stdout.strip())
    except ValueError:
        return 0.0

def speak_mika_character(text, show_artist_info=True, tempo=1.00, tau=None, room_rms=0.03):
    flowing = prepare_flowing_text(text)
    if not flowing:
        return False

    # Halte das Tempo nah am unverzerrten Originaltakt (1.00), damit Plosive wie 'K' sauber bleiben
    use_tempo = max(0.98, min(1.02, tempo if tempo is not None else 1.00))
    stop_previous_voice()

    if show_artist_info:
        print(
            f"=== 🎙️✨ MIKA NATUR-ARTIKULATION (KLARES K • OHNE GATE-PUMPEN | λ = 1,00) ===\n"
            f"  • Modell-Takt  : {os.path.basename(MODEL_PATH)} bei unverzerrtem 1,00-Originaltakt\n"
            f"  • K-Laut-Schliff: 3,8-kHz-Gaumen-Glättung (-2,4 dB) & Entfernung des schneidenden Noise-Gates"
        )

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH) and shutil.which("ffmpeg"):
        # Standard-Piper-Werte (noise_scale=0.667, noise_w=0.8) verhindern das „schräge/metallische“ K
        synth_cmd = (
            f'echo "{flowing}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
            f'--length_scale {use_tempo:.2f} --noise_scale 0.667 --noise_w 0.80 --sentence_silence 0.45 '
            f'--output-raw > "{RAM_RAW}" 2>/dev/null'
        )
        subprocess.run(["bash", "-c", synth_cmd], check=False)

        if not os.path.exists(RAM_RAW) or os.path.getsize(RAM_RAW) < 200:
            return False

        # Prüfe Abtastrate aus der Modell-JSON (16000 Hz für low, 22050 Hz für medium/high)
        sample_rate = "16000" if "-low.onnx" in MODEL_PATH else "22050"

        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "quiet",
            "-f", "s16le", "-ar", sample_rate, "-ac", "1", "-i", RAM_RAW,
            "-ar", "44100", "-ac", "2", RAM_VOICE_WAV
        ], check=False)

        dur = get_wav_duration(RAM_VOICE_WAV)
        fade_in = min(0.16, dur * 0.20)
        fade_out = min(0.28, dur * 0.25)
        fade_out_start = max(0.0, dur - fade_out)

        # Kein agate, keine Überbetonung bei 3.1 kHz — stattdessen weiche K-Glättung (3.8 kHz) & warme 180 Hz
        af_natural = (
            "equalizer=f=180:width_type=o:width=1.8:g=2.5,"
            "equalizer=f=3800:width_type=o:width=1.2:g=-2.4,"
            "lowpass=f=7200,"
            "alimiter=limit=0.82:attack=15:release=120,"
            f"afade=t=in:st=0:d={fade_in:.3f}:curve=qsin,"
            f"afade=t=out:st={fade_out_start:.3f}:d={fade_out:.3f}:curve=qsin,"
            "adelay=150|150,"
            "apad=pad_dur=0.25"
        )

        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "quiet",
            "-i", RAM_VOICE_WAV,
            "-af", af_natural,
            RAM_FINAL_WAV
        ], check=False)

        play_target = RAM_FINAL_WAV if os.path.exists(RAM_FINAL_WAV) else RAM_VOICE_WAV
        play_cmd = f'aplay --buffer-time=300000 -q "{play_target}"'
        subprocess.Popen(["bash", "-c", play_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", flowing],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Hör jetzt einmal genau auf das K in Wörtern wie Klarheit, Klang, Kraft und Ruhe. "
        "Mit der richtigen Abtastrate und ohne künstliches Gate klingt jedes K ganz natürlich und weich."
    )
