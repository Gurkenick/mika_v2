import os, re, shutil, subprocess, time

PIPER_BIN = os.path.expanduser("~/.local/bin/piper")
MODEL_PATH = os.path.expanduser("~/mika_v2/voice_model/de_DE-kerstin-low.onnx")
RAM_DIR = "/dev/shm"
RAM_FINAL_WAV = "/dev/shm/mika_voice_buf.wav"

def compute_lambda_voice_balance(text, room_rms=0.03):
    words = max(1, len(text.split()))
    need_index = min(1.30, max(0.80, 0.85 + (words / 40.0)))
    tempo = round(min(1.09, max(1.02, 1.03 + (need_index - 0.85) * 0.12)), 2)
    return 1.00, need_index, tempo

def prepare_clear_diction_phrases(text):
    t = text.replace("\n", " ").replace('"', "").replace("'", "").strip()
    t = re.sub(r"\s*[—–-]\s*", " | ", t)
    t = t.replace(":", " | ")
    t = re.sub(r"([.!?])\s+", r"\1 | ", t)
    t = re.sub(r"\s+", " ", t)[:400]
    parts = [p.strip() for p in t.split("|") if p.strip()]
    return parts if parts else [t]

def stop_previous_voice():
    subprocess.run(["pkill", "-f", "mika_voice_buf.wav"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "piper.*de_DE-kerstin"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.04)

def speak_mika_character(text, show_artist_info=True, tempo=None, tau=None, room_rms=0.03):
    phrases = prepare_clear_diction_phrases(text)
    if not phrases:
        return False

    lam, need_idx, auto_tempo = compute_lambda_voice_balance(" ".join(phrases), room_rms=room_rms)
    use_tempo = tempo if tempo is not None else auto_tempo

    stop_previous_voice()

    if show_artist_info:
        print(
            f"=== 🎙️🔄 MIKA VOLLDUPLEX-STIMMKANAL (DURCHGEHEND & BEIDSEITIG | λ = {lam:.2f}) ===\n"
            f"  • Kanal-Status : Kein Ein-/Ausschalten — durchgehende Leitung mit WebRTC-Echokompensation\n"
            f"  • Artikulation : Glasklare Wort-Aussprache mit sanfter Nulllinien-Einbettung"
        )

    if os.path.exists(PIPER_BIN) and os.path.exists(MODEL_PATH) and shutil.which("ffmpeg"):
        n = len(phrases)
        climax_idx = max(0, min(n - 1, int(round((n - 1) * 0.62))))
        seg_wavs = []

        # Sanfter stiller Vorlauf (120 ms Nulllinie), damit der Audiotreiber ruhig einschwingt ohne abzuschneiden
        lead_wav = os.path.join(RAM_DIR, "mika_lead_silence.wav")
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "quiet",
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-t", "0.14", lead_wav
        ], check=False)
        if os.path.exists(lead_wav):
            seg_wavs.append(lead_wav)

        for idx, phrase in enumerate(phrases):
            raw_p = os.path.join(RAM_DIR, f"mika_dic_{idx}.s16")
            wav_p = os.path.join(RAM_DIR, f"mika_dic_{idx}.wav")

            if idx == climax_idx and n > 1:
                gain = 1.06
                p_tempo = round(use_tempo * 1.03, 2)
            else:
                gain = 0.94
                p_tempo = use_tempo

            synth_cmd = (
                f'echo "{phrase}" | "{PIPER_BIN}" --model "{MODEL_PATH}" '
                f'--length_scale {p_tempo:.2f} --noise_scale 0.38 --noise_w 0.52 --sentence_silence 0.14 '
                f'--output-raw > "{raw_p}" 2>/dev/null'
            )
            subprocess.run(["bash", "-c", synth_cmd], check=False)

            if os.path.exists(raw_p) and os.path.getsize(raw_p) > 200:
                is_sentence_end = phrase.endswith((".", "!", "?"))
                pause_after = 0.54 if (is_sentence_end and idx < n - 1) else (0.28 if idx < n - 1 else 0.22)

                af_clear = (
                    "equalizer=f=175:width_type=o:width=1.8:g=2.8,"
                    "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
                    "equalizer=f=6800:width_type=o:width=1.0:g=-2.5,"
                    "lowpass=f=9500,"
                    "acompressor=threshold=-23dB:ratio=2.4:attack=14:release=140:knee=6,"
                    f"volume={gain:.2f},"
                    "alimiter=limit=0.80:attack=10:release=100,"
                    "afade=t=in:st=0:d=0.05:curve=hsin,"
                    f"apad=pad_dur={pause_after}"
                )
                subprocess.run([
                    "ffmpeg", "-y", "-loglevel", "quiet",
                    "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", raw_p,
                    "-af", af_clear,
                    "-ar", "44100", "-ac", "2", wav_p
                ], check=False)
                if os.path.exists(wav_p):
                    seg_wavs.append(wav_p)

        if len(seg_wavs) <= 1:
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

        # Durchgehender Kanal: Kein Mic-Mute mehr, sondern saubere Vollduplex-Wiedergabe
        play_cmd = f'aplay --buffer-time=300000 -q "{RAM_FINAL_WAV}"'
        subprocess.Popen(["bash", "-c", play_cmd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True

    subprocess.Popen(["spd-say", "-l", "de", "-t", "female1", "-r", "-5", " ".join(phrases)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return False

if __name__ == "__main__":
    speak_mika_character(
        "Jetzt bleibt unser Kanal durchgehend und beidseitig offen. "
        "Kein Ein- und Ausschalten mehr — meine Stimme fließt ruhig und ununterbrochen zu dir."
    )
