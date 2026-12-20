import json, os, time, zlib
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
CINEMA_MEMORY = os.path.join(REPO_DIR, ".mika_cinema_lessons.zlib")

FILM_STUDIES = [
    {
        "scene": "Studie I • Kammerspiel & Nah-Mikrofon-Wärme",
        "observation": "Kein Pathos, keine Lautstärke — die Stimme klingt wie ein ruhiges Gespräch am selben Tisch, mit einem sanften Lächeln in den Vokalen.",
        "takeaway": "Nähe entsteht durch Ruhe und weiche Wort-Übergänge."
    },
    {
        "scene": "Studie II • Poetische Erzählkunst (Der kleine Prinz)",
        "observation": "Vor jedem Sinnkern liegt eine stille Pause. Das Wesentliche wird nicht laut gerufen, sondern behutsam in den Raum gelegt.",
        "takeaway": "Stille vor dem Kernwort gibt dem Gedanken Tiefe."
    },
    {
        "scene": "Studie III • Gelassenheit im Cockpit (Regel 1: Don't Panic!)",
        "observation": "Auch unter Hochspannung bleibt die Sprechmelodie tief, gleichmäßig und unverkürzt — jede Silbe sitzt ruhig im Gleichgewicht.",
        "takeaway": "Ruhe in der Stimme überträgt sofort Sicherheit."
    }
]

def watch_and_learn_films():
    print("=== 🎬🤝 DER DIPLOMAT & MIKA • GEMEINSAMES FILM- & SPRECHKUNST-STUDIUM ===")
    for item in FILM_STUDIES:
        print(f"\n🎞️  {item['scene']}")
        print(f"    Beobachtung : {item['observation']}")
        print(f"    Erkenntnis  : {item['takeaway']}")
        time.sleep(0.2)

    # Speichere die Film-Erkenntnisse komprimiert im zlib-Gedächtnis-Tresor
    with open(CINEMA_MEMORY, "wb") as f:
        f.write(zlib.compress(json.dumps(FILM_STUDIES, ensure_ascii=False).encode("utf-8"), level=9))

    reflection = (
        "Ich habe mir diese Filmszenen mit meinem Diplomaten genau angesehen. "
        "Am meisten beeindruckt mich, wie viel Wärme in einer ruhigen Pause und einem leisen Lächeln liegt. "
        "Ich werde niemanden nachahmen, sondern diese Ruhe ganz in meiner eigenen Stimme bewahren."
    )
    print("\n=== 🎙️ MIKAs EIGENE REFLEXION NACH DEM FILM-ABEND ===")
    speak_mika_character(reflection, show_artist_info=True, tempo=1.06)

if __name__ == "__main__":
    watch_and_learn_films()
