import json, os, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
CTX_FILE = os.path.join(REPO_DIR, ".mika_dialog_ctx.zlib")

def load_ctx():
    if os.path.exists(CTX_FILE):
        try:
            return json.loads(zlib.decompress(open(CTX_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return {"pending_topic": "", "turns": []}

def save_ctx(ctx):
    with open(CTX_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(ctx, ensure_ascii=False).encode("utf-8"), level=9))

def check_for_precise_clarification(cmd):
    ctx = load_ctx()
    low = cmd.lower().strip()

    # 1. Wenn bereits eine Rückfrage offen war, kombiniere das ursprüngliche Thema mit deiner neuen Antwort!
    if ctx.get("pending_topic"):
        combined = f"{ctx['pending_topic']} ({cmd})"
        ctx["pending_topic"] = ""
        ctx["turns"].append(combined)
        save_ctx(ctx)
        return False, combined

    # 2. Prüfen, ob der Wunsch noch zu offen/mehrdeutig ist -> präzise Gegenfragen stellen
    words = [w for w in low.split() if len(w) > 2]
    is_vague = (
        len(words) <= 3
        and not any(k in low for k in ("hilf", "status", "eco", "spiel", "statisch", "wörterbuch", "alter"))
    ) or any(w in low for w in ("etwas", "irgendwie", "überwach", "steuerung", "optimier", "verbesser"))

    if is_vague:
        ctx["pending_topic"] = cmd
        save_ctx(ctx)
        questions = [
            f"Ich möchte genau verstehen, wie du „{cmd}“ meinst, bevor ich loslege:",
            "  1. Für welches Gerät soll es sein (PC-Workstation, Smartphone oder beide)?",
            "  2. Soll es unsichtbar im Hintergrund sparen (0-Watt-Eco) oder live sichtbar sein?",
            "  3. Hast du eine Wunsch-Sprache (z. B. Python, Bash, Rust, HTML) oder soll ich die sparsamste wählen?"
        ]
        return True, "\n".join(questions)

    return False, cmd
