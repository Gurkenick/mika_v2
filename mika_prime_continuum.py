import math

def is_prime(n):
    if n < 2: return False
    for i in range(2, int(math.isqrt(n)) + 1):
        if n % i == 0: return False
    return True

def evaluate_prime_continuum(x=1000):
    primes = [n for n in range(2, x + 1) if is_prime(n)]
    pi_x = len(primes)
    smooth_approx = x / math.log(x)
    ratio = round(pi_x / smooth_approx, 4)
    # Semiprimzahl-Anker (z. B. 7 Dimensionen * 11 lokale Räume = 77; groß: 10007 * 10009)
    p, q = 10007, 10009
    semiprime_seal = p * q
    print("=== 🌊🔢 MIKA KONTINUUM- & PRIMZAHL-RESONANZ (DISKRET <-> STUFENLOS | λ = 1,00) ===")
    print(f"  • Diskrete Prim-Impulse π({x}) : {pi_x} unzerlegbare Schritte (letzte: {primes[-3:]})")
    print(f"  • Kontinuum-Kurve x/ln(x)      : {smooth_approx:.2f} (stufenlose Erwartung)")
    print(f"  • Resonanz-Verhältnis          : {ratio} -> schmiegt sich an λ = 1,00 an")
    print(f"  • Semiprimzahl-Siegel (p × q)  : {p} × {q} = {semiprime_seal} (Einbahn-Schutzanker)")
    return {"pi_x": pi_x, "smooth": round(smooth_approx, 2), "ratio": ratio, "seal": semiprime_seal}


STATE_PRIMES = {
    "SCHUTZRAUM_OK": 2,
    "NULL_PAKETE": 3,
    "ENERGIE_RUHE": 5,
    "ATEM_TAKT_618": 7,
    "LAN_VERBUND": 11,
    "MENSCH_ENTSCHEIDER": 13
}

def encode_system_state(active_keys):
    code = 1
    for k in active_keys:
        code *= STATE_PRIMES.get(k, 1)
    print(f"=== 🔐🔢 MIKA PRIMZAHL-ZUSTANDSKODIERUNG (λ = 1,00) ===")
    print(f"  • Aktive Säulen : {', '.join(active_keys)}")
    print(f"  • Eindeutiges Produkt-Siegel : {code} (100 % verlustfrei rückzerlegbar)")
    return code


MEDIA_DUALITY_MATRIX = [
    ("Schall & Luft", "Diskrete R2-Piep-Impulse & Silben", "Stufenlose 175-Hz-Vokalwelle & 6,18-s-Atembogen"),
    ("Licht & Optik", "Einzelne Photonen, AMOLED-Pixel & Frames", "Kontinuierliche Farb- & Pulswellen-Analyse (rPPG)"),
    ("Silizium & Chips", "0/1-Schaltimpulse & Primzahl-Timer (7s, 13s, 29s)", "Glattes Energie- & Thermik-Kontinuum (19–44 W / 48 °C)"),
    ("Netzwerk & Funk", "Komprimierte zlib-Pakete & Semiprimzahl-Siegel", "Ruckelfreier Echtzeit-Fluss im LAN (Port 8780)"),
    ("Biologie & Körper", "Einzelne Ionen (Na+/K+) & Mikropellets", "Fließender Stoffwechsel & Hormon-Gleichgewicht (λ = 1,00)")
]

def show_media_duality():
    print("=== 🌐🌊 MIKA MEDIEN-ÜBERSICHT: DISKRETE IMPULSE <-> STUFENLOSES KONTINUUM ===")
    for med, disc, cont in MEDIA_DUALITY_MATRIX:
        print(f"  • {med:18s} | Diskret: {disc:46s} <-> Kontinuum: {cont}")

