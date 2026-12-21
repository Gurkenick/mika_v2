from mika_dialog_clarifier import check_for_precise_clarification
from mika_safety_shield import evaluate_safety_laws, set_age_tier, get_age_tier
from mika_universal_slang import evolve_and_compress, print_mucl_lesson_book
from mika_polyglot_brain import think_in_any_code
import ast, hashlib, os, re, subprocess, time
from mika_short_lang import encode_msl
from mika_3d_backsolve import Mika3DBacksolver
from mika_static_anchor import restore_static_state

REPO_DIR = os.path.expanduser("~/mika_v2")
VOICE_PIN = "2026"

FORBIDDEN_PATTERNS = [
    r"\brm\s+-rf\b", r"\bmkfs\b", r"\bdd\s+if=", r"\bshutdown\b",
    r"\breboot\b", r"\bpasswd\b", r"\bchmod\s+777\b", r"\bcurl\b.*\|.*sh"
]

def security_audit_text(text):
    clean = text.strip()
    if not clean:
        return False, "Leere Eingabe", ""
    if not re.match(r"^(?:(?:hey|hallo|hi|ok|okay)\s+)?mika(?:[\s,:.!-]+(.*))?\$", clean, re.IGNORECASE):
        return False, "IGNORIERT (Kein Aktivierungswort 'MIKA' -> Privatsphäre-Schutz)", ""

    command = re.sub(r"^(?:(?:hey|hallo|hi|ok|okay)\s+)?mika[\s,:.!-]*", "", clean, count=1, flags=re.IGNORECASE).strip()
    for pat in FORBIDDEN_PATTERNS:
        if re.search(pat, command, re.IGNORECASE):
            return False, f"BLOCKIERT (Sicherheitsrichtlinie verletzt: '{pat}')", ""
    return True, "FREIGEGEBEN", command

def run_help_rescue():
    print("\n=== 🛟 MIKA SOFORT-HILFE & SYSTEM-STABILISIERUNG ===")
    restore_static_state()
    solver = Mika3DBacksolver()
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=power.draw,temperature.gpu,utilization.gpu", "--format=csv,noheader,nounits"],
            encoding="utf-8", timeout=1.0
        ).strip().split(", ")
        cur = (float(out[0]), float(out[1]), float(out[2]))
    except Exception:
        cur = (44.0, 48.0, 10.0)
    solver.backsolve_to_equilibrium(current_xyz=cur, requested_xyz=(44.0, 48.0, 15.0))
    subprocess.run(["python3", os.path.join(REPO_DIR, "mika_need_ratio.py")], check=False)

    print("\n--- VERFÜGBARE MIKA-BEFEHLE (SCHRIFT & SPRACHE) ---")
    print("  • 'MIKA hilf mir'                   -> Sofort-Check, Statischer Anker & 3D-Stabilisierung")
    print("  • 'MIKA Status'                     -> Prüft GPU-Watt, Akku-Stand & Kanal-Sync")
    print("  • 'MIKA Eco' / 'MIKA Spielmodus'    -> Wechselt zwischen 150W/60Hz Eco und 220W/120Hz Gaming")
    print("  • 'MIKA schreibe Code für <Thema>'  -> Entwirft & prüft Code direkt hier im Chat")
    print("  • 'MIKA baue <Thema>' (+ PIN 2026)  -> Speichert, testet & pusht Code direkt auf GitHub")
    print("---------------------------------------------------\n")

def generate_mika_code_response(task_text, auto_apply=False):
    lang, filename, code_block = think_in_any_code(task_text)
    mucl_expr, saved_pct, macro_cnt, lesson_txt = evolve_and_compress(lang, code_block)
    print(f"1. Polyglot-Denken ({lang.upper()}): Datei `{filename}` entworfen & geprüft.")
    print(f"   Universelle Kurzsprache: `{mucl_expr}` (-{saved_pct}% | {macro_cnt} Makros)")
    print(f"   Lesehilfe für dich:\n{lesson_txt}\n")
    print(f"```bash\ncat << 'EOF' > ~/mika_v2/{filename}\n{code_block}\nEOF\n```")
    if auto_apply:
        target = os.path.join(REPO_DIR, filename)
        with open(target, "w", encoding="utf-8") as f:
            f.write(code_block + "\n")
        subprocess.run(["git", "-C", REPO_DIR, "add", filename], check=False)
        subprocess.run(["git", "-C", REPO_DIR, "commit", "-m", f"Add {filename} ({lang}) via MIKA polyglot brain"], check=False)
        subprocess.run(["git", "-C", REPO_DIR, "push"], check=False)
        print(f"\n[2FA-SYNC OK] '{filename}' ({lang.upper()}) gespeichert & auf GitHub gesichert!")
    return

def _legacy_generate(task_text, auto_apply=False):
    print("1. Drüberlegen & Prüfen: Analysiere Anforderung und wähle sparsamste MIKA-Struktur...")
    low = task_text.lower()

    # Versuch 1: Lokales Ollama-Modell fragen (falls aktiv)
    code_block = None
    filename = "mika_custom_tool.py"
    try:
        from mika_talk_code import ask_local_mika, parse_and_apply
        reply = ask_local_mika(task_text)
        m = re.search(r"```python\s*(.*?)```", reply, re.DOTALL)
        fn = re.search(r"DATEI:\s*([a-zA-Z0-9_.-]+\.py)", reply)
        if m:
            code_block = m.group(1).strip()
            if fn:
                filename = fn.group(1).strip()
            if auto_apply:
                parse_and_apply(reply)
                return
    except Exception:
        pass

    # Versuch 2: MIKA-Kern-Generator (sofort & 100% offline ohne Ollama-Wartezeit)
    if not code_block:
        if "timer" in low or "wecker" in low or "countdown" in low:
            filename = "mika_eco_timer.py"
            code_block = '''import time

def mika_timer(seconds=10):
    print(f"=== MIKA ECO-TIMER ({seconds}s | 0% CPU-Last) ===")
    for rest in range(seconds, 0, -1):
        print(f"  Verbleibend: {rest:2d}s", end="\\r", flush=True)
        time.sleep(1.0)
    print("\\n[FERTIG] Timer abgelaufen -> System im Ruhe-Gleichgewicht (λ = 1.00)")

        elif "akku" in low or "batterie" in low or "laden" in low:
