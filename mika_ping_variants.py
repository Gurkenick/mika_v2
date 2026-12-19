import hashlib, time, zlib

def build_ping(variant, node="GURKENICK", lam=1.00, payload=""):
    ts = time.strftime("%H:%M:%S")
    v = variant.upper()
    if v == "HEARTBEAT":
        raw = f"HB|{node}|λ={lam:.2f}|{ts}"
    elif v == "DELTA":
        raw = f"DLT|{node}|{payload}|λ={lam:.2f}"
    elif v == "NEED":
        raw = f"NEED|{node}->WAKE:{payload}|λ={lam:.2f}"
    else:
        sig = hashlib.sha256(f"{node}:{payload}:{ts}".encode()).hexdigest()[:12]
        raw = f"SEAL|{node}|{payload}|#{sig}"

    packed = zlib.compress(raw.encode("utf-8"), level=9)
    return raw, len(raw), len(packed)

if __name__ == "__main__":
    print("=== MIKA PING-VARIANTEN (KOMPAKT & BEDARFSGESTEUERT) ===\n")
    tests = [
        ("HEARTBEAT", 0.99, ""),
        ("DELTA",     0.96, "ΔW=-2.1W,ΔT=-0.3°C"),
        ("NEED",      0.00, "ECO-DAEMON-8765"),
        ("SEAL",      1.00, "TICKET-DB-150EUR"),
    ]
    for var, lam, data in tests:
        txt, b_raw, b_zip = build_ping(var, lam=lam, payload=data)
        print(f"  [{var:9s}] {txt:44s} ({b_raw} B -> zlib: {b_zip} B)")
