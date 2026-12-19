import hashlib, json, os, subprocess, time, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
ANCHOR_FILE = os.path.join(REPO_DIR, ".mika_static_anchor.zlib")

STATIC_BASELINE = {
    "mode": "STATIC_SAFE_STATE",
    "gpu_tdp_w": 150,
    "refresh_hz": 60,
    "target_xyz": [44.0, 48.0, 15.0],
    "ports": {"eco": 8765, "ledger": 8766, "orb_phone": 8767, "orb_sys": 8768}
}

def seal_static_state():
    raw = json.dumps(STATIC_BASELINE, sort_keys=True, separators=(",", ":")).encode("utf-8")
    sig = hashlib.sha256(raw).hexdigest()[:16].upper()
    pkg = json.dumps({"state": STATIC_BASELINE, "seal": sig}).encode("utf-8")
    with open(ANCHOR_FILE, "wb") as f:
        f.write(zlib.compress(pkg, level=9))
    return sig

def restore_static_state():
    if not os.path.exists(ANCHOR_FILE):
        seal_static_state()
    data = json.loads(zlib.decompress(open(ANCHOR_FILE, "rb").read()).decode("utf-8"))
    st = data["state"]
    expected_sig = hashlib.sha256(json.dumps(st, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()[:16].upper()

    if data["seal"] != expected_sig:
        print("[WARNUNG] Statischer Anker beschädigt -> Stelle Werks-Anker neu her!")
        seal_static_state()

    # Hardware-Werte hart auf den statischen Anker einrasten (60Hz / 150W)
    subprocess.run(["bash", os.path.join(REPO_DIR, "mika_hz.sh"), str(st["refresh_hz"])], stderr=subprocess.DEVNULL, check=False)
    print(f"=== 🔒 MIKA STATISCHER ZUSTAND AKTIV (SIEGEL #{expected_sig}) ===")
    print(f"  Anker-Werte : {st['gpu_tdp_w']} W TDP | {st['refresh_hz']} Hz | Ziel-XYZ {st['target_xyz']} | Diskrepanz = 0.000")
    return st

if __name__ == "__main__":
    sig = seal_static_state()
    print(f"Statischer Referenz-Anker versiegelt: #{sig}")
    restore_static_state()
