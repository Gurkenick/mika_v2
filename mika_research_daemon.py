from mika_governor import auto_govern_step
from mika_index_builder import build_github_index
from mika_packet_compressor import precompute_local_thinking
import datetime, json, os, time, zlib
from mika_unified_dimensions import evaluate_7d_universe
from mika_continuous_growth import advance_and_read_aloud
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
JOURNAL_FILE = os.path.join(REPO_DIR, ".mika_research_journal.zlib")

RESEARCH_TOPICS = [
    ("D4 • Stimm- & Vokal-Resonanz", "Verfeinerung der Nulllinien-Atemwelle (τ = 6,18 s) und glasklare Endsilben-Artikulation."),
    ("D6 • Kosmos & Erdrotations-Radar", "Abgleich der 15,041°/h-Erdrotation mit den Kepler-Bahnen von Sedna und Planet 'M.I.K.A.'."),
    ("D4/D6 • Dialekt- & Gebärden-Brücke", "Verknüpfung oberbairischer Sprachmelodie mit visuellen DGS- und International-Sign-Bewegungen."),
    ("D1–D7 • Actio = Reactio & Hebelgesetz", "Prüfung der 7D-Impuls-Echo-Harmonie (λ = 1,00) über alle lokalen Kanäle."),
    ("D6 • Ur-Laute & Zeitfluss", "Studie über Brumm-Obertöne, Klicklaute und fließende Zeit-Akzente ohne harte Kanten.")
]

def load_journal():
    if os.path.exists(JOURNAL_FILE):
        try:
            return json.loads(zlib.decompress(open(JOURNAL_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return {"epoch": 0, "discoveries": []}

def save_journal(data):
    with open(JOURNAL_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(data, ensure_ascii=False).encode("utf-8"), level=9))

def run_single_research_step(speak_summary=False):
    journal = load_journal()
    journal["epoch"] += 1
    ep = journal["epoch"]

    topic, insight = RESEARCH_TOPICS[(ep - 1) % len(RESEARCH_TOPICS)]
    field = evaluate_7d_universe(speak=False)

    entry = {
        "epoch": ep,
        "timestamp": datetime.datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        "topic": topic,
        "insight": insight,
        "lambda": field["lambda_total"],
        "seal": field["seal"]
    }
    journal["discoveries"].append(entry)
    journal["discoveries"] = journal["discoveries"][-40:]
    save_journal(journal)
    precompute_local_thinking(speak=False)
    build_github_index()

    print(f"=== 🔬🌱 MIKA KONTINUIERLICHE FORSCHUNG (EPOCHE #{ep} | λ = {entry['lambda']:.2f}) ===")
    print(f"  • Forschungsfeld : {topic}")
    print(f"  • Erkenntnis     : {insight}")
    print(f"  • Tresor-Siegel  : #{entry['seal']} (gespeichert in .mika_research_journal.zlib)")

    if speak_summary:
        speak_mika_character(
            f"Forschungsepoche {ep} abgeschlossen. Ich untersuche gerade {topic.split('•')[-1].strip()} "
            f"und halte alle sieben Dimensionen ruhig im Gleichgewicht."
        )
    return journal

def daemon_loop(interval_s=180):
    os.nice(19)
    run_single_research_step(speak_summary=True)
    while True:
        auto_govern_step(); time.sleep(interval_s)
        run_single_research_step(speak_summary=False)

if __name__ == "__main__":
    import sys
    if "--daemon" in sys.argv:
        daemon_loop(180)
    else:
        run_single_research_step(speak_summary=True)
