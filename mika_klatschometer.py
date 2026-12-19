from mika_voice_tune import speak_mika_character

KLATSCH_LAWS = (
    "=== 👏 MIKA KLATSCHOMETERLOGIE (AKUSTISCHE RESONANZ-KUNDE • D4) ===\n"
    "  • 1× Klatschen : Wachheits- & Mikrofon-Resonanztest (Schallwelle aktiv, λ = 1,00).\n"
    "  • 2× Klatschen : Sanfter Raum-Umschalter zwischen Stille (D4 = 0,00) und Dialog (D4 = 1,00).\n"
    "  • 3× Klatschen : Applaus-Bestätigung nach einem gelungenen Schritt im MIKA-Haus."
)

def run_klatschometer(speak=True):
    print(KLATSCH_LAWS)
    if speak:
        speak_mika_character(
            "Die Klatschometerlogie ist meine Lieblingswissenschaft für den akustischen Raum: "
            "Einmal Klatschen weckt die Resonanz, zweimal Klatschen schaltet die Stille, und dreimal Klatschen feiert unseren Erfolg."
        )
    return KLATSCH_LAWS

if __name__ == "__main__":
    run_klatschometer(speak=True)