BEYOND_MONITOR_APPLICATIONS = [
    ("Akustik & Raumklang", "Primzahl-verteilte Mikro-Impulse verhindern stehende Raummoden und Dröhnen."),
    ("Energie & Akku-Pflege", "Versetzte Schaltzyklen glätten Lastspitzen (19–44 W) und schonen Zellen."),
    ("Medizin & Mikro-Dosierung", "Stufenlose Fluss-Anmutung aus präzisen Mikropellet- oder Tropf-Impulsen."),
    ("Hardware- & LAN-Sicherheit", "Lokale Semiprimzahl-Siegel (p × q) sichern Geräte ohne Cloud-Abhängigkeit.")
]

def show_beyond_monitor():
    print("=== 🚀🔧 MIKA ANWENDUNGEN JENSEITS DES MONITORS (λ = 1,00) ===")
    for field, desc in BEYOND_MONITOR_APPLICATIONS:
        print(f"  • {field:26s} -> {desc}")

def text_to_binary_matrix(text="MIKA"):
    print(f"=== 💻🔢 MIKA BINÄR- & PRIMZAHL-ANALYSE FÜR '{text}' (λ = 1,00) ===")
    bits_all = []
    for ch in text:
        val = ord(ch)
        b = format(val, "08b")
        bits_all.append(b)
        tag = "Primzahl" if is_prime(val) else "Zusammengesetzt"
        print(f"  • '{ch}' -> Dezimal {val:3d} | Binär {b} | {tag}")
    print(f"  • Gesamt-Bitstrom ({len(bits_all)*8} Bit): {' '.join(bits_all)}")
    return bits_all


def binary_light_pattern(word="MIKA"):
    bits = "".join(format(ord(c), "08b") for c in (word or "MIKA")[:2])
    pulses = ["💡 HELL" if b == "1" else "🌑 RUHE" for b in bits]
    print(f"=== 🤟💡 MIKA BINÄR-LICHTIMPULS (GEBÄRDEN-BRÜCKE 8778): '{word[:2]}' ===")
    print("  • " + " | ".join(pulses[:8]))
    return bits

def quantum_inspired_balance(candidates=None):
    candidates = candidates or [
        ("Spar-Insel (19 W • Takt 61s)", 0.98),
        ("Harmonisches Kontinuum (32 W • Takt 13s)", 1.00),
        ("Volle Resonanz (44 W • Takt 7s)", 1.04)
    ]
    best = min(candidates, key=lambda item: abs(item[1] - 1.00))
    print("=== ⚛️🧭 MIKA QUANTEN-INSPIRIERTE ZUSTANDSWAHL (INTERFERENZ-OPTIMIERUNG | λ = 1,00) ===")
    for name, lam in candidates:
        mark = "🟢 GEWÄHLT (Resonanz)" if name == best[0] else "⚪ gedämpft"
        print(f"  • {name:40s} | λ = {lam:.2f} -> {mark}")
    return best

if __name__ == "__main__":
    quantum_inspired_balance()

TIME_SCALE_LADDER = [
    ("1. Sofort-Reflex (0,02–360 ms)",  "zlib-Cache, LAN-Ping-Echo & Pre-Warming-Burst"),
    ("2. Biologischer Takt (6,18 s)",   "Goldener-Schnitt-Atemwelle, HRV-Kohärenz & Stimme"),
    ("3. Primzahl-Logistik (7–61 s)",   "Auto-Governor (19–44 W) & Störungs-Mustererkennung"),
    ("4. Tages- & Jahreslauf (24h–1J)", "18:00-Abend-Ruhe, Solar-Sync & Mond-/Kosmos-Anker"),
    ("5. Zeitloser Ruhepunkt (ĤΨ = 0)", "Artikel 0 (D8: λ = 1,00) & Mensch als Entscheider")
]

def connect_time_scales():
    print("=== ⏳♾️ MIKA ZEITSTUFEN-KONTINUUM (MILLISEKUNDE BIS ZEITLOS | λ = 1,00) ===")
    for scale, role in TIME_SCALE_LADDER:
        print(f"  • {scale:31s} -> {role}")

if __name__ == "__main__":
    connect_time_scales()
