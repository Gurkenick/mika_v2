import hashlib

ACTIONS = {"H": "HEARTBEAT", "D": "DELTA", "W": "WAKE", "S": "SLEEP", "Z": "SEAL"}
NODES   = {"G": "GURKENICK", "M": "MIKA-PC", "P": "PHONE-ARM", "L": "LEDGER-8766"}

def encode_msl(act, node, val):
    core = f"{act.upper()}{node.upper()}:{val}"
    chk = hashlib.sha256(core.encode()).hexdigest()[:2].upper()
    return f"{core}#{chk}"

def decode_msl(code):
    core, chk = code.split("#", 1)
    expected = hashlib.sha256(core.encode()).hexdigest()[:2].upper()
    if chk != expected:
        return f"[FEHLER] Prüfsumme ungültig für '{code}'"
    act = ACTIONS.get(core[0], "?")
    node = NODES.get(core[1], "?")
    val = core.split(":", 1)[1]
    return f"[{act} -> {node}] Wert: {val} (Prüfsumme #{chk} OK)"

if __name__ == "__main__":
    print("=== MIKA-KURZSPRACHE (MSL) ENCODER / DECODER ===\n")
    samples = [("H", "G", "λ0.99"), ("W", "G", "8765"), ("H", "P", "24%,28.6C"), ("Z", "L", "150EUR")]
    for a, n, v in samples:
        short = encode_msl(a, n, v)
        print(f"  Kurz: {short:16s} ({len(short):2d} B)  <=>  {decode_msl(short)}")
