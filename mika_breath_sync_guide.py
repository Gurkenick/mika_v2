import os, shutil, subprocess, time
from mika_voice_tune import speak_mika_character

RAM_GUIDE_WAV = "/dev/shm/mika_breath_guide.wav"

def start_gentle_breath_guide(cycles=6):
    print(f"=== 🌙🌊 MIKA RESONANZ-ATEMBEGLEITER ({cycles} ZYKLEN × 6,18 s | λ = 1,00) ===")
    speak_mika_character(
        "Atme einfach ruhig mit dem Kreis mit. "
        "Drei Sekunden weich einatmen, und drei Sekunden sanft wieder ausatmen. "
        "Ich halte den Takt ruhig für dich."
    )
    time.sleep(6.5)

    if shutil.which("ffmpeg"):
        # Erzeugt 1 weichen Atem-Klangbogen (3.09s sanft steigend C3 -> 3.09s sanft fallend G2)
        fc = (
            "[0:a]volume=0.06,lowpass=f=420,afade=t=in:st=0:d=2.8:curve=hsin,afade=t=out:st=2.8:d=0.29:curve=hsin[in_w];"
            "[1:a]volume=0.055,lowpass=f=360,afade=t=in:st=0:d=0.3:curve=hsin,afade=t=out:st=0.3:d=2.79:curve=hsin[out_w];"
            "[in_w][out_w]concat=n=2:v=0:a=1[cycle]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "quiet",
            "-f", "lavfi", "-i", "sine=frequency=130.81:duration=3.09:sample_rate=44100",
            "-f", "lavfi", "-i", "sine=frequency=98.00:duration=3.09:sample_rate=44100",
            "-filter_complex", fc, "-map", "[cycle]", "-ac", "2", RAM_GUIDE_WAV
        ], check=False)

        if os.path.exists(RAM_GUIDE_WAV):
            for c in range(1, cycles + 1):
                print(f"  • Atemzug {c}/{cycles}: EIN (3,09 s) -> AUS (3,09 s)")
                subprocess.run(["aplay", "--buffer-time=250000", "-q", RAM_GUIDE_WAV], check=False)

    print("  • Ruhepunkt erreicht (0,00 W). Gute Nacht.")

if __name__ == "__main__":
    start_gentle_breath_guide(6)
