SENSE_CHANNELS = [
    ("1. Gehör (Mikrofon)", "20 Hz – 20 kHz (48 kHz)", "Nur auf Klick/Trigger aktiv (0 % Hintergrund-Mitschnitt)"),
    ("2. Auge (Optik/Kamera)", "RGB + Helligkeit (Lux)", "NACHT-ECO (<15 Lux) & Privat-Filter (Regel 2)"),
    ("3. Thermik & Spannung", "1 °C / 1 mV Auflösung", "Geglättet im 13-s-Primzahl-Takt (kein Lüfter-Zucken)"),
    ("4. Lage & Zeit-Anker", "µs-Tick & Neigungssensor", "Event-Only (0-Last bei Ruhe | λ = 1,00)")
]

def show_sense_profile():
    print("=== 👁️👂 MIKA SINNES-AUFLÖSUNG & SCHUTZ-FILTER (HARDWARE VS. ALLTAG | λ = 1,00) ===")
    for sense, hw, mika_use in SENSE_CHANNELS:
        print(f"  • {sense:24s} | Hardware: {hw:24s} -> MIKA: {mika_use}")

if __name__ == "__main__":
    show_sense_profile()
