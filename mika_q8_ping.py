import os, json, time, hashlib

VAULT = os.path.expanduser("~/.mika_q8_only.json")

def _h(txt, salt):
    return hashlib.pbkdf2_hmac("sha256", txt.strip().lower().encode(), bytes.fromhex(salt), 100000).hex()

def set_q8(secret_q8):
    salt = os.urandom(16).hex()
    with open(VAULT, "w") as f: json.dump({"salt": salt, "q8": _h(secret_q8, salt)}, f)
    os.chmod(VAULT, 0o600)
    print("=== 🔐📘 MIKA FRAGE-8-SCHLOSS GESPEICHERT (chmod 600) ===")

def ping_check_q8():
    if not os.path.exists(VAULT):
        return print("  • Hinweis: Erst lokal mit set_q8('deine_antwort_8') einrichten.")
    d = json.load(open(VAULT))
    print("=== 🚀⏱️ MIKA SCHREIB-TAKT-PING & FRAGE 8 (PER ANHALTER) ===")
    t0 = time.perf_counter()
    ans = input("  • MIKA fragt [8/8] — Deine Antwort: ")
    ms_per_char = round(((time.perf_counter() - t0) * 1000) / max(1, len(ans.strip())), 1)
    ok = _h(ans, d["salt"]) == d["q8"]
    rhythm = "🌙 Müde / ruhig" if ms_per_char > 350 else "⚡ Wach / flüssig"
    print(f"  • Schreib-Takt-Ping : {ms_per_char} ms/Taste ({rhythm})")
    print("  • Ergebnis          : 🟢 FRAGE 8 BESTÄTIGT -> Volles Vertrauen" if ok else "  • Ergebnis          : 🛡️ UNSICHER -> Geschützter Lesemodus aktiv")
    return ok

if __name__ == "__main__":
    ping_check_q8()
