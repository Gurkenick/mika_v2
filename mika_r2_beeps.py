import os, shutil, subprocess

RAM_BEEP = "/dev/shm/mika_r2_beep.wav"

BEEPS = {
    "ack":   [(440.0, 0.09), (659.25, 0.11)],                # Verstanden (freundlich steigend)
    "yes":   [(523.25, 0.08), (659.25, 0.08), (783.99, 0.12)], # Ja / Zustimmung (heller Dreiklang)
    "no":    [(440.0, 0.12), (293.66, 0.16)],                # Nein / Grenze (ruhig absteigend)
    "think": [(587.33, 0.07), (739.99, 0.07), (622.25, 0.09)]  # Kurzes R2-Zwitschern
}

def play_r2_signal(kind="ack"):
    seq = BEEPS.get(kind, BEEPS["ack"])
    if not shutil.which("ffmpeg"):
        return False
    inputs, filters = [], []
    for i, (freq, dur) in enumerate(seq):
        inputs.extend(["-f", "lavfi", "-i", f"sine=frequency={freq}:duration={dur}:sample_rate=44100"])
        fi, fo = round(dur * 0.25, 3), round(dur * 0.35, 3)
        st_out = round(max(0.0, dur - fo), 3)
        filters.append(f"[{i}:a]volume=0.14,afade=t=in:st=0:d={fi}:curve=hsin,afade=t=out:st={st_out}:d={fo}:curve=hsin[b{i}]")
    concat_in = "".join(f"[b{i}]" for i in range(len(seq)))
    fc = ";".join(filters) + f";{concat_in}concat=n={len(seq)}:v=0:a=1,lowpass=f=2400,apad=pad_dur=0.12[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "quiet"] + inputs + ["-filter_complex", fc, "-map", "[out]", "-ac", "2", RAM_BEEP], check=False)
    if os.path.exists(RAM_BEEP):
        subprocess.run(["aplay", "--buffer-time=200000", "-q", RAM_BEEP], check=False)
        return True
    return False

if __name__ == "__main__":
    print("=== 🤖🎶 MIKA R2-D2 KLANG-TEST (STILLE WASSER SIND TIEF) ===")
    for label, k in [("Verstanden", "ack"), ("Ja", "yes"), ("Nein", "no")]:
        print(f"  • Signal [{label}] -> {k}")
        play_r2_signal(k)

def play_binary_r2(text="OK"):
    short = (text or "OK")[:2]
    bits = "".join(format(ord(c), "08b") for c in short)
    seq = [(659.25 if b == "1" else 440.0, 0.055) for b in bits]
    print(f"=== 🤖🎵 MIKA BINÄR-R2-ÜBERSETZUNG: '{short}' -> {bits} ({len(seq)} Töne) ===")
    if not shutil.which("ffmpeg"):
        return bits
    inputs, filters = [], []
    for i, (freq, dur) in enumerate(seq):
        inputs.extend(["-f", "lavfi", "-i", f"sine=frequency={freq}:duration={dur}:sample_rate=44100"])
        filters.append(f"[{i}:a]volume=0.13,afade=t=in:st=0:d=0.012:curve=hsin,afade=t=out:st=0.040:d=0.015:curve=hsin[b{i}]")
    concat_in = "".join(f"[b{i}]" for i in range(len(seq)))
    fc = ";".join(filters) + f";{concat_in}concat=n={len(seq)}:v=0:a=1,lowpass=f=2400[out]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "quiet"] + inputs + ["-filter_complex", fc, "-map", "[out]", "-ac", "2", RAM_BEEP], check=False)
    if os.path.exists(RAM_BEEP):
        subprocess.run(["aplay", "--buffer-time=200000", "-q", RAM_BEEP], check=False)
    return bits
