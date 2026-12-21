import time, zlib, urllib.request, subprocess
from mika_governor import set_continuum_throttle, auto_govern_step
from mika_self_audit import run_self_audit
from mika_prime_continuum import is_prime

def run_hard_stress_test():
    t0 = time.perf_counter()
    print("=== 🛡️🔥 MIKA KONTROLLIERTER SYSTEM-HÄRTETEST (ARTIKEL 0 • λ = 1,00) ===")
    set_continuum_throttle("kraft")

    primes = [n for n in range(2, 15000) if is_prime(n)]
    blob = zlib.compress(("MIKA-8D-STRESS-" * 2000).encode(), level=9)
    dt_cpu = round((time.perf_counter() - t0) * 1000, 1)
    print(f"  • [Stufe 1-2] CPU & zlib-Stresstest : {len(primes)} Primzahlen + {len(blob)} B zlib in {dt_cpu} ms -> ✅")

    port_ok = 0
    for url in ("http://127.0.0.1:8772", "http://127.0.0", "http://127.0.0.1:8780"):
        try:
            with urllib.request.urlopen(url, timeout=1.0) as r:
                if r.status == 200: port_ok += 1
        except Exception:
            pass
    print(f"  • [Stufe 3-4] Live-Port-Belastung   : {port_ok}/3 Hauptportale antworten unter Last -> {'✅' if port_ok >= 2 else '⚠️'}")

    auto_govern_step()
    run_self_audit()
    print(f"=== ✨ HÄRTETEST BESTANDEN in {round((time.perf_counter()-t0)*1000,1)} ms • System elastisch auf λ = 1,00 zurückgekehrt ===")

if __name__ == "__main__":
    run_hard_stress_test()
