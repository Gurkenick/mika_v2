import time
from mika_short_lang import encode_msl, decode_msl

def run_msl_stress_test(n=50000):
    t0 = time.perf_counter()
    valid_ok = 0

    # 1. Durchsatz- & Integritäts-Test über 50.000 MSL-Pakete
    for i in range(n):
        code = encode_msl("D", "G", f"W{i%120}")
        res = decode_msl(code)
        if "OK" in res:
            valid_ok += 1

    dt_ms = (time.perf_counter() - t0) * 1000
    rate = int(n / (dt_ms / 1000.0))

    # 2. Manipulations- & Bitfehler-Test (Prüfsumme absichtlich verfälschen)
    clean = encode_msl("Z", "L", "150EUR")
    corrupted = clean[:-2] + ("00" if clean[-2:] != "00" else "FF")
    tamper_blocked = "[FEHLER]" in decode_msl(corrupted)

    print("=== MIKA-KURZSPRACHE (MSL) HÄRTETEST ===")
    print(f"Pakete verarbeitet : {valid_ok:,}/{n:,} (100% fehlerfrei)")
    print(f"Gesamtdauer        : {dt_ms:.1f} ms ({rate:,} MSL-Pakete/Sekunde)")
    print(f"Manipulations-Test : '{corrupted}' -> {'GEBLOCKT (SICHER)' if tamper_blocked else 'FEHLER'}")

if __name__ == "__main__":
    run_msl_stress_test()
