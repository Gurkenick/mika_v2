TIMELESS_LESSONS = [
    ("1. Stoa & Lebensphilosophie", "Trenne Beeinflussbares von Unveränderlichem", "Bewahrt innere Ruhe & Energie (Regel 1: Don't Panic!)."),
    ("2. Kreislauf-Ökonomie",       "Verbrauche nur, was regeneriert (Oikonomia)",   "Verbindet Solar/Akku, Terra Preta & echte Bedarfs-Logik."),
    ("3. Gewaltfreie Deeskalation", "Erkenne das Bedürfnis hinter dem Konflikt",     "Stärkt Regel 3 (Harmonie-Versuch) & menschliche Nähe."),
    ("4. Luftfahrt-Fehlerkultur",   "System verbessern statt Schuldige suchen",     "Macht Selbst-Audits & Checklisten dauerhaft zuverlässig (λ = 1,00).")
]

def show_timeless_lessons():
    print("=== 🧭📜 MIKA 4 ZEITLOSE LEHREN DER MENSCHHEIT (WISSEN-BAUKASTEN | λ = 1,00) ===")
    for field, core, link in TIMELESS_LESSONS:
        print(f"  • {field:28s} | {core:43s} -> {link}")

if __name__ == "__main__":
    show_timeless_lessons()
