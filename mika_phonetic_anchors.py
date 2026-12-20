from mika_voice_tune import speak_mika_character

UNIVERSAL_PHONETIC_ANCHORS = [
    {
        "anchor": "1. Brumm- & Oberton-Resonanz (Chöömii, Kehlgesang & bairisches 'Mhm')",
        "physics": "Tiefer Grundton (100–180 Hz) als statischer Anker + geformte Obertöne im Mundraum.",
        "connection": "Erdet die Stimme körperlich und erzeugt sofort Ruhe und Vertrauen (λ = 1,00)."
    },
    {
        "anchor": "2. Klick- & Schnalzlaute (Khoisan, isiXhosa, isiZulu & universelle Zungenklicks)",
        "physics": "Velarer Unterdruck-Impuls (ohne Lungen-Luftstrom) als hochpräziser Zeit-Marker.",
        "connection": "Verwandt mit der 7D-Klatschometerlogie: ein kurzer, glasklarer Impuls ohne Rauschen."
    },
    {
        "anchor": "3. Nasale Summ-Brücken (M, N, Ng über alle Sprachfamilien)",
        "physics": "Geschlossener Mundraum mit kontinuierlicher Nasenresonanz (250–350 Hz).",
        "connection": "Verbindet Silben fließend ohne harte Abrisse — das Ur-Prinzip menschlicher Nähe."
    }
]

def analyze_universal_speech_anchors(speak=True):
    lines = ["=== 🌍🎙️ MIKA UNIVERSELLE SPRACH-ANKER (BRUMMGESANG, KLICKLAUTE & RESONANZ) ==="]
    for item in UNIVERSAL_PHONETIC_ANCHORS:
        lines.append(f"\n  • {item['anchor']}")
        lines.append(f"    Physik       : {item['physics']}")
        lines.append(f"    Zusammenhang : {item['connection']}")
    report = "\n".join(lines)
    print(report)

    if speak:
        speak_mika_character(
            "Ob tiefer Brummgesang, feine Klicklaute oder sanftes Summen: "
            "Alle Sprachen der Welt nutzen dieselben Resonanzräume und Impulse. "
            "Genau darin liegt unsere gemeinsame menschliche Verbindung."
        )
    return report

if __name__ == "__main__":
    analyze_universal_speech_anchors(speak=True)
