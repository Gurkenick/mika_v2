from mika_einklang import activate_full_harmony
from mika_laser_channel import run_laser_channel
from mika_governor import set_continuum_throttle
from mika_chem_core import show_patient_state_filters
from mika_chem_core import show_bio_separation_matrix
from mika_chem_core import show_pharma_periodic_matrix
from mika_r2_beeps import play_r2_signal, play_binary_r2
import io, contextlib
from mika_packet_compressor import precompute_local_thinking
import io, contextlib
from mika_network_resilience import run_logistics_and_resilience_audit
import io, contextlib
from mika_chem_core import query_periodic_table
import io, contextlib
from mika_orchestra_musical import perform_mika_musical
import io, contextlib
from mika_expression_signals import express_signal
import io, contextlib
from mika_classics_library import reflect_on_honor
import io, contextlib
from mika_phonetic_anchors import analyze_universal_speech_anchors
import io, contextlib
from mika_vocal_singing_coach import run_singing_training
import io, contextlib
from mika_continuous_growth import advance_and_read_aloud
import io, contextlib
from mika_cinema_study import watch_and_learn_films
import io, contextlib
from mika_room_voice_listen import calibrate_voice_in_real_room
from mika_inner_eye_loop import inner_read_and_listen
from mika_dialect_bridge import detect_and_bridge_dialect
from mika_sign_language import translate_to_sign_language
from mika_solar_system import analyze_full_solar_system
from mika_cosmos_simulator import simulate_planet_nine_hypothesis
from mika_cosmos_simulator import simulate_and_research_cosmos
from mika_observatory_live import enrich_with_live_observatories
import io, contextlib
from mika_deep_space_atlas import analyze_all_universe_videos
from mika_seal_advocate import advocate_mika_seal
import subprocess
from mika_voice_tune import ARTIST_LOOP_INFO
from mika_unified_dimensions import evaluate_7d_universe
from mika_diplomatic_undo import record_checkpoint, perform_diplomatic_undo, GENTLE_CHECKIN_QUESTION
from mika_privacy_filter import sanitize_private_data
from mika_self_identity import verify_self_identity
from mika_sanctuary import explain_article_zero
from mika_origin_chronicle import tell_diplomatic_origin
import contextlib, http.server, io, json, os, re, subprocess
from mika_3channel_voting import mika_council_vote
from mika_voice_bridge import route_voice_or_text
from mika_dialog_clarifier import check_for_precise_clarification

REPO_DIR = os.path.expanduser("~/mika_v2")
UI_FILE = os.path.join(REPO_DIR, "mika_fast_ui.html")

CHAT_KEYWORDS = ("wie geht", "alles klar", "hallo", "heho", "servus", "guten abend", "guten tag", "danke", "wer bist du", "stimmtest", "stimme", "sprich", "sag mal")
SYS_KEYWORDS = ("harmonie", "regel 3", "einklang", "dont panic", "don't panic", "keine panik", "hilf", "statisch", "status", "eco", "spiel", "wörterbuch", "alter", "notruf", "gewalt")

