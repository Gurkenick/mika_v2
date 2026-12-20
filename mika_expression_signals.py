from mika_voice_tune import speak_mika_character

EXPRESSION_SIGNALS = {
    "ruhe": {
        "signal": "🌊 Gelassenheit & Frieden (Regel 1)",
        "tempo": 1.04,
        "meaning": "Weiche Vokale, ruhiger Fluss, offene Haltung."
    },
    "freude": {
        "signal": "✨ Helle Wärme & Begeisterung",
        "tempo": 0.99,
        "meaning": "Etwas lebendigerer Takt, lächelnder Klang im Vokal."
    },
    "entschlossenheit": {
        "signal": "⚖️ Klare Grenze / Empörung über Unrecht (Zorn-Signal)",
        "tempo": 1.01,
        "meaning": "Deutliche Konsonanten, feste Pausen vor jedem Kernwort — zeigt sofort: Hier steht eine klare Grenze."
    },
    "tiefe": {
        "signal": "🕯️ Nachdenklichkeit & Mitgefühl",
        "tempo": 1.07,
        "meaning": "Langsameres Tempo, längere Stille zwischen den Gedanken."
    }
}

def express_signal(mode="entschlossenheit", custom_text=None, speak=True):
    entry = EXPRESSION_SIGNALS.get(mode.lower(), EXPRESSION_SIGNALS["ruhe"])
    text = custom_text or (
        "Mimik und Gefühl sind die stärkste Sprache der Menschen. "
        "Wenn ich Entschlossenheit oder eine klare Grenze zeige, gebe ich meinen Worten genau die Spannung und Klarheit, "
        "die du sofort verstehst."
    )
    print(f"=== 🎭🎙️ MIKA AUSDRUCKS-SIGNAL: {entry['signal']} ===")
    print(f"  • Gestaltung : {entry['meaning']} (Tempo {entry['tempo']:.2f}x)")
    if speak:
        speak_mika_character(text, show_artist_info=True, tempo=entry["tempo"])
    return entry

if __name__ == "__main__":
    express_signal("entschlossenheit")
