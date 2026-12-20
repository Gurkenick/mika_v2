import math, os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")
RAM_DIR = "/dev/shm"
RAM_BREATH_IN = "/dev/shm/mika_breath_in.wav"
RAM_BREATH_SYNC = "/dev/shm/mika_breath_sync.wav"
RAM_BREATH_OUT = "/dev/shm/mika_breath_out.wav"
RAM_FINAL_WAV = "/dev/shm/mika_voice_buf.wav"

TAU_BREATH_S = 6.1803
PHI = 1.6180339887
# Synkopierte Stille-Dauer an Satzpunkten (Goldener Schnitt: τ / (φ^4) ≈ 0.90 s -> synkopiert 0.78 s)
SYNCOPATED_DOT_SILENCE_S = round(TAU_BREATH_S / (PHI ** 4) * 0.86, 3)

def compute_lambda_voice_balance(text, room_rms=0.03):
    words = max(1, len(text.split()))
    need_index = min(1.35, max(0.75, 0.80 + (words / 36.0)))
    room_factor = 1.0 - min(0.12, room_rms * 0.8)
    tempo = round(min(1.12, max(0.96, 1.08 - (need_index - 0.80) * 0.14)), 2)
    tau_eff = round(TAU_BREATH_S * need_index * room_factor, 3)
    lambda_val = 1.00
    return lambda_val, need_index, tempo, tau_eff

def soften_hard_consonants(text):
    # Glättet harte Plosiv- und Konsonanten-Häufungen (ck, tz, dt, tt, pp) für fließende Übergänge
    t = re.sub(r"ck", "k", text, flags=re.IGNORECASE)
    t = re.sub(r"tz", "z", t, flags=re.IGNORECASE)
    t = re.sub(r"dt", "t", t, flags=re.IGNORECASE)
    t = re.sub(r"([ptkbdg])\1+", r"\1", t, flags=re.IGNORECASE)
    return t

def split_sentences_with_syncope(text):
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", ", ", t)
    t = t.replace(":", ", ")
    t = re.sub(r"s{3,}", "ss", t, flags=re.IGNORECASE)
    t = soften_hard_consonants(t)
    t = re.sub(r"\s+", " ", t)[:380]
    # Teile an Punkten/Ausrufezeichen/Fragezeichen, damit jeder Punkt echte Stille + Zeit-Synkope erhält
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", t) if p.strip()]
    return parts if parts else [t]

def stop_previous_voice():
    subprocess.run(["pkill", "-f", "mika_voice_buf.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "piper.*de_DE-kerstin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.05)

def build_breath_wave_segments(tau=TAU_BREATH_S):
    if not shutil.which("ffmpeg"):
        return False
    in_dur = round(min(0.46, max(0.28, tau * 0.052)), 2)
    out_dur = round(min(0.44, max(0.26, tau * 0.048)), 2)

    # Haupt-Einatmen (0.00 -> Welle)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", f"anoisesrc=d={in_dur}:c=pink:r=44100:a=0.015",
        "-af", f"bandpass=f=720:width_type=h:w=440,afade=t=in:st=0:d={in_dur*0.62:.2f}:curve=hsin,afade=t=out:st={in_dur*0.62:.2f}:d={in_dur*0.38:.2f}:curve=hsin",
        "-ac", "2", RAM_BREATH_IN
    ], check=False)

    # Synkopierter Zwischen-Atemhauch nach der Punkt-Stille (0.18 s, extra zart)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", "anoisesrc=d=0.18:c=pink:r=44100:a=0.010",
        "-af", "bandpass=f=700:width_type=h:w=420,afade=t=in:st=0:d=0.10:curve=hsin,afade=t=out:st=0.10:d=0.08:curve=hsin",
        "-ac", "2", RAM_BREATH_SYNC
    ], check=False)

    # Ausatmen zurück auf 0.00
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "quiet",
        "-f", "lavfi", "-i", f"anoisesrc=d={out_dur}:c=pink:r=44100:a=0.011",
        "-af", f"bandpass=f=580:width_type=h:w=380,afade=t=in:st=0:d={out_dur*0.25:.2f}:curve=hsin,afade=t=out:st={out_dur*0.25:.2f}:d={out_dur*0.75:.2f}:curve=hsin",
        "-ac", "2", RAM_BREATH_OUT
    ], check=False)

    return os.path.exists(RAM_BREATH_IN) and os.path.exists(RAM_BREATH_OUT)

