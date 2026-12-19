import json, os, time, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
UNDO_FILE = os.path.join(REPO_DIR, ".mika_undo_stack.zlib")

GENTLE_CHECKIN_QUESTION = (
    "\n\n🕊️ *Mitschwingende Frage:* Passt dieser Schritt so für dich, "
    "oder wollen wir es bei einer anderen Sichtweise gemeinsam anpassen beziehungsweise wieder rückgängig machen?"
)

def load_undo_stack():
    if os.path.exists(UNDO_FILE):
        try:
            return json.loads(zlib.decompress(open(UNDO_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return []

def save_undo_stack(stack):
    with open(UNDO_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(stack[-25:], ensure_ascii=False).encode("utf-8"), level=9))

def record_checkpoint(label, filepath=None):
    stack = load_undo_stack()
    prev_content = None
    existed = False
    if filepath and os.path.exists(filepath):
        existed = True
        try:
            prev_content = open(filepath, encoding="utf-8", errors="ignore").read()
        except Exception:
            prev_content = None
    stack.append({
        "ts": time.strftime("%H:%M:%S"),
        "label": label,
        "filepath": filepath,
        "existed": existed,
        "prev_content": prev_content
    })
    save_undo_stack(stack)

def perform_diplomatic_undo():
    stack = load_undo_stack()
    if not stack:
        return (
            "Ich höre dir zu: Aktuell liegt kein offener Änderungsschritt auf dem Stapel, "
            "aber wir können jederzeit neu ansetzen. Wie möchtest du es stattdessen gestalten?"
        )
    last = stack.pop()
    save_undo_stack(stack)
    fp = last.get("filepath")
    if fp:
        if last.get("existed") and last.get("prev_content") is not None:
            with open(fp, "w", encoding="utf-8") as f:
                f.write(last["prev_content"])
        elif not last.get("existed") and os.path.exists(fp):
            os.remove(fp)

    return (
        f"🕊️ Einvernehmlich rückgängig gemacht ({last['ts']} • {last['label']}): "
        "Ich habe den vorherigen Zustand sauber wiederhergestellt. "
        "Unterschiedliche Sichtweisen helfen uns, die beste Lösung zu finden — wie soll ich es für dich anpassen?"
    )

if __name__ == "__main__":
    test_path = os.path.join(REPO_DIR, ".mika_undo_probe.tmp")
    record_checkpoint("Test-Notiz anlegen", test_path)
    with open(test_path, "w") as f:
        f.write("Temporärer Test")
    print(perform_diplomatic_undo())
