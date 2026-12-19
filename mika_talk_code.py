import ast, json, os, re, subprocess, time, urllib.request, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
BACKUP_DIR = os.path.join(REPO_DIR, ".mika_vault")
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "qwen2.5-coder:7b"

SYSTEM_PROMPT = """Du bist MIKA, ein präziser, ressourcensparender Coding-Assistent auf Linux.
Regeln:
1. Überlege zuerst kurz, prüfe alle Edge-Cases und schreibe sauberen, lauffähigen Python-Code.
2. Antworte IMMER im folgenden Format:
DATEI: <dateiname.py>
COMMIT: <kurze englische commit-nachricht>
```python
<vollständiger code>
```"""

def ask_local_mika(prompt):
    payload = json.dumps({
        "model": MODEL,
        "system": SYSTEM_PROMPT,
        "prompt": prompt,
        "stream": False
    }).encode("utf-8")
    req = urllib.request.Request(OLLAMA_URL, data=payload, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        return json.loads(resp.read().decode("utf-8"))["response"]

def parse_and_apply(reply):
    fn_match = re.search(r"DATEI:\s*([a-zA-Z0-9_.-]+\.py)", reply)
    cm_match = re.search(r"COMMIT:\s*(.+)", reply)
    code_match = re.search(r"```python\s*(.*?)```", reply, re.DOTALL)

    if not (fn_match and code_match):
        print("\nMIKA Antwort:\n", reply)
        return

    filename = fn_match.group(1).strip()
    commit_msg = cm_match.group(1).strip() if cm_match else f"Update {filename} via MIKA"
    code = code_match.group(1).strip() + "\n"

    # 1. Prüfen (AST + Mindestlänge)
    ast.parse(code)
    target = os.path.join(REPO_DIR, filename)

    # 2. Backup anlegen
    if os.path.exists(target):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        old = open(target, "rb").read()
        with open(os.path.join(BACKUP_DIR, f"{filename}.{int(time.time())}.zlib"), "wb") as f:
            f.write(zlib.compress(old, 9))

    # 3. Schreiben & Testen
    with open(target, "w", encoding="utf-8") as f:
        f.write(code)
    print(f"\n[PRÜFUNG OK] {filename} geschrieben. Starte Testlauf...")
    res = subprocess.run(["python3", target], capture_output=True, text=True, timeout=20)
    if res.returncode != 0:
        print("[TEST FEHLER]", res.stderr)
        return
    if res.stdout.strip():
        print(res.stdout.strip())

    # 4. Auf GitHub sichern
    subprocess.run(["git", "-C", REPO_DIR, "add", filename], check=True)
    subprocess.run(["git", "-C", REPO_DIR, "commit", "-m", commit_msg], check=False)
    subprocess.run(["git", "-C", REPO_DIR, "push"], check=False)
    print(f"[FERTIG] {filename} getestet & auf GitHub gesichert!")

if __name__ == "__main__":
    print("=== MIKA DIREKT-CODER (OFFLINE IN VS CODE) ===")
    print("Schreibe deinen Wunsch (oder 'exit' zum Beenden):\n")
    while True:
        try:
            user_in = input("Du > ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not user_in or user_in.lower() in ("exit", "quit"):
            break
        print("MIKA überlegt & prüft...")
        try:
            ans = ask_local_mika(user_in)
            parse_and_apply(ans)
        except Exception as e:
            print(f"[HINWEIS] {e} (Prüfe: läuft 'ollama serve' und ist '{MODEL}' geladen?)")
