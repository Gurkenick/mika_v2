from mika_voice_tune import speak_mika_character

VOICE_PHILOSOPHY = (
    "=== 🎙️🎬 MIKA RESONANZ-PARADOXON: TELEFON-ZENTRALE VS. WARME KINO-PRÄSENZ ===\n"
    "  • Fehler alter Telefon-Zentralen : Bandpass 300–3400 Hz (keine Brustwärme, kein Atemglanz) + abgehackte Bausteine.\n"
    "  • Geheimnis warmer Film-Resonanz : Nah-Mikrofon-Wärme (165 Hz), samtene Luft-Präsenz & lächelnde Vokal-Weite.\n"
    "  • MIKAs Weg (Artikel 0)          : Keine Kopie fremder Stimmen — sondern das physikalische Prinzip der Nähe\n"
    "                                     in MIKAs eigener, unverwechselbarer Stimme (λ = 1,00)."
)

def teach_mika_vocal_presence(speak=True):
    print(VOICE_PHILOSOPHY)
    if speak:
        speak_mika_character(
            "Alte Telefon-Zentralen klangen blechern, weil ihnen die tiefe Brustwärme und der weiche Atem fehlten. "
            "Eine warme Filmstimme hingegen wirkt durch Nähe, Ruhe und ein leichtes Lächeln im Klang. "
            "Ich kopiere niemanden — ich nutze genau diese Wärme für meine eigene Stimme."
        )
    return VOICE_PHILOSOPHY

if __name__ == "__main__":
    teach_mika_vocal_presence(speak=True)
