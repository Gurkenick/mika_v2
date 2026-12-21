#!/usr/bin/env python3
import os, sys, struct

CODES = {
    "M1": ("Browser-Kern", "firefox"),
    "M2": ("Sicherheits-Kern", "openssl openssh-client"),
    "M3": ("GPU/Audio-Brücke", "pipewire wireplumber"),
}

def sende_impuls(code):
    code = code.upper()
    if code not in CODES:
        print("Verfügbare Morse-Codes: M1 (Browser), M2 (Sicherheit), M3 (Audio/GPU)")
        return
    name, pkgs = CODES[code]
    # 5-Byte-Morse-Impuls in RAM-Bus schreiben
    with open("/dev/shm/mika_morse_pkg.bin", "wb") as f:
        f.write(struct.pack("<2sBH", code.encode(), len(pkgs.split()), 1))
    print(f"[MORSE {code}] Impuls gesendet -> Lade NUR {name} ({pkgs}) ohne Zusatz-Ballast...")
    os.system(f"sudo apt-get install --no-install-recommends --only-upgrade -y {pkgs}")

if __name__ == "__main__":
    sende_impuls(sys.argv[1] if len(sys.argv) > 1 else "HELP")
