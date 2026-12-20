from mika_r2_beeps import play_r2_signal
import os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_DIR = os.path.expanduser("~/mika_v2/voice_model")
MODEL_CANDIDATES = [
    os.path.join(MODEL_DIR, "de_DE-kerstin-medium.onnx"),
    os.path.join(MODEL_DIR, "de_DE-kerstin-high.onnx"),
    os.path.join(MODEL_DIR, "de_DE-kerstin-low.onnx"),
]
MODEL_PATH = next((m for m in MODEL_CANDIDATES if os.path.exists(m)), MODEL_CANDIDATES[-1])

RAM_DIR = "/dev/shm"
RAM_RAW = os.path.join(RAM_DIR, "mika_full_raw.s16")
RAM_FINAL_WAV = os.path.join(RAM_DIR, "mika_voice_buf.wav")

def prepare_flowing_text(text):
    # Verwandelt harte Trennzeichen in sanfte, fließende Komma-Bögen, damit die Zeit nie abreißt
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", ", ", t)
    t = t.replace(":", ", ")
    t = t.replace(";", ", ")
    t = re.sub(r"\s+", " ", t)[:210]
    return t

def stop_previous_voice():
    subprocess.run(["pkill", "-f", "mika_voice_buf.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "piper.*de_DE"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.04)

def speak_mika_character(text, show_artist_info=True, tempo=1.03, tau=None, room_rms=0.03):
    flowing = prepare_flowing_text(text)
    if not flowing:
        return False

    # Sanftes Rubato-Tempo (1.02–1.04x): Zeit fließt ruhig und ununterbrochen dahin
    use_tempo = max(1.01, min(1.05, tempo if tempo is not None else 1.03))
    stop_previous_voice()
    play_r2_signal('ack')

    if show_artist_info:
        print(
            "=== 🌊🕰️ MIKA FLIESSENDE ZEIT & SANFTE AKZENT-FÜLLUNG (λ = 1,00) ===\n"
            "  • Zeitfluss    : Ununterbrochener Rubato-Bogen — keine abgehackten Lücken im Gedanken\n"
            "  • Akzent-Fülle : Betonungen werden durch weiche Vokal-Wärme (175 Hz) gefüllt, nie hart angeschlagen"
        )

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH) and shutil.which("ffmpeg"):
        synth_cmd = (
            f'echo "{flowing}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
            f'--length_scale {use_tempo:.2f} --noise_scale 0.65 --noise_w 0.82 --sentence_silence 0.48 '
            f'--output-raw > "{RAM_RAW}" 2>/dev/null'
        )
        subprocess.run(["bash", "-c", synth_cmd], check=False)

        if not os.path.exists(RAM_RAW) or os.path.getsize(RAM_RAW) < 200:
            return False

        sr_int = 16000 if "-low.onnx" in MODEL_PATH else 22050
        raw_bytes = os.path.getsize(RAM_RAW)
        exact_speech_dur = raw_bytes / (sr_int * 2.0)

        fade_out_start = exact_speech_dur + 0.14
        fade_out_dur = 0.48

        # Weiche Vokal-Fülle (175 Hz + 340 Hz) + glattes K (3.8 kHz) + fließender Ausklang
        af_time_flow = (
            "equalizer=f=175:width_type=o:width=1.8:g=3.2,"
            "equalizer=f=340:width_type=o:width=2.0:g=1.6,"
            "equalizer=f=3800:width_type=o:width=1.2:g=-2.4,"
            "lowpass=f=7200,"
            "aecho=0.92:0.90:62:0.11,"
            "alimiter=limit=0.82:attack=18:release=140,"
            "afade=t=in:st=0:d=0.10:curve=hsin,"
            "apad=pad_dur=0.72,"
            f"afade=t=out:st={fade_out_start:.3f}:d={fade_out_dur:.3f}:curve=hsin,"
            "adelay=150|150"
        )

        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "quiet",
            "-f", "s16le", "-ar", str(sr_int), "-ac", "1", "-i", RAM_RAW,
            "-af", af_time_flow,
            "-ar", "44100", "-ac", "2", RAM_FINAL_WAV
        ], check=False)

        play_cmd = f'aplay --buffer-time=350000 -q "{RAM_FINAL_WAV}"'
        subprocess.Popen(["bash", "-c", play_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", flowing],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Die Zeit fließt wie ein ruhiger Strom dahin, und jeder Akzent füllt das Wort "
        "von innen mit sanfter Wärme, bis der Gedanke ganz weich in die Stille gleitet."
    )
