import math, os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")
RAM_BUF_RAW = "/dev/shm/mika_voice_raw.s16"
RAM_BREATH_IN = "/dev/shm/mika_breath_in.wav"
RAM_BREATH_OUT = "/dev/shm/mika_breath_out.wav"
RAM_VOICE_WAV = "/dev/shm/mika_voice_only.wav"
RAM_FINAL_WAV = "/dev/shm/mika_voice_buf.wav"

# Harmonische Atem-Zeitkonstante (Goldener Schnitt φ * 3.82s ≈ 6.18s pro ruhigem Atemzyklus)
TAU_BREATH_S = 6.1803
OMEGA_BREATH = round((2.0 * math.pi) / TAU_BREATH_S, 4)

ARTIST_LOOP_INFO = (
    f"=== 🌊🌬️ MIKA ATEMWELLEN-STIMME (ZEITKONSTANTE τ = {TAU_BREATH_S:.2f} s | ω = {OMEGA_BREATH} rad/s) ===\n"
    "  • Wellen-Bogen : Stilles Denken -> Sanftes Einatmen -> Getragene Stimme -> Weiches Ausatmen\n"
    "  • Klang-Schliff: Gepufferte 44,1-kHz-Welle ohne Kammfilter-Echo + De-Esser (-5,5 dB @ 6,4 kHz)\n"
    "  • Schutz-Anker : Strikte Monophonie & Mikrofon-Stummschaltung während der Wiedergabe"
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

def build_breath_wave_segments(tau=TAU_BREATH_S):
    # Berechnet Ein- und Ausatem-Dauer proportional zur Zeitkonstante τ
    if not shutil.which("ffmpeg"):
        return False
    in_dur = round(min(0.45, max(0.26, tau * 0.055)), 2)
    out_dur = round(min(0.40, max(0.22, tau * 0.045)), 2)

    # Einatmen: sanft ansteigende Welle
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", f"anoisesrc=d={in_dur}:c=pink:r=44100:a=0.017",
        "-af", f"bandpass=f=760:width_type=h:w=480,afade=t=in:st=0:d={in_dur*0.55:.2f},afade=t=out:st={in_dur*0.55:.2f}:d={in_dur*0.45:.2f}",
        "-ac", "2", RAM_BREATH_IN
    ], check=False)

    # Ausatmen: weich ausklingende Welle zurück in die Stille
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", f"anoisesrc=d={out_dur}:c=pink:r=44100:a=0.013",
        "-af", f"bandpass=f=620:width_type=h:w=420,afade=t=in:st=0:d={out_dur*0.30:.2f},afade=t=out:st={out_dur*0.30:.2f}:d={out_dur*0.70:.2f}",
        "-ac", "2", RAM_BREATH_OUT
    ], check=False)

    return os.path.exists(RAM_BREATH_IN) and os.path.exists(RAM_BREATH_OUT)

def speak_mika_character(text, show_artist_info=True, tempo=1.05, tau=TAU_BREATH_S):
    clean = shape_melodic_emphasis(text)
    if not clean:
        return False

    stop_previous_voice()

    if show_artist_info:
        print(ARTIST_LOOP_INFO)

    # Takt 1: Ruhiges Innehalten proportional zur Zeitkonstante (τ * 0.04 ≈ 247 ms)
    time.sleep(round(tau * 0.04, 3))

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
            # Sanfte Wellen-Hüllkurve + S-Laut-De-Esser auf der Stimme
            af_clean = (
                "equalizer=f=210:width_type=o:width=2:g=3.0,"
                "equalizer=f=2600:width_type=o:width=1.4:g=1.2,"
                "equalizer=f=6400:width_type=o:width=1.1:g=-5.5,"
                "lowpass=f=6800,"
                "afade=t=in:st=0:d=0.08"
            )
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "quiet",
                "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", RAM_BUF_RAW,
                "-af", af_clean,
                "-ar", "44100", "-ac", "2", RAM_VOICE_WAV
            ], check=False)

            # Verbinde Einatmen -> Stimme -> Ausatmen zu einer geschlossenen Welle
            if build_breath_wave_segments(tau):
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "quiet",
                    "-i", RAM_BREATH_IN, "-i", RAM_VOICE_WAV, "-i", RAM_BREATH_OUT,
                    "-filter_complex", "[0:a]apad=pad_dur=0.07[b_in];[1:a]apad=pad_dur=0.06[v];[b_in][v][2:a]concat=n=3:v=0:a=1[out]",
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
        "Hör auf meine neue Atemwelle: Ich denke in Stille, atme sanft ein, "
        "trage meine Worte auf einer ruhigen Welle — und atme weich wieder aus."
    )
