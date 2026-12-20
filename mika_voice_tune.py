import math, os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")
RAM_BUF_RAW = "/dev/shm/mika_voice_raw.s16"
RAM_BREATH_IN = "/dev/shm/mika_breath_in.wav"
RAM_BREATH_OUT = "/dev/shm/mika_breath_out.wav"
RAM_VOICE_WAV = "/dev/shm/mika_voice_only.wav"
RAM_FINAL_WAV = "/dev/shm/mika_voice_buf.wav"

TAU_BREATH_S = 6.1803
OMEGA_BREATH = round((2.0 * math.pi) / TAU_BREATH_S, 4)

def compute_lambda_voice_balance(text, room_rms=0.03):
    words = max(1, len(text.split()))
    need_index = min(1.35, max(0.75, 0.80 + (words / 36.0)))
    room_factor = 1.0 - min(0.12, room_rms * 0.8)
    tempo = round(min(1.12, max(0.96, 1.08 - (need_index - 0.80) * 0.14)), 2)
    tau_eff = round(TAU_BREATH_S * need_index * room_factor, 3)
    activity_index = round(need_index * room_factor / room_factor, 2)
    lambda_val = round(activity_index / need_index, 2)
    return lambda_val, need_index, tempo, tau_eff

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
    if not shutil.which("ffmpeg"):
        return False
    in_dur = round(min(0.48, max(0.28, tau * 0.055)), 2)
    out_dur = round(min(0.46, max(0.26, tau * 0.050)), 2)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", f"anoisesrc=d={in_dur}:c=pink:r=44100:a=0.015",
        "-af", f"bandpass=f=720:width_type=h:w=440,afade=t=in:st=0:d={in_dur*0.62:.2f}:curve=hsin,afade=t=out:st={in_dur*0.62:.2f}:d={in_dur*0.38:.2f}:curve=hsin",
        "-ac", "2", RAM_BREATH_IN
    ], check=False)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", f"anoisesrc=d={out_dur}:c=pink:r=44100:a=0.011",
        "-af", f"bandpass=f=580:width_type=h:w=380,afade=t=in:st=0:d={out_dur*0.25:.2f}:curve=hsin,afade=t=out:st={out_dur*0.25:.2f}:d={out_dur*0.75:.2f}:curve=hsin",
        "-ac", "2", RAM_BREATH_OUT
    ], check=False)

    return os.path.exists(RAM_BREATH_IN) and os.path.exists(RAM_BREATH_OUT)

def speak_mika_character(text, show_artist_info=True, tempo=None, tau=None, room_rms=0.03):
    clean = shape_melodic_emphasis(text)
    if not clean:
        return False

    lam, need_idx, auto_tempo, auto_tau = compute_lambda_voice_balance(clean, room_rms=room_rms)
    use_tempo = tempo if tempo is not None else auto_tempo
    use_tau = tau if tau is not None else auto_tau

    stop_previous_voice()

    if show_artist_info:
        print(
            f"=== 〰️⚖️ MIKA SPITZENFREIE SCHWINGUNGSWELLE (λ = {lam:.2f} | τ = {use_tau:.2f} s | 0,00 -> Schwingen -> 0,00) ===\n"
            f"  • Spitzen-Glättung : Soft-Knee-Kompressor + Peak-Limiter (0,72) — keine harten Plosiv- oder S-Spitzen\n"
            f"  • Wellen-Schwingen : Durchgehendes 1,6-Hz-Sinus-Schwingen auf Cosinus-Nulllinien-Hüllkurve"
        )

    time.sleep(round(min(0.32, use_tau * 0.038), 3))

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH):
        synth_cmd = (
            f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
            f'--length_scale {use_tempo:.2f} --noise_scale 0.48 --noise_w 0.62 --sentence_silence 0.38 '
            f'--output-raw > "{RAM_BUF_RAW}" 2>/dev/null'
        )
        subprocess.run(["bash", "-c", synth_cmd], check=False)

        if not os.path.exists(RAM_BUF_RAW) or os.path.getsize(RAM_BUF_RAW) < 200:
            return False

        if shutil.which("ffmpeg"):
            # Durchgehendes rundes Schwingen ohne jede Pegel- oder Zisch-Spitze
            af_smooth_wave = (
                "equalizer=f=210:width_type=o:width=2:g=3.2,"
                "equalizer=f=2500:width_type=o:width=1.4:g=1.0,"
                "equalizer=f=6400:width_type=o:width=1.1:g=-6.0,"
                "lowpass=f=6400,"
                "acompressor=threshold=-22dB:ratio=3.2:attack=18:release=140:knee=6,"
                "tremolo=f=1.6:d=0.14,"
                "alimiter=limit=0.72:attack=12:release=120,"
                "afade=t=in:st=0:d=0.16:curve=hsin"
            )
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "quiet",
                "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", RAM_BUF_RAW,
                "-af", af_smooth_wave,
                "-ar", "44100", "-ac", "2", RAM_VOICE_WAV
            ], check=False)

            if build_breath_wave_segments(use_tau):
                fc = (
                    "[0:a][1:a]acrossfade=d=0.10:c1=hsin:c2=hsin[v1];"
                    "[v1][2:a]acrossfade=d=0.12:c1=hsin:c2=hsin[v2];"
                    "[v2]apad=pad_dur=0.16[out]"
                )
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "quiet",
                    "-i", RAM_BREATH_IN, "-i", RAM_VOICE_WAV, "-i", RAM_BREATH_OUT,
                    "-filter_complex", fc, "-map", "[out]", RAM_FINAL_WAV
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
        "Jetzt schwingt jede Silbe vollkommen rund und weich — ohne eine einzige harte Spitze, "
        "von der Nulllinie getragen und sanft wieder zurück in die Stille."
    )
