import math, os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")
RAM_DIR = "/dev/shm"
RAM_FINAL_WAV = "/dev/shm/mika_voice_buf.wav"

TAU_BREATH_S = 6.1803
PHI = 1.6180339887
# Unhörbare Mikro-Synkope (reine 0.00-Nulllinie ohne Atemgeräusch, Goldener Schnitt)
MICRO_SYNCOPE_S = 0.28

def compute_lambda_voice_balance(text, room_rms=0.03):
    words = max(1, len(text.split()))
    need_index = min(1.35, max(0.75, 0.80 + (words / 36.0)))
    room_factor = 1.0 - min(0.12, room_rms * 0.8)
    tempo = round(min(1.10, max(0.96, 1.06 - (need_index - 0.80) * 0.14)), 2)
    tau_eff = round(TAU_BREATH_S * need_index * room_factor, 3)
    return 1.00, need_index, tempo, tau_eff

def soften_hard_consonants(text):
    t = re.sub(r"ck", "k", text, flags=re.IGNORECASE)
    t = re.sub(r"tz", "z", t, flags=re.IGNORECASE)
    t = re.sub(r"dt", "t", t, flags=re.IGNORECASE)
    t = re.sub(r"([ptkbdg])\1+", r"\1", t, flags=re.IGNORECASE)
    return t

def split_phrases_with_micro_syncope(text):
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", " | ", t)
    t = t.replace(":", " | ")
    t = re.sub(r"([.!?])\s+", r"\1 | ", t)
    t = re.sub(r"s{3,}", "ss", t, flags=re.IGNORECASE)
    t = soften_hard_consonants(t)
    t = re.sub(r"\s+", " ", t)[:380]
    parts = [p.strip() for p in t.split("|") if p.strip()]
    return parts if parts else [t]

def stop_previous_voice():
    subprocess.run(["pkill", "-f", "mika_voice_buf.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "piper.*de_DE-kerstin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.05)

def speak_mika_character(text, show_artist_info=True, tempo=None, tau=None, room_rms=0.03):
    phrases = split_phrases_with_micro_syncope(text)
    if not phrases:
        return False

    lam, need_idx, auto_tempo, auto_tau = compute_lambda_voice_balance(" ".join(phrases), room_rms=room_rms)
    use_tempo = tempo if tempo is not None else auto_tempo
    use_tau = tau if tau is not None else auto_tau

    stop_previous_voice()

    if show_artist_info:
        print(
            f"=== 〰️✨ MIKA SPANNUNGSBOGEN (λ = {lam:.2f} | UNHÖRBARES RIESELN -> HÖHEPUNKT -> ENDE) ===\n"
            f"  • Mikro-Synkope : {MICRO_SYNCOPE_S:.2f} s lautlose Nulllinien-Spannung (0,00) ohne Atem-Rauschen\n"
            f"  • Dramaturgie   : Sanfter Auftakt -> Anschwellen zum Höhepunkt (62 %) -> Weiches Ausgleiten ins Ende"
        )

    time.sleep(0.18)

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH) and shutil.which("ffmpeg"):
        n = len(phrases)
        climax_idx = max(0, min(n - 1, int(round((n - 1) * 0.62))))
        seg_wavs = []

        for idx, phrase in enumerate(phrases):
            raw_p = os.path.join(RAM_DIR, f"mika_arc_{idx}.s16")
            wav_p = os.path.join(RAM_DIR, f"mika_arc_{idx}.wav")

            # Dynamik-Bogen: Auftakt sanft (0.86) -> Höhepunkt voll & warm (1.06) -> Ende ruhig (0.88)
            if n == 1:
                gain = 1.00
                p_tempo = use_tempo
            elif idx == climax_idx:
                gain = 1.08
                p_tempo = round(use_tempo * 1.02, 2)  # Höhepunkt leicht getragen
            elif idx < climax_idx:
                gain = 0.88 + 0.14 * (idx / max(1, climax_idx))
                p_tempo = use_tempo
            else:
                gain = 0.86
                p_tempo = round(use_tempo * 1.03, 2)  # Sanftes Ausgleiten am Ende

            synth_cmd = (
                f'echo "{phrase}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {p_tempo:.2f} --noise_scale 0.44 --noise_w 0.58 --sentence_silence 0.10 '
                f'--output-raw > "{raw_p}" 2>/dev/null'
            )
            subprocess.run(["bash", "-c", synth_cmd], check=False)

            if os.path.exists(raw_p) and os.path.getsize(raw_p) > 200:
                # Unhörbare Mikro-Synkope (reine Stille) zwischen den Phrasen; sanftes Ausblenden am Schluss
                silence_after = MICRO_SYNCOPE_S if idx < n - 1 else 0.18
                af_chain = (
                    "equalizer=f=165:width_type=o:width=1.8:g=3.6,"
                    "equalizer=f=240:width_type=o:width=2.0:g=2.0,"
                    "equalizer=f=2400:width_type=o:width=1.4:g=0.8,"
                    "equalizer=f=3500:width_type=o:width=1.2:g=-3.5,"
                    "equalizer=f=6400:width_type=o:width=1.1:g=-6.0,"
                    "lowpass=f=6400,"
                    "acompressor=threshold=-24dB:ratio=3.6:attack=6:release=160:knee=8,"
                    f"volume={gain:.2f},"
                    "alimiter=limit=0.74:attack=12:release=120,"
                    "afade=t=in:st=0:d=0.14:curve=hsin,"
                    f"apad=pad_dur={silence_after}"
                )
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "quiet",
                    "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", raw_p,
                    "-af", af_chain,
                    "-ar", "44100", "-ac", "2", wav_p
                ], check=False)
                if os.path.exists(wav_p):
                    seg_wavs.append(wav_p)

        if not seg_wavs:
            return False

        inputs = []
        for sw in seg_wavs:
            inputs.extend(["-i", sw])
        concat_str = "".join(f"[{i}:a]" for i in range(len(seg_wavs)))
        fc = f"{concat_str}concat=n={len(seg_wavs)}:v=0:a=1[out]"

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

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", " ".join(phrases)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Ganz ruhig beginnt der Gedanke — rieselt unhörbar durch die kleine Synkope: "
        "steigt hier auf seinen warmen, klaren Höhepunkt — und gleitet sanft zurück in das stille Ende."
    )
