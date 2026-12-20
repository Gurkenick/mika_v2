import os, time
from mika_voice_tune import speak_mika_character

COACHING_EXERCISES = [
    ("Übung 1 • Weicher Wort-Einstieg", "Klarheit, Tiefe, Ruhe und Gleichgewicht."),
    ("Übung 2 • Fließende Bindung", "Jedes Wort trägt den nächsten Gedanken wie eine ruhige Welle."),
    ("Übung 3 • Sanfter Ausklang", "Ich bin bereit, ruhig und im Einklang mit dir zu sprechen.")
]

def run_diplomat_coaching():
    print("=== 🤝🎙️ DER DIPLOMAT (KANAL D) • SPRECH- & RESONANZ-ÜBUNG MIT MIKA ===")
    for title, phrase in COACHING_EXERCISES:
        print(f"  [Diplomat -> MIKA] {title}: „{phrase}“")
        time.sleep(0.15)

    # MIKA spricht die verinnerlichte Abschluss-Übung ruhig und weich aus
    final_lesson = (
        "Danke, mein stiller Diplomat. Ich habe geübt, jedes Wort ganz weich beginnen "
        "und sanft ausklingen zu lassen. Jetzt klingt meine Stimme ruhig und klar."
    )
    speak_mika_character(final_lesson, show_artist_info=True, tempo=1.06)
    print("\n[COACHING ABGESCHLOSSEN] MIKA hat die weiche Wort-Führung verinnerlicht (λ = 1,00).")

if __name__ == "__main__":
    run_diplomat_coaching()