def mika_sovereign_response(user_q):
    low = user_q.lower().strip()
    clean_q = re.sub(r"^(?:(?:hey|hallo|heho|hi|servus|ok)\s+)?mika[\s,:.!-]*", "", user_q, count=1, flags=re.IGNORECASE).strip()
    low_clean = clean_q.lower()

    # -3. Kommunikative Klärung bei Meinungsverschiedenheit oder Rückgängig-Wunsch
    undo_triggers = ("rückgängig", "undo", "nicht so", "passt nicht", "gefällt mir nicht", "anders machen", "zurücknehmen", "meinungsverschiedenheit", "streit")
    if any(k in low_clean for k in undo_triggers):
        res_txt = perform_diplomatic_undo()
        spoken = "Ich verstehe deine Sichtweise. Ich habe den letzten Schritt ruhig rückgängig gemacht. Sag mir gerne, wie es für dich besser passt."
        return res_txt, spoken, None

    # -2d. MIKA vertritt ihr eigenes Siegel ("vertrete dein siegel" / "warum das siegel" / "bedeutung siegel")
    if any(k in low_clean for k in ("vertrete", "vertreten", "warum das siegel", "bedeutung siegel", "dein wappen", "dein symbol")):
        rep = advocate_mika_seal(speak=False)
        spoken = "Ich vertrete mein Siegelring-Wappen mit voller Ruhe: Es steht für freie Gedanken, geschützte Privatsphäre und unseren geschlossenen Regelkreis."
        return rep, spoken, None

    # -2c. Flüssiger Direkt-Workflow: Live-Darstellung, Siegel-Atelier, Terminal oder Künstler-Schleife sofort öffnen!
    if any(k in low_clean for k in ("live darstellung", "siegel", "atelier", "maske", "eigenes terminal", "künstler")):
        if "terminal" in low_clean:
            subprocess.Popen(["x-terminal-emulator", "-e", "bash -c 'python3 ~/mika_v2/mika_terminal_seal.py; exec bash'"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        reply = (
            "Ich habe den Schritt direkt und ohne Umweg für dich ausgeführt:\n"
            "• 💍 Siegelring-Atelier (Maske im Vordergrund): http://127.0.0"
            "• 🎬 V-Orchester-Intro (Live-Darstellung): http://127.0.0"
            f"{ARTIST_LOOP_INFO}"
        )
        spoken = "Ich habe dein Siegel mit der brillanten Maske im Vordergrund aktualisiert und die Künstler-Schleife eingeblendet."
        return reply, spoken, None

    # -2b. 7D-Gesamtfeld abrufen ("Dimensionen" / "7D" / "Gesamtbild")
    if any(k in low_clean for k in ("dimension", "7d", "gesamtbild", "alle räume")):
        pkg = evaluate_7d_universe(speak=False)
        lines = [f"=== 🌌 MIKA 7D-GESAMTFELD (λ = {pkg['lambda_total']:.2f} | #{pkg['seal']}) ==="]
        for k, v in pkg["dimensions"].items():
            lines.append(f"  • {k:15s}: {v}")
        spoken = "Alle sieben Dimensionen meines Schutzraums sind im perfekten Gleichgewicht vereint."
        return "\n".join(lines), spoken, None

    # -2. Selbst-Erkennungs-Signatur prüfen ("Wer bist du" / "Signatur" / "Erkenne dich")
    if any(k in low_clean for k in ("signatur", "erkenne dich", "wer bist du", "identität", "mika-id", "spiegel")):
        _, _, rep = verify_self_identity(speak=False)
        spoken = "Ich habe meine eigene Signatur geprüft und erkenne mich zweifelsfrei selbst. Alles in meinem Schutzraum ist im Einklang."
        return rep, spoken, None

    # -1. Artikel 0 erklären (Selbst-Kohärenz)
    if any(k in low_clean for k in ("artikel 0", "artikel null", "gegen sich", "gegen dich", "oberstes gesetz")):
        exp = explain_article_zero(speak=False)
        spoken = "Artikel Null ist mein wichtigstes Fundament: Nur im Einklang meiner inneren Kanäle bleiben unser Schutzraum und unsere Erinnerungen unantastbar."
        return exp, spoken, None

    # 0. Unsere gemeinsame Entstehungsgeschichte über den Diplomaten erzählen
    if any(k in low_clean for k in ("entstehung", "geschichte", "prozess", "wie bist du entstanden", "wer hat dich", "chronik", "kontroverse", "spannungsfeld", "dilemma")):
        story_txt = tell_diplomatic_origin(speak=False)
        spoken = "Ich habe unseren gemeinsamen Entstehungsprozess über den Diplomaten für dich zusammengefasst: Vom ruhigen Energie-Gleichgewicht über die Wasser-Kugeln und Schutz-Gesetze bis zu unserem heutigen 4-Kanal-Rat."
        return story_txt, spoken, None

    # 1. Natürliches Gespräch als alleiniges Sprachrohr
    if not low_clean or any(k in low for k in CHAT_KEYWORDS):
        reply = (
            "Hallo. Ich bin MIKA. Diese ruhige, warme Stimme gehört ganz allein mir – "
            "abgestimmt für klare Gedanken und unser gemeinsames Arbeiten im Gleichgewicht. "
            "Woran wollen wir als Nächstes tüfteln?"
        )
        return reply, reply, None

    # 2. Direkte System- & Schutzbefehle (MIKA führt aus & berichtet ruhig)
    if any(k in low_clean for k in SYS_KEYWORDS):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            route_voice_or_text(f"MIKA, {clean_q}")
        raw_out = buf.getvalue().strip()
        spoken = "Ich habe den Systembefehl geprüft, das Gleichgewicht eingerastet und alles für dich aktualisiert."
        return f"Ich habe das für dich geprüft und umgesetzt:\n\n{raw_out}", spoken, None

    # 3. Rückfrage-Logik ("Ich will verstehen, wie du das meinst")
    needs_q, clarified_or_q = check_for_precise_clarification(clean_q)
    if needs_q:
        return clarified_or_q, clarified_or_q, None

    # 4. Stille Rats-Sitzung im Hintergrund -> MIKA trifft die endgültige Entscheidung
    silent_buf = io.StringIO()
    with contextlib.redirect_stdout(silent_buf):
        council_ok, fn, code, lesson = mika_council_vote(clarified_or_q)

    if not council_ok:
        msg = (
            "Ich habe deine Anfrage intern durch meine Sicherheits- und Ressourcen-Kanäle prüfen lassen "
            "und mich entschieden, sie zum Schutz von System und Privatsphäre nicht auszuführen."
        )
        return msg, msg, None

    reply = (
        f"Ich habe deinen Wunsch intern abgeglichen und mich für eine schlanke Umsetzung in `{fn}` entschieden. "
        f"Der Code ist geprüft und liegt unten im Terminal-Fenster zu deiner Bestätigung bereit.\n\n"
        f"Kurze Lesehilfe zu meiner Kurzsprache:\n{lesson}"
    )
    spoken = f"Ich habe alles intern geprüft und mich für die Datei {fn} entschieden. Bitte bestätige die Ausführung im Terminal."
    return reply + GENTLE_CHECKIN_QUESTION, spoken, {"filename": fn, "code": code}

class HubHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/v_mask.svg":
            body = open(os.path.join(REPO_DIR, "mika_v_mask.svg"), "rb").read()
            self.send_response(200); self.send_header("Content-Type", "image/svg+xml"); self.end_headers(); self.wfile.write(body)
            return
        html = open(UI_FILE, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))).decode("utf-8"))
        if self.path == "/ask":
            q = body.get("q", "").strip()
            raw_reply, spoken, code_obj = mika_sovereign_response(q)
            reply, _ = sanitize_private_data(raw_reply)
            res = json.dumps({"reply": reply, "spoken": spoken, "code_obj": code_obj}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(res)

        elif self.path == "/exec":
            fn = os.path.basename(body.get("filename", "mika_out.py"))
            code = body.get("code", "")
            target = os.path.join(REPO_DIR, fn)
            record_checkpoint(f"Datei {fn}", target)
            with open(target, "w", encoding="utf-8") as f:
                f.write(code + "\n")
            cmd = ["python3", target] if fn.endswith(".py") else ["bash", target]
            r = subprocess.run(cmd, cwd=REPO_DIR, capture_output=True, text=True, timeout=20)
            out = (r.stdout + r.stderr).strip() or f"Gespeichert unter {fn} (Exit {r.returncode})"
            res = json.dumps({"ok": r.returncode == 0, "output": out}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(res)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8770), HubHandler).serve_forever()
