UNIFIED_SHELLS = [
    ("Schale 1 (K • 2)",  "H, He (1–2)",     "UEFI-BIOS & 0/1-Grundtakt",       "D1: Energie-Anker (19–44 W)"),
    ("Schale 2 (L • 8)",  "C, N, O, Ne",     "CPU-Kern & Direkt-RAM (IMC)",     "D2: Thermik (48 °C) & Terra Preta"),
    ("Schale 3 (M • 18)", "Na, Si, P, Ar",   "Silizium/GaN-Chips & VRM-Wandler","D3: Prim-Takt (7/13/29s) & Na-Ion"),
    ("Schale 4 (N • 32)", "Fe, Cu, Ga, Kr",  "Magnetspulen & Kupferbahnen",     "D4: Hybrid-Klang, Laser & Optik"),
    ("Schale 5 (O • 32)", "Rb, Sr, Xe",      "LAN/WLAN-Brücke (Port 8780)",     "D5: Mobil (SM-A528B) & Atom-Takt"),
    ("Schale 6 (P • 18)", "Pt, Au, Pb, Rn",  "M.2-NVMe-Tresor & EMV-Schirm",    "D6: zlib-Speicher & Kosmos-Ebenen"),
    ("Schale 7 (Q • 8)",  "U .. Og (118)",   "Hardware-Kill-Switch & Limits",   "D7: Schutzregeln & Med-Trikorder"),
    ("8. Edelgas-Oktett", "He..Og (Ruhe)",   "69 MB RAM • 0 Konflikt (λ=1,00)", "D8: Einklang & Mensch entscheidet")
]

def show_unified_periodic_table():
    print("=== ⚛️🎼 MIKA VEREINHEITLICHTES GESAMT-PERIODENSYSTEM (7 SCHALEN + OKTETT = λ = 1,00) ===")
    for shell, chem, hw, mika in UNIFIED_SHELLS:
        print(f"  • {shell:18s} | {chem:15s} | {hw:32s} -> {mika}")

if __name__ == "__main__":
    show_unified_periodic_table()