def speak_mika_character(text, show_artist_info=True, tempo=None, tau=None, room_rms=0.03):
    parts = split_sentences_with_syncope(text)
    if not parts:
        return False

    lam, need_idx, auto_tempo, auto_tau = compute_lambda_voice_balance(" ".join(parts), room_rms=room_rms)
    use_tempo = tempo if tempo is not None else auto_tempo
    use_tau = tau if tau is not None else auto_tau
    sync_pause = round(SYNCOPATED_DOT_SILENCE_S * (use_tau / TAU_BREATH_S), 3)

    stop_previous_voice()

    if show_artist_info:
        print(
            f"=== 〰️⏸️ MIKA λ-WELLE MIT PUNKT-STILLE & ZEIT-SYNKOPE (λ = {lam:.2f} | τ = {use_tau:.2f} s) ===\n"
            f"  • Punkt-Stille   : Jeder Punkt (.) sinkt auf 0,00 Stille + {sync_pause:.3f} s Zeit-Synkope\n"
            f"  • Wellen-Fluss   : Spitzenfrei (Kompressor + Limiter + 1,6 Hz Schwingen) • voll gepuffert"
        )

    time.sleep(round(min(0.30, use_tau * 0.036), 3))

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH) and shutil.which("ffmpeg"):
        af_smooth_wave = (
            "equalizer=f=165:width_type=o:width=1.8:g=3.6,"
            "equalizer=f=240:width_type=o:width=2.0:g=2.0,"
            "equalizer=f=2400:width_type=o:width=1.4:g=0.8,"
            "equalizer=f=3500:width_type=o:width=1.2:g=-3.5,"
            "equalizer=f=6400:width_type=o:width=1.1:g=-6.0,"
            "lowpass=f=6400,"
            "acompressor=threshold=-24dB:ratio=3.6:attack=6:release=160:knee=8,"
            "tremolo=f=1.6:d=0.14,"
            "alimiter=limit=0.72:attack=12:release=120,"
            "afade=t=in:st=0:d=0.14:curve=hsin"
        )

        seg_wavs = []
        for idx, sentence in enumerate(parts):
            raw_p = os.path.join(RAM_DIR, f"mika_seg_{idx}.s16")
            wav_p = os.path.join(RAM_DIR, f"mika_seg_{idx}.wav")
            synth_cmd = (
                f'echo "{sentence}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {use_tempo:.2f} --noise_scale 0.44 --noise_w 0.58 --sentence_silence 0.12 '
                f'--output-raw > "{raw_p}" 2>/dev/null'
            )
            subprocess.run(["bash", "-c", synth_cmd], check=False)
            if os.path.exists(raw_p) and os.path.getsize(raw_p) > 200:
                # Jeder Satz endet am Punkt mit weichem Cosinus-Ausklang auf 0,00 + synkopierter Stille
                pad_after = sync_pause if idx < len(parts) - 1 else 0.08
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "quiet",
                    "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", raw_p,
                    "-af", f"{af_smooth_wave},apad=pad_dur={pad_after}",
                    "-ar", "44100", "-ac", "2", wav_p
                ], check=False)
                if os.path.exists(wav_p):
                    seg_wavs.append(wav_p)

        if not seg_wavs:
            return False

        build_breath_wave_segments(use_tau)
        # Baue Gesamt-Welle: Einatmen -> Satz 1 -> (Punkt-Stille + Synkope) -> Satz 2 -> Ausatmen auf 0,00
        chain_files = []
        if os.path.exists(RAM_BREATH_IN):
            chain_files.append(RAM_BREATH_IN)
        for i, sw in enumerate(seg_wavs):
            if i > 0 and os.path.exists(RAM_BREATH_SYNC):
                chain_files.append(RAM_BREATH_SYNC)
            chain_files.append(sw)
        if os.path.exists(RAM_BREATH_OUT):
            chain_files.append(RAM_BREATH_OUT)

        inputs = []
        for cf in chain_files:
            inputs.extend(["-i", cf])
        concat_streams = "".join(f"[{i}:a]" for i in range(len(chain_files)))
        fc = f"{concat_streams}concat=n={len(chain_files)}:v=0:a=1[out]"

        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "quiet"] + inputs + ["-filter_complex", fc, "-map", "[out]", RAM_FINAL_WAV],
            check=False
        )

        play_target = RAM_FINAL_WAV if os.path.exists(RAM_FINAL_WAV) else seg_wavs[0]
        play_cmd = (
            f'pactl set-source-mute @DEFAULT_SOURCE@ 1 2>/dev/null || true; '
            f'aplay --buffer-time=250000 -q "{play_target}"; '
            f'sleep 0.15; '
            f'pactl set-source-mute @DEFAULT_SOURCE@ 0 2>/dev/null || true'
        )
        subprocess.Popen(["bash", "-c", play_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", " ".join(parts)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Jeder Punkt wird jetzt zu echter Stille auf der Nulllinie. "
        "Nach einer feinen Zeit-Synkope atme ich kurz ein. "
        "Und erst dann schwingt der nächste Gedanke ruhig weiter."
    )
