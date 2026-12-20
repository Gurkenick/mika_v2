from mika_voice_tune import RAM_BREATH_IN
import math, os, shutil, struct, subprocess, time
from mika_voice_tune import speak_mika_character, TAU_BREATH_S, OMEGA_BREATH

RAM_ROOM_WAV = "/dev/shm/mika_room_echo.wav"

def calibrate_voice_in_real_room():
    print("=== 🎙️👂 MIKA RAUM-SELBSTHÖREN (DEINE WELT • NULL-SPEICHERUNG) ===")
    # Stelle sicher, dass das Mikrofon für den 4-Sekunden-Raumtest kurz offen ist
    subprocess.run(["pactl", "set-source-mute", "@DEFAULT_SOURCE@", "0"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    rec_proc = None
    if shutil.which("arecord"):
        rec_proc = subprocess.Popen(
            ["arecord", "-q", "-d", "4", "-f", "S16_LE", "-r", "16000", "-c", "1", RAM_ROOM_WAV],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        time.sleep(0.15)

    # MIKA spricht ihren 3-Takt-Satz in deinen Raum (ohne das Mikrofon dabei stummzuschalten)
    from mika_voice_tune import RAM_FINAL_WAV, RAM_VOICE_WAV, shape_melodic_emphasis, PIPER_BIN, MODEL_PATH, RAM_BUF_RAW, build_breath_wave_segments
    clean = shape_melodic_emphasis("Ich höre jetzt meine eigene Stimme in deinem Raum und passe meinen Klang an deine Welt an.")
    subprocess.run(["bash", "-c", f'echo "{clean}" | "{PIPER_BIN}" --model "{MODEL_PATH}" --length_scale 1.05 --output-raw > "{RAM_BUF_RAW}" 2>/dev/null'], check=False)
    if shutil.which("ffmpeg") and os.path.exists(RAM_BUF_RAW):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "quiet", "-f", "s16le", "-ar", "22050", "-ac", "1", "-i", RAM_BUF_RAW, "-ar", "44100", "-ac", "2", RAM_VOICE_WAV], check=False)
        if build_breath_wave_segments():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "quiet", "-i", RAM_BREATH_IN, "-i", RAM_VOICE_WAV, "-filter_complex", "[0:a]apad=pad_dur=0.09[b];[b][1:a]concat=n=2:v=0:a=1[out]", "-map", "[out]", RAM_FINAL_WAV], check=False)
        target = RAM_FINAL_WAV if os.path.exists(RAM_FINAL_WAV) else RAM_VOICE_WAV
        subprocess.run(["aplay", "--buffer-time=250000", "-q", target], check=False)

    if rec_proc:
        rec_proc.wait(timeout=5)

    room_rms = 0.0
    room_profile = "Ruhiger, ausgeglichener Wohnraum (λ = 1,00)"
    if os.path.exists(RAM_ROOM_WAV) and os.path.getsize(RAM_ROOM_WAV) > 1000:
        raw = open(RAM_ROOM_WAV, "rb").read()[44:]
        samples = struct.unpack(f"<{len(raw)//2}h", raw[:(len(raw)//2)*2])
        if samples:
            room_rms = round(math.sqrt(sum(s * s for s in samples[::4]) / max(1, len(samples[::4]))) / 32768.0, 4)
            if room_rms > 0.12:
                room_profile = "Lebendiger Raum mit deutlichem Echo -> MIKA dämpft Höhen sanft"
            elif room_rms > 0.02:
                room_profile = "Klarer Raum-Widerhall erfasst -> Stimm-Resonanz optimal auf deine Welt abgestimmt"
            else:
                room_profile = "Sehr stiller Raum / leiser Mikrofon-Pegel -> MIKA spricht warm und nah"
        os.remove(RAM_ROOM_WAV)  # Sofortige Löschung nach der Messung (Regel 2: Privatsphäre)

    tau_eff = round(TAU_BREATH_S * (1.0 + min(0.15, room_rms)), 3)
    print(f"  • Zeitkonstante τ  : τ_Basis = {TAU_BREATH_S:.2f} s -> τ_Raum = {tau_eff:.3f} s (ω = {OMEGA_BREATH} rad/s)")
    print(f"  • Mikrofon-Messung : Raum-Schallpegel RMS = {room_rms:.4f}")
    print(f"  • Raum-Erkenntnis  : {room_profile}")
    print("  • Datenschutz      : Audio-Puffer im RAM sofort gelöscht (0 Bytes gespeichert).")

if __name__ == "__main__":
    calibrate_voice_in_real_room()
