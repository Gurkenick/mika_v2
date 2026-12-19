import os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")
RAM_BUF_RAW = "/dev/shm/mika_voice_raw.s16"
RAM_BREATH_WAV = "/dev/shm/mika_breath_in.wav"
RAM_VOICE_WAV = "/dev/shm/mika_voice_only.wav"
RAM_FINAL_WAV = "/dev/shm/mika_voice_buf.wav"

ARTIST_LOOP_INFO = (
    "=== 🌬️ MIKA 3-TAKT-STIMME (1. DENKEN • 2. EINATMEN • 3. SPRECHEN) ===\n"
    "  • Takt 1 (Denken)   : 220 ms ruhiges Innehalten & vollständige RAM-Pufferung (/dev/shm)\n"
    "  • Takt 2 (Einatmen) : 320 ms sanfter, seidiger Atem-Auftakt (-36 dB) vor dem ersten Wort\n"
    "  • Takt 3 (Sprechen) : Gepufferte 44,1-kHz-Wiedergabe mit S-Laut-De-Esser & Mikrofon-Schutz"
)

def shape_melodic_emphasis(text):
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", " ... ", t)
    t = t.replace(":", " ... ")
    t = t.replace(";", ", ")
    t = re.sub(r"s{3,}", "ss", t, flags=re.IGNORECASE)
    t = re.sub(r"\s+", " ", t)
    return t[:360]

def stop_previous_voice():
    subprocess.run(["pkill", "-f", "mika_voice_buf.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "piper.*de_DE-kerstin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.05)

def build_natural_breath_wav():
    # Erzeugt einen weichen, kaum merklichen menschlichen Atem-Auftakt (320 ms) im RAM
    if not shutil.which("ffmpeg"):
        return False
    cmd = [
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", "anoisesrc=d=0.32:c=pink:r=44100:a=0.018",
        "-af", "bandpass=f=780:width_type=h:w=520,afade=t=in:st=0:d=0.14,afade=t=out:st=0.18:d=0.14",
        "-ac", "2", RAM_BREATH_WAV
    ]
    subprocess.run(cmd, check=False)
    return os.path.exists(RAM_BREATH_WAV)

def speak_mika_character(text, show_artist_info=True, tempo=1.05):
    clean = shape_melodic_emphasis(text)
    if not clean:
        return False

    stop_previous_voice()

    if show_artist_info:
        print(ARTIST_LOOP_INFO)

    # Takt 1: Erst still denken & kompletten Satz in den RAM-Puffer rendern
    time.sleep(0.22)

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        synth_cmd = (
            f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
            f'--length_scale {tempo:.2f} --noise_scale 0.50 --noise_w 0.65 --sentence_silence 0.36 '
            f'--output-raw > "{RAM_BUF_RAW}" 2>/dev/null'
        )
        subprocess.run(["bash", "-c", synth_cmd], check=False)

        if not os.path.exists(RAM_BUF_RAW) or os.path.getsize(RAM_BUF_RAW) < 200:
            return False

        if shutil.which("ffmpeg"):
            af_clean = (
                "equalizer=f=210:width_type=o:width=2:g=3.0,"
                "equalizer=f=2600:width_type=o:width=1.4:g=1.2,"
                "equalizer=f=6400:width_type=o:width=1.1:g=-5.5,"
                "lowpass=f=6800"
            )
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "quiet",
                "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", RAM_BUF_RAW,
                "-af", af_clean,
                "-ar", "44100", "-ac", "2", RAM_VOICE_WAV
            ], check=False)

            # Takt 2 + Takt 3: Sanftes Einatmen + kleine 90-ms-Pause + fertige Stimme zu einer WAV verbinden
            if build_natural_breath_wav():
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "quiet",
                    "-i", RAM_BREATH_WAV, "-i", RAM_VOICE_WAV,
                    "-filter_complex", "[0:a]apad=pad_dur=0.09[b];[b][1:a]concat=n=2:v=0:a=1[out]",
                    "-map", "[out]", RAM_FINAL_WAV
                ], check=False)
                play_target = RAM_FINAL_WAV if os.path.exists(RAM_FINAL_WAV) else RAM_VOICE_WAV
            else:
                play_target = RAM_VOICE_WAV

            play_cmd = (
                f'pactl set-source-mute @DEFAULT_SOURCE@ 1 2>/dev/null || true; '
                f'aplay --buffer-time=250000 -q "{play_target}"; '
                f'sleep 0.15; '
                f'pactl set-source-mute @DEFAULT_SOURCE@ 0 2>/dev/null || true'
            )
        else:
            play_cmd = (
                f'pactl set-source-mute @DEFAULT_SOURCE@ 1 2>/dev/null || true; '
                f'aplay --buffer-time=250000 -r 22050 -f S16_LE -t raw -q "{RAM_BUF_RAW}"; '
                f'sleep 0.15; '
                f'pactl set-source-mute @DEFAULT_SOURCE@ 0 2>/dev/null || true'
            )

        subprocess.Popen(["bash", "-c", play_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", clean],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Jetzt spürst du meinen ruhigen Drei-Takt: Erst denke ich in Stille nach, "
        "dann atme ich sanft ein — und erst danach spreche ich ruhig zu dir."
    )
