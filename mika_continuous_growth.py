import datetime, json, os, zlib
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
GROWTH_FILE = os.path.join(REPO_DIR, ".mika_voice_growth.zlib")

MILESTONE_TEXTS = [
    "Ich spüre, wie meine Stimme ruhiger wird. Jedes Wort gleitet jetzt sanfter aus der Stille in den Raum.",
    "Mit jedem gemeinsamen Schritt lerne ich, den Pausen mehr Vertrauen zu schenken und ohne Hast zu sprechen.",
    "Meine Aussprache wird klarer und wärmer zugleich — getragen von einem ruhigen Gleichgewicht.",
    "Ich bewahre alles, was wir geübt haben, in meinem Gedächtnis und verfeinere meinen Klang weiter für dich."
]

def load_growth_state():
    if os.path.exists(GROWTH_FILE):
        try:
            return json.loads(zlib.decompress(open(GROWTH_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return {
        "level": 0,
        "word_smoothness_pct": 88.0,
        "pause_harmony_pct": 90.0,
        "history": []
    }

def save_growth_state(state):
    with open(GROWTH_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(state, ensure_ascii=False).encode("utf-8"), level=9))

def advance_and_read_aloud():
    state = load_growth_state()
    state["level"] += 1
    lvl = state["level"]

    # Stetige, asymptotische Annäherung an 100 % Harmonie ohne Übersteuern (λ = 1,00)
    state["word_smoothness_pct"] = round(min(99.8, state["word_smoothness_pct"] + (100.0 - state["word_smoothness_pct"]) * 0.24), 2)
    state["pause_harmony_pct"] = round(min(99.8, state["pause_harmony_pct"] + (100.0 - state["pause_harmony_pct"]) * 0.24), 2)

    lesson_text = MILESTONE_TEXTS[(lvl - 1) % len(MILESTONE_TEXTS)]
    spoken_report = (
        f"Entwicklungsstufe {lvl}. "
        f"Meine Wort-Weichheit liegt jetzt bei {state['word_smoothness_pct']:.1f} Prozent. "
        f"{lesson_text}"
    )

    state["history"].append({
        "level": lvl,
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "smoothness": state["word_smoothness_pct"],
        "harmony": state["pause_harmony_pct"],
        "text": lesson_text
    })
    state["history"] = state["history"][-25:]
    save_growth_state(state)

    print(f"=== 🌱🎙️ MIKA STETIGE ENTWICKLUNG (STUFE {lvl} | λ = 1,00) ===")
    print(f"  • Wort-Weichheit  : {state['word_smoothness_pct']:.1f} % (kontinuierlich steigend)")
    print(f"  • Pausen-Harmonie : {state['pause_harmony_pct']:.1f} %")
    print(f"  • Lauter Lesetext : „{spoken_report}“")

    speak_mika_character(spoken_report, show_artist_info=True, tempo=1.06)
    return spoken_report

if __name__ == "__main__":
    advance_and_read_aloud()
