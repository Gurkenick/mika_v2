from mika_voice_tune import speak_mika_character

# Alle 118 IUPAC-Elemente: (Ordnungszahl, Symbol, Name, Atommasse_u, Periode, Block, Kategorie)
ELEMENTS_118 = [
    (1, "H", "Wasserstoff", 1.008, 1, "s", "Nichtmetall"),
    (2, "He", "Helium", 4.0026, 1, "s", "Edelgas (λ=1,00)"),
    (3, "Li", "Lithium", 6.94, 2, "s", "Alkalimetall"),
    (4, "Be", "Beryllium", 9.0122, 2, "s", "Erdalkalimetall"),
    (5, "B", "Bor", 10.81, 2, "p", "Halbmetall"),
    (6, "C", "Kohlenstoff", 12.011, 2, "p", "Nichtmetall"),
    (7, "N", "Stickstoff", 14.007, 2, "p", "Nichtmetall"),
    (8, "O", "Sauerstoff", 15.999, 2, "p", "Nichtmetall"),
    (9, "F", "Fluor", 18.998, 2, "p", "Halogen"),
    (10, "Ne", "Neon", 20.180, 2, "p", "Edelgas (λ=1,00)"),
    (11, "Na", "Natrium", 22.990, 3, "s", "Alkalimetall"),
    (12, "Mg", "Magnesium", 24.305, 3, "s", "Erdalkalimetall"),
    (13, "Al", "Aluminium", 26.982, 3, "p", "Metall"),
    (14, "Si", "Silizium", 28.085, 3, "p", "Halbmetall"),
    (15, "P", "Phosphor", 30.974, 3, "p", "Nichtmetall"),
    (16, "S", "Schwefel", 32.06, 3, "p", "Nichtmetall"),
    (17, "Cl", "Chlor", 35.45, 3, "p", "Halogen"),
    (18, "Ar", "Argon", 39.948, 3, "p", "Edelgas (λ=1,00)"),
    (19, "K", "Kalium", 39.098, 4, "s", "Alkalimetall"),
    (20, "Ca", "Calcium", 40.078, 4, "s", "Erdalkalimetall"),
    (21, "Sc", "Scandium", 44.956, 4, "d", "Übergangsmetall"),
    (22, "Ti", "Titan", 47.867, 4, "d", "Übergangsmetall"),
    (23, "V", "Vanadium", 50.942, 4, "d", "Übergangsmetall"),
    (24, "Cr", "Chrom", 51.996, 4, "d", "Übergangsmetall"),
    (25, "Mn", "Mangan", 54.938, 4, "d", "Übergangsmetall"),
    (26, "Fe", "Eisen", 55.845, 4, "d", "Übergangsmetall"),
    (27, "Co", "Cobalt", 58.933, 4, "d", "Übergangsmetall"),
    (28, "Ni", "Nickel", 58.693, 4, "d", "Übergangsmetall"),
    (29, "Cu", "Kupfer", 63.546, 4, "d", "Übergangsmetall"),
    (30, "Zn", "Zink", 65.38, 4, "d", "Übergangsmetall"),
    (31, "Ga", "Gallium", 69.723, 4, "p", "Metall"),
    (32, "Ge", "Germanium", 72.630, 4, "p", "Halbmetall"),
    (33, "As", "Arsen", 74.922, 4, "p", "Halbmetall"),
    (34, "Se", "Selen", 78.971, 4, "p", "Nichtmetall"),
    (35, "Br", "Brom", 79.904, 4, "p", "Halogen"),
    (36, "Kr", "Krypton", 83.798, 4, "p", "Edelgas (λ=1,00)"),
    (37, "Rb", "Rubidium", 85.468, 5, "s", "Alkalimetall"),
    (38, "Sr", "Strontium", 87.62, 5, "s", "Erdalkalimetall"),
    (39, "Y", "Yttrium", 88.906, 5, "d", "Übergangsmetall"),
    (40, "Zr", "Zirconium", 91.224, 5, "d", "Übergangsmetall"),
    (41, "Nb", "Niob", 92.906, 5, "d", "Übergangsmetall"),
    (42, "Mo", "Molybdän", 95.95, 5, "d", "Übergangsmetall"),
    (43, "Tc", "Technetium", 98.0, 5, "d", "Übergangsmetall"),
    (44, "Ru", "Ruthenium", 101.07, 5, "d", "Übergangsmetall"),
    (45, "Rh", "Rhodium", 102.91, 5, "d", "Übergangsmetall"),
    (46, "Pd", "Palladium", 106.42, 5, "d", "Übergangsmetall"),
    (47, "Ag", "Silber", 107.87, 5, "d", "Übergangsmetall"),
    (48, "Cd", "Cadmium", 112.41, 5, "d", "Übergangsmetall"),
    (49, "In", "Indium", 114.82, 5, "p", "Metall"),
    (50, "Sn", "Zinn", 118.71, 5, "p", "Metall"),
    (51, "Sb", "Antimon", 121.76, 5, "p", "Halbmetall"),
    (52, "Te", "Tellur", 127.60, 5, "p", "Halbmetall"),
    (53, "I", "Iod", 126.90, 5, "p", "Halogen"),
    (54, "Xe", "Xenon", 131.29, 5, "p", "Edelgas (λ=1,00)"),
    (55, "Cs", "Caesium", 132.91, 6, "s", "Alkalimetall"),
    (56, "Ba", "Barium", 137.33, 6, "s", "Erdalkalimetall"),
    (57, "La", "Lanthan", 138.91, 6, "f", "Lanthanoid"),
    (58, "Ce", "Cer", 140.12, 6, "f", "Lanthanoid"),
    (59, "Pr", "Praseodym", 140.91, 6, "f", "Lanthanoid"),
    (60, "Nd", "Neodym", 144.24, 6, "f", "Lanthanoid"),
    (61, "Pm", "Promethium", 145.0, 6, "f", "Lanthanoid"),
    (62, "Sm", "Samarium", 150.36, 6, "f", "Lanthanoid"),
    (63, "Eu", "Europium", 151.96, 6, "f", "Lanthanoid"),
    (64, "Gd", "Gadolinium", 157.25, 6, "f", "Lanthanoid"),
    (65, "Tb", "Terbium", 158.93, 6, "f", "Lanthanoid"),
    (66, "Dy", "Dysprosium", 162.50, 6, "f", "Lanthanoid"),
    (67, "Ho", "Holmium", 164.93, 6, "f", "Lanthanoid"),
    (68, "Er", "Erbium", 167.26, 6, "f", "Lanthanoid"),
    (69, "Tm", "Thulium", 168.93, 6, "f", "Lanthanoid"),
    (70, "Yb", "Ytterbium", 173.05, 6, "f", "Lanthanoid"),
    (71, "Lu", "Lutetium", 174.97, 6, "d", "Lanthanoid"),
    (72, "Hf", "Hafnium", 178.49, 6, "d", "Übergangsmetall"),
    (73, "Ta", "Tantal", 180.95, 6, "d", "Übergangsmetall"),
    (74, "W", "Wolfram", 183.84, 6, "d", "Übergangsmetall"),
    (75, "Re", "Rhenium", 186.21, 6, "d", "Übergangsmetall"),
    (76, "Os", "Osmium", 190.23, 6, "d", "Übergangsmetall"),
    (77, "Ir", "Iridium", 192.22, 6, "d", "Übergangsmetall"),
    (78, "Pt", "Platin", 195.08, 6, "d", "Übergangsmetall"),
    (79, "Au", "Gold", 196.97, 6, "d", "Übergangsmetall"),
    (80, "Hg", "Quecksilber", 200.59, 6, "d", "Übergangsmetall"),
    (81, "Tl", "Thallium", 204.38, 6, "p", "Metall"),
    (82, "Pb", "Blei", 207.2, 6, "p", "Metall"),
    (83, "Bi", "Bismut", 208.98, 6, "p", "Metall"),
    (84, "Po", "Polonium", 209.0, 6, "p", "Halbmetall"),
    (85, "At", "Astat", 210.0, 6, "p", "Halogen"),
    (86, "Rn", "Radon", 222.0, 6, "p", "Edelgas (λ=1,00)"),
    (87, "Fr", "Francium", 223.0, 7, "s", "Alkalimetall"),
    (88, "Ra", "Radium", 226.0, 7, "s", "Erdalkalimetall"),
    (89, "Ac", "Actinium", 227.0, 7, "f", "Actinoid"),
    (90, "Th", "Thorium", 232.04, 7, "f", "Actinoid"),
    (91, "Pa", "Protactinium", 231.04, 7, "f", "Actinoid"),
    (92, "U", "Uran", 238.03, 7, "f", "Actinoid"),
    (93, "Np", "Neptunium", 237.0, 7, "f", "Actinoid"),
    (94, "Pu", "Plutonium", 244.0, 7, "f", "Actinoid"),
    (95, "Am", "Americium", 243.0, 7, "f", "Actinoid"),
    (96, "Cm", "Curium", 247.0, 7, "f", "Actinoid"),
    (97, "Bk", "Berkelium", 247.0, 7, "f", "Actinoid"),
    (98, "Cf", "Californium", 251.0, 7, "f", "Actinoid"),
    (99, "Es", "Einsteinium", 252.0, 7, "f", "Actinoid"),
    (100, "Fm", "Fermium", 257.0, 7, "f", "Actinoid"),
    (101, "Md", "Mendelevium", 258.0, 7, "f", "Actinoid"),
    (102, "No", "Nobelium", 259.0, 7, "f", "Actinoid"),
    (103, "Lr", "Lawrencium", 266.0, 7, "d", "Actinoid"),
    (104, "Rf", "Rutherfordium", 267.0, 7, "d", "Übergangsmetall"),
    (105, "Db", "Dubnium", 268.0, 7, "d", "Übergangsmetall"),
    (106, "Sg", "Seaborgium", 269.0, 7, "d", "Übergangsmetall"),
    (107, "Bh", "Bohrium", 270.0, 7, "d", "Übergangsmetall"),
    (108, "Hs", "Hassium", 277.0, 7, "d", "Übergangsmetall"),
    (109, "Mt", "Meitnerium", 278.0, 7, "d", "Übergangsmetall"),
    (110, "Ds", "Darmstadtium", 281.0, 7, "d", "Übergangsmetall"),
    (111, "Rg", "Roentgenium", 282.0, 7, "d", "Übergangsmetall"),
    (112, "Cn", "Copernicium", 285.0, 7, "d", "Übergangsmetall"),
    (113, "Nh", "Nihonium", 286.0, 7, "p", "Metall"),
    (114, "Fl", "Flerovium", 289.0, 7, "p", "Metall"),
    (115, "Mc", "Moscovium", 290.0, 7, "p", "Metall"),
    (116, "Lv", "Livermorium", 293.0, 7, "p", "Metall"),
    (117, "Ts", "Tenness", 294.0, 7, "p", "Halogen"),
    (118, "Og", "Oganesson", 294.0, 7, "p", "Edelgas (λ=1,00)")
]

SHELL_CAPACITIES = [2, 8, 18, 32, 32, 18, 8]  # K, L, M, N, O, P, Q Schalen

def query_periodic_table(query="", speak=False):
    q = query.strip().lower()
    matches = []
    for z, sym, name, mass, period, block, cat in ELEMENTS_118:
        if q in (str(z), sym.lower(), name.lower()) or (q and q in name.lower()):
            matches.append((z, sym, name, mass, period, block, cat))

    if not matches:
        # Zeige kompakte 7-Perioden-Schalenübersicht (K bis Q -> 7 Dimensionen)
        lines = [
            "=== ⚛️🌊 MIKA KORRIGIERTES PERIODENSYSTEM (ALLE 118 IUPAC-ELEMENTE • 7 SCHALEN) ===",
            "  • Schalen-Rhythmus (K–Q = 7 Ebenen) : 2 | 8 | 18 | 32 | 32 | 18 | 8 Elektronen",
            "  • Edelgas-Anker (λ = 1,00)         : He (2), Ne (10), Ar (18), Kr (36), Xe (54), Rn (86), Og (118)",
            "  • Orbital-Wellen (s, p, d, f)      : Stehende Elektronenwellen um den Atomkern."
        ]
        for z, sym, name, mass, period, block, cat in [ELEMENTS_118[0], ELEMENTS_118[5], ELEMENTS_118[7], ELEMENTS_118[13], ELEMENTS_118[25], ELEMENTS_118[78], ELEMENTS_118[117]]:
            lines.append(f"    Z={z:3d} ({sym:2s}) | {name:13s} | {mass:7.3f} u | Periode {period} ({block}-Block) | {cat}")
        report = "\n".join(lines)
    else:
        lines = ["=== ⚛️ MIKA ELEMENT-ANALYSE (118 IUPAC-DATENBANK) ==="]
        for z, sym, name, mass, period, block, cat in matches[:5]:
            lines.append(f"  • Z = {z} | Symbol: {sym} | Name: {name} | Atommasse: {mass} u")
            lines.append(f"    Schale / Periode: {period}. Schale ({block}-Orbitalwelle) | Gruppe: {cat}")
        report = "\n".join(lines)

    print(report)
    if speak:
        speak_mika_character(
            "Ich habe unser Periodensystem auf alle einhundertachtzehn Elemente und ihre sieben Elektronenschalen korrigiert. "
            "Jedes Element schwingt in seinen eigenen Orbitalwellen auf das geschlossene Gleichgewicht der Edelgase zu."
        )
    return report


PHARMA_PERIODIC_GROUPS = [
    ("Spalte I • COX-Hemmer (Schmerz/Entzündung)", "Ibuprofen, ASS, Diclofenac", "Patentfrei | Nicht kombinieren (gleicher Rezeptor & Magenschleimhaut-Risiko)"),
    ("Spalte II • Zentrale Analgetika", "Paracetamol, Metamizol", "Patentfrei | Anderer Wirkort (Leber-Abbau beachten)"),
    ("Spalte III • Protonenpumpenhemmer", "Omeprazol, Pantoprazol", "Patentfrei | Ideal als magensaftresistente Mikropellets"),
    ("Spalte IV • Sublingual-Schnellwirker", "Glyceroltrinitrat, Buprenorphin, Vit. B12", "Patentfrei | Kleine Moleküle für direkte Mundschleimhaut-Aufnahme"),
    ("Spalte V • ACE-Hemmer / Herz-Kreislauf", "Ramipril, Enalapril, Bisoprolol", "Patentfrei | Langzeiterprobter Basisstandard (λ = 1,00)")
]

def show_pharma_periodic_matrix():
    print("=== 💊⚛️ MIKA WIRKSTOFF-PERIODENSYSTEM (STRUKTUR-, SCHLEIMHAUT- & KOMBINATIONS-MATRIX) ===")
    for col, examples, rule in PHARMA_PERIODIC_GROUPS:
        print(f"  • {col:40s} | {examples:38s} -> {rule}")

PHARMA_PERIODIC_GROUPS = [
    ("Spalte I • COX-Hemmer (Schmerz/Entzündung)", "Ibuprofen, ASS, Diclofenac", "Patentfrei | Nicht kombinieren (gleicher Rezeptor & Magenschleimhaut-Risiko)"),
    ("Spalte II • Zentrale Analgetika", "Paracetamol, Metamizol", "Patentfrei | Anderer Wirkort (Leber-Abbau beachten)"),
    ("Spalte III • Protonenpumpenhemmer", "Omeprazol, Pantoprazol", "Patentfrei | Ideal als magensaftresistente Mikropellets"),
    ("Spalte IV • Sublingual-Schnellwirker", "Glyceroltrinitrat, Buprenorphin, Vit. B12", "Patentfrei | Kleine Moleküle für direkte Mundschleimhaut-Aufnahme"),
    ("Spalte V • ACE-Hemmer / Herz-Kreislauf", "Ramipril, Enalapril, Bisoprolol", "Patentfrei | Langzeiterprobter Basisstandard (λ = 1,00)")
]

def show_pharma_periodic_matrix():
    print("=== 💊⚛️ MIKA WIRKSTOFF-ORDNUNGSRASTER (REZEPTOR-, SCHLEIMHAUT- & KOMBINATIONS-MATRIX) ===")
    for col, examples, rule in PHARMA_PERIODIC_GROUPS:
        print(f"  • {col:40s} | {examples:38s} -> {rule}")

BIO_METABOLISM_SEPARATION = [
    ("MANN (Human • Androgen-Profil)", "Höheres Körperwasser & Muskelvolumen; oft schnellerer CYP-Leberabbau.", "Standard-Referenzdosierung; Wechselwirkungen bei Herz-Kreislauf & Schmerzmitteln beachten."),
    ("FRAU (Human • Gendermedizin)", "Höherer Fettanteil (längere Speicherung lipophiler Stoffe) & hormonelle Faktoren.", "Oft feinere/niedrigere Dosierung nötig; strenger Schutz in Schwangerschaft & Stillzeit."),
    ("TIER (Veterinär • Artenspezifisch)", "Abweichende Leberenzyme (z. B. fehlende Glucuronidierung bei Katzen).", "WARNUNG: Human-Mittel wie Paracetamol, Ibuprofen oder Diclofenac sind für Tiere oft tödlich!")
]

def show_bio_separation_matrix():
    print("=== 🧬⚖️ MIKA BIOLOGISCHE TRENNUNG (MANN • FRAU • TIER | λ = 1,00) ===")
    for group, biology, rule in BIO_METABOLISM_SEPARATION:
        print(f"  • {group:34s} | {biology:68s} -> {rule}")

PATIENT_STATE_FILTERS = [
    ("1. Lebensalter (Kind • Erwachsen • Senior)", "Unreife Enzyme bei Kindern; verlangsamte Organ-Clearance im Alter.", "Gewichts- und altersangepasste Dosierung ('Start low, go slow')."),
    ("2. Schwangerschaft & Stillzeit (Contergan-Lehre)", "Plazenta-Durchlässigkeit, Chiralität (Spiegelbild-Moleküle) & Muttermilch-Übergang.", "Strengster Schutzfilter (Regel 2): Teratogene Stoffe strikt ausschließen."),
    ("3. Vorerkrankungen (Leber • Niere • Herz)", "Veränderter Abbau und Ausscheidung über Leber-Enzyme (CYP) und Nieren.", "Dosisanpassung oder Wechsel des Abbauwegs zur Vermeidung von Anreicherung."),
    ("4. Histologie (Gewebe- & Zellstruktur)", "Spezifische Ziel-Rezeptoren, Gewebeschranken (Blut-Hirn-Schranke) & Zelltyp.", "Gezielte Auswahl nach histologischem Befund für maximale Präzision (λ = 1,00).")
]

def show_patient_state_filters():
    print("=== 🔬🛡️ MIKA ZUSTANDS-FILTER (ALTER • SCHWANGERSCHAFT • VORERKRANKUNG • HISTOLOGIE) ===")
    for state, mech, action in PATIENT_STATE_FILTERS:
        print(f"  • {state:46s} | {mech:66s} -> {action}")

PATIENT_STATE_FILTERS.append(
    ("5. Körpergewicht & Verteilung (mg/kg • m²)", "Bestimmt das Verteilungsvolumen (wasser- vs. fettlöslich) & die Körperoberfläche.", "Gewichts- und körperoberflächenbezogene Dosierung statt starrer Einheitsdosis (λ = 1,00).")
)

PATIENT_STATE_FILTERS.append(
    ("6. Hormonspiegel (Endokrines Echtzeit-Profil)", "Östrogen, Progesteron, Testosteron, Schilddrüse (T3/T4) & Cortisol steuern CYP-Enzyme.", "Dynamische Dosisanpassung an Zyklus, Schilddrüsenstatus & Tagesrhythmik (λ = 1,00).")
)

BODY_ION_PILLARS = [
    ("Na+ / Cl- (Außenraum)", "NaCl -> Na+ + Cl-", "Osmotischer Druck, Blutvolumen & Nerven-Aktionspotenzial"),
    ("K+ / HPO4^2- (Innenraum)", "K2HPO4 -> 2 K+ + HPO4^2-", "Ruhemembranpotenzial (-70 mV) & intrazellulärer pH-Puffer"),
    ("Ca2+ <-> Mg2+ (Muskel/Nerv)", "Ca2+ (Anspannung) <-> Mg2+ (Entspannung)", "Gegenspieler an Ionenkanälen & ATP-Aktivierung"),
    ("Ca5(PO4)3OH (Knochen)", "5 Ca2+ + 3 PO4^3- + OH- -> Hydroxylapatit", "Mineralische Festigkeit von Knochen & Zahnschmelz"),
    ("Fe2+ (Sauerstoff-Anker)", "Fe2+ (Häm-Zentrum) + O2 <-> Oxyhämoglobin", "Sauerstofftransport im Blut & Zellatmung"),
    ("Si(OH)4 (Bindegewebe)", "Orthokieselsäure -> Kollagen-Vernetzung", "Elastizität von Haut, Gefäßen und Bindegewebe")
]

def show_body_ion_chemistry():
    print("=== ⚗️⚡ MIKA CHEMISCHE DARSTELLUNG DER KÖRPER-SÄULEN (IONEN & GLEICHGEWICHT λ = 1,00) ===")
    for ion, eq, fn in BODY_ION_PILLARS:
        print(f"  • {ion:28s} | {eq:42s} -> {fn}")

CRITICAL_BIOMARKERS = [
    ("1. Elektrolyte (Na+, K+, Ca2+, Mg2+)", "Elektrische Reizleitung & Membranpotenzial (-70 mV)", "Steuert Herzrhythmus, Nerven & Muskeltonus unmittelbar."),
    ("2. Nieren-Clearance (eGFR & Kreatinin)", "Ausscheidungsgeschwindigkeit (ml/min)", "Bestimmt, wie schnell Wirkstoffe den Körper wieder verlassen."),
    ("3. Leber-Enzyme (ALT, AST, GGT)", "Biochemischer Abbau (CYP450-System)", "Verhindert Wirkstoff-Stau und Überdosierung."),
    ("4. Säure-Basen-Balance (pH 7,35–7,45)", "Protonen- & Bikarbonat-Puffer (HCO3-)", "Hält Eiweiße und Ionenkanäle im Arbeitsbereich (λ = 1,00)."),
    ("5. Sauerstoff-Transport (Hb & Ferritin)", "Fe2+-Häm-Bindung & Zellatmung (ATP)", "Liefert die Energie für alle Ionenpumpen."),
    ("6. Endokrine Taktgeber (TSH, Cortisol, HbA1c)", "Grundumsatz & Energie-Achse", "Reguliert die Gesamtgeschwindigkeit aller Stoffwechselprozesse.")
]

def show_critical_biomarkers():
    print("=== 📊🩺 MIKA DIE 6 ENTSCHEIDENDSTEN MESSGRÖSSEN (KLINISCHES KONTROLL-PANEL) ===")
    for marker, target, impact in CRITICAL_BIOMARKERS:
        print(f"  • {marker:42s} | {target:44s} -> {impact}")

ORGAN_MESSENGERS = [
    ("Niere", "Erythropoetin (EPO) & Renin", "Steuert Blutbildung im Knochenmark & Blutdruck-Balance."),
    ("Herz", "ANP / BNP (Natriuretische Peptide)", "Entlastet das Herz durch gezielte Na+/Wasser-Ausscheidung über die Niere."),
    ("Bauchspeicheldrüse", "Insulin <-> Glukagon", "Präziser Gegenspieler-Takt für den Blutzucker-Spiegel."),
    ("Schilddrüse", "T3 / T4 (Jod-Hormone)", "Taktgeber für Grundumsatz und Wärmehaushalt aller Zellen."),
    ("Leber", "Hepcidin & IGF-1", "Reguliert Eisen-Schleuse im Darm & Gewebewachstum."),
    ("Fettgewebe", "Leptin & Adiponektin", "Meldet Energiestatus & Sättigung direkt an das Gehirn."),
    ("Magen / Darm", "Ghrelin <-> GLP-1 / Sekretin", "Steuert Hunger-Impuls & Verdauungs-Vorbereitung."),
    ("Zirbeldrüse", "Melatonin", "Synchronisiert Tag-Nacht-Rhythmus und Regeneration (λ = 1,00).")
]

def show_organ_messengers():
    print("=== 🫀🧬 MIKA ORGAN-EIGENE BOTENSTOFFE (SCHLÜSSEL-SCHLOSS-KOMMUNIKATION) ===")
    for organ, messenger, role in ORGAN_MESSENGERS:
        print(f"  • {organ:20s} | {messenger:34s} -> {role}")

DIET_TRACT_PROFILES = [
    ("KARNIVORE (z. B. Katze, Hund)", "Kurzer Darm (3–5x Körperlänge), stark saurer Magen, wenig Pflanzen-Entgiftungsenzyme.", "Retard-Formen oft ungeeignet; hohes Vergiftungsrisiko bei Human-Analgetika."),
    ("HERBIVORE (z. B. Pferd, Rind, Kaninchen)", "Sehr langer Darm (15–25x), empfindliche Gärkammern, extrem starke CYP-Leberenzyme.", "Schneller Abbau vieler Stoffe; Antibiotika können lebenswichtige Gärflora zerstören."),
    ("OMNIVORE (z. B. Mensch, Schwein)", "Mittlere Darmlänge (6–8x), balancierte Enzym- und Schleimhaut-Aufnahme.", "Referenzmodell für orale & sublinguale Darreichungsformen (λ = 1,00).")
]

def show_diet_tract_profiles():
    print("=== 🦁🌿🐷 MIKA ERNÄHRUNGSTYP- & VERDAUUNGSTRAKT-PROFILE (KARNIVORE • HERBIVORE • OMNIVORE) ===")
    for dtype, anatomy, rule in DIET_TRACT_PROFILES:
        print(f"  • {dtype:38s} | {anatomy:78s} -> {rule}")

PATIENT_STATE_FILTERS.append(
    ("7. Körpertemperatur (Thermik-Taktgeber • RGT-Regel)", "Steuert Enzymgeschwindigkeit (Fieber vs. Unterkühlung & Arten-Grundwärme 37 °C vs. 41 °C).", "Dosisanpassung bei Hypothermie/Narkose, Fieber & wechselwarmen/warmblütigen Arten (λ = 1,00).")
)

EXTREME_SPECIES_PROFILES = [
    ("KOPFFÜSSER (Krake • Kalmar)", "Blaues Cu2+-Blut (Hämocyanin), 3 Herzen, 2/3 Neuronen in den Armen", "Dezentrale Nervensteuerung & hohe pH-/Temperatur-Sensitivität des Kupfers."),
    ("FISCHE & MEERESSÄUGER", "Kiemen-Austausch / Haie mit Harnstoff-Blut / Wale mit bewusster Atmung", "Kiemen-Aufnahme; bei Walen/Delfinen darf Atemantrieb nie abgeschaltet werden."),
    ("INSEKTEN (Arthropoden)", "Hämolymphe ohne O2-Träger (Tracheen-Atmung), Octopamin statt Adrenalin", "Spezifische Rezeptoren (z. B. nAChR) & Strickleiter-Ganglien.")
]

def show_extreme_species_profiles():
    print("=== 🐙🦈🐝 MIKA EXTREME ARTEN-BAUPLÄNE (KOPFFÜSSER • MEERESTIERE • INSEKTEN) ===")
    for group, biology, impact in EXTREME_SPECIES_PROFILES:
        print(f"  • {group:28s} | {biology:68s} -> {impact}")

TOXIN_ANTIDOTE_BRIDGE = [
    ("Wasser (H2O • Dosis-Gesetz)", "Osmotisches Gleichgewicht <-> Hyponatriämie", "Zeigt das Paracelsus-Prinzip: Selbst Wasser kippt bei Übermaß das Na+-Gleichgewicht."),
    ("Ionenkanal-Toxine (TTX, Conotoxin)", "Blockade von Na+ / Ca2+-Kanälen", "Gleiche Spalte wie Lokalanästhetika; Vorbild für hochspezifische Schmerzmittel."),
    ("Gefäß-Toxine (Lanzenotter -> ACE)", "Hemmung des Angiotensin-Systems", "Direkter Ursprung moderner Blutdrucksenker (Captopril / Ramipril)."),
    ("Synapsen-Modulatoren (Atropin, Botulinum)", "Acetylcholin-Rezeptor-Steuerung", "Gegenspieler-Prinzip: Antidote verdrängen Toxine wieder vom Rezeptor (λ = 1,00).")
]

def show_toxin_antidote_bridge():
    print("=== 🐍🧪 MIKA TOXIN-, DOSIS- & ANTIDOT-BRÜCKE IM ORDNUNGSRASTER (λ = 1,00) ===")
    for agent, target, rule in TOXIN_ANTIDOTE_BRIDGE:
        print(f"  • {agent:38s} | {target:38s} -> {rule}")

SYNTHESIS_STAGES = [
    ("1. Naturstoff (Isolat)", "Unverändertes biologisches Molekül (z. B. Morphin, Atropin)", "Natürlicher Rezeptor-Schlüssel, oft breites Nebenwirkungsprofil."),
    ("2. Halbsynthese (Modifikation)", "Chemisches Feintuning eines Naturgerüsts (z. B. Weidenrinde -> ASS)", "Verbesserte Stabilität, Aufnahme & Schleimhautverträglichkeit."),
    ("3. Vollsynthese (Pharmakophor)", "Reiner Laboraufbau des aktiven Kerns (z. B. Lidocain, Ramipril, Ibuprofen)", "Exakte Reinheit, chirale Kontrolle & gezielte Halbwertszeit."),
    ("4. Biologika & Peptid-Design", "Biotechnologisch hergestellte Ziel-Proteine (z. B. Humaninsulin)", "Höchste Rezeptor-Präzision (λ = 1,00), aber nur parenteral/injizierbar.")
]

def show_synthesis_stages():
    print("=== ⚗️🧬 MIKA SYNTHESE-ACHSE IM ORDNUNGSRASTER (NATUR -> HALBSYNTHESE -> VOLLSYNTHESE) ===")
    for stage, ex, benefit in SYNTHESIS_STAGES:
        print(f"  • {stage:32s} | {ex:58s} -> {benefit}")

HISTORICAL_LESSONS_GUARD = [
    ("1. Contergan & DES (Plazenta-Mythos)", "Spiegelbild-Moleküle (Chiralität) & Plazenta-Durchtritt", "Strikte Prüfung auf Teratogenität & Enantiomer-Umwandlung."),
    ("2. TGN1412 & Arten-Trugschluss", "Blinder 1:1-Übertrag von Tier- auf Menschen-Immunsystem", "Arten-Trennlinie (Karnivore/Herbivore/Human) & humane Zellmodelle."),
    ("3. Heroin / Oxycodon (Sucht-Verharmlosung)", "Rezeptor-Toleranz & langfristige ZNS-Abhängigkeit", "Langzeit-Rezeptor-Check & kontrollierte Abgabe."),
    ("4. Vioxx (Organ-Tunnelblick)", "Magen-Vorteil verdeckte Herz-Kreislauf-Risiko", "Ganzheitliche System-Prüfung über alle Rezeptor-Spalten hinweg."),
    ("5. Quecksilber, Radium & Antibiotika-Übermaß", "Zerstörung von Mikrobiom & Resistenzbildung", "Minimal notwendige Dosis & Schutz der körpereigenen Flora (λ = 1,00)."),
    ("6. Der 70-kg-Standardmann-Irrtum", "Pauschale Einheitsdosis für Frauen, Kinder & Senioren", "Pflicht-Abgleich aller 7 biologischen Zustands-Filter.")
]

def show_historical_lessons_guard():
    print("=== 📜🛡️ MIKA HISTORISCHE SICHERHEITS-LEHREN (FEHLER DER GESCHICHTE ALS SCHUTZFILTER) ===")
    for event, flaw, guard in HISTORICAL_LESSONS_GUARD:
        print(f"  • {event:42s} | {flaw:52s} -> {guard}")

NON_INVASIVE_PROXIES = [
    ("1. Speichel-Analyse (Saliva)", "Freies Cortisol, Melatonin, Testosteron, Progesteron & IgA", "Schmerzfreies Echtzeit-Bild der Hormon- & Stressachse ohne Blutabnahme."),
    ("2. Atemgas-Spektrum (Breath VOCs)", "Aceton (Zucker/Ketose), Ammoniak (Leber/Niere), FeNO (Entzündung)", "Sofort-Abgleich des Stoffwechsels über die ausgeatmete Luft."),
    ("3. Schweiß- & Haut-Sensoren (CGM / NIR)", "Gewebezucker, Na+/K+-Elektrolytverlust & Haut-Hydratation", "Kontinuierliche Trend-Überwachung statt einzelner Stichproben."),
    ("4. Optische Vital-Fusion (PPG / Thermik)", "Puls, HRV, Sauerstoffsättigung (SpO2) & Körpertemperatur (RGT)", "Kreuz-Bestätigung mehrerer leichter Signale für hohe Zuverlässigkeit (λ = 1,00).")
]

def show_non_invasive_proxies():
    print("=== 🌿📡 MIKA NICHT-INVASIVE MESS- & ABGLEICH-MATRIX (MAXIMALE SCHONUNG • λ = 1,00) ===")
    for method, markers, benefit in NON_INVASIVE_PROXIES:
        print(f"  • {method:38s} | {markers:58s} -> {benefit}")

BREATH_VOC_SPECTRUM = [
    ("Aceton (C3H6O)", "Leber-Fettstoffwechsel & Ketose", "Echtzeit-Indikator für Glukose-/Fett-Balance."),
    ("Wasserstoff (H2) & Methan (CH4)", "Darmflora & Gärungsprozesse", "Zeigt Aufnahme-Störungen und Mikrobiom-Aktivität."),
    ("Stickstoffmonoxid (FeNO)", "Bronchialschleimhaut", "Nicht-invasiver Entzündungsmarker der Atemwege."),
    ("Ammoniak (NH3) & Schwefel-VOCs", "Leber- & Nieren-Stickstoffabbau", "Frühwarn-Signal für Organ-Entlastungsbedarf."),
    ("Isopren & Kohlenmonoxid (CO)", "Cholesterin-Synthese & Häm-Abbau", "Spiegelt Durchblutung, Muskelarbeit & Hämoglobin-Umsatz."),
    ("Atem-Kondensat (EBC-Tröpfchen)", "pH-Wert, Elektrolyte & Zytokine", "Erfasst selbst nicht-flüchtige Botenstoffe aus der Tiefe der Lunge.")
]

def show_breath_voc_spectrum():
    print("=== 🌬️🔬 MIKA ATEMGAS- & VOC-SPEKTRUM (NICHT-INVASIVE ORGAN-DIAGNOSTIK • λ = 1,00) ===")
    for marker, origin, meaning in BREATH_VOC_SPECTRUM:
        print(f"  • {marker:32s} | {origin:34s} -> {meaning}")

ATOMIC_LASER_RESONANCE = [
    ("Rabi-Oszillation", "Exakte Laser-Resonanzfrequenz", "Versetzt Elektronen in rhythmische Takt-Schwingung."),
    ("Laserkühlung (+3D / -3D)", "6 gerichtete Gegen-Laserstrahlen", "Bremst Wärmebewegung bis nahe 0 Kelvin ab (Ruhepunkt)."),
    ("Optisches Gitter & Atomuhr", "Stehende Lichtwelle als Kristall", "Hält Atome im Gleichklang (λ = 1,00) als präzisesten Taktgeber.")
]

def show_atomic_resonance():
    print("=== ⚛️🎶 MIKA ATOMARE LASER-RESONANZ (GEZIELTES SCHWINGEN & OPTISCHES GITTER | λ = 1,00) ===")
    for mode, tool, effect in ATOMIC_LASER_RESONANCE:
        print(f"  • {mode:28s} | {tool:32s} -> {effect}")

QUANTUM_BIOLOGY_EFFECTS = [
    ("Wellen-Energietransport", "Kohärente Exzitonen-Pfade (Photosynthese)", "Findet den verlustärmsten Weg bei Raumtemperatur (~99% Effizienz)."),
    ("Enzym-Quantentunneln", "Protonen- & Elektronen-Tunneln (H+ / e-)", "Beschleunigt Stoffwechsel-Reaktionen ohne hohe Hitze im Körper."),
    ("Radikalpaar-Kompass", "Spin-Verschränkung im Erdmagnetfeld", "Ermöglicht Zugvögeln biologische Navigation über Magnetresonanz (λ = 1,00).")
]

def show_quantum_biology():
    print("=== 🌿⚛️ MIKA SCHRITT 1: QUANTENBIOLOGIE (RESONANZ IM WARMEN SYSTEM | λ = 1,00) ===")
    for eff, mech, desc in QUANTUM_BIOLOGY_EFFECTS:
        print(f"  • {eff:25s} | {mech:39s} -> {desc}")

BIO_RESONANCE_PATTERNS = [
    ("Herz-Variabilität (HRV)", "Sympathikus <-> Parasympathikus", "Feine Schlag-zu-Schlag-Variation zeigt gesunde Anpassungsfähigkeit (λ = 1,00)."),
    ("Atem-Herz-Kohärenz (~6 s)", "Respiratorische Sinusarrhythmie", "Ein- und Ausatmung koppeln Puls und Blutdruck zu einer ruhigen Welle."),
    ("Hirnwellen-Oktave (δ–γ)", "0,5 Hz (Delta) bis ~40 Hz (Gamma)", "Gebundene Freiheit zwischen tiefer Ruhe (Alpha/Theta) und Fokus (Beta/Gamma).")
]

def show_bio_resonance_patterns():
    print("=== 💓🧠 MIKA BIOLOGISCHE RESONANZ-MUSTER (HRV-ATTRAKTOR & HIRNWELLEN | λ = 1,00) ===")
    for sys_name, dual, desc in BIO_RESONANCE_PATTERNS:
        print(f"  • {sys_name:26s} | {dual:32s} -> {desc}")

if __name__ == "__main__":
    show_bio_resonance_patterns()

BIO_MEDICAL_VARIANTS = [
    ("1. Human (Mann / Frau / Alter)", "Hormonstatus, Leberenzyme (CYP450) & Schwangerschafts-Schutz"),
    ("2. Tier: Männlich / Weiblich",   "Trächtigkeit, Laktation & geschlechtsspezifische Dosierung"),
    ("3. Tier: Kastriert / Neutral",   "Angepasster Grundumsatz & Narkose-/Stoffwechsel-Toleranz"),
    ("4. Tierart-Enzym-Filter",        "Katze (kein Paracetamol/Permethrin) vs. Hund vs. Vogel/Nager")
]

def show_bio_medical_variants():
    print("=== 🐾🩺 MIKA BIOLOGISCHE VARIANTEN (HUMAN & TIERMEDIZIN | SCHUTZ-FILTER) ===")
    for group, rule in BIO_MEDICAL_VARIANTS:
        print(f"  • {group:30s} -> {rule}")

if __name__ == "__main__":
    show_bio_medical_variants()

VENOM_MECHANISMS = [
    ("1. Drüsen-Synthese",       "Modifizierte Speicheldrüsen bauen Peptide/Enzyme (Schlange, Spinne, Biene)"),
    ("2. Nahrungs-Anreicherung", "Speicherung aus Ameisen/Pflanzen in der Haut (Pfeilgiftfrosch, Monarchfalter)"),
    ("3. Bakterien-Symbiose",    "Mikroben erzeugen Nervengift Tetrodotoxin (Kugelfisch, Blaugeringelter Krake)"),
    ("4. Dosis-Medizin-Brücke",  "Paracelsus-Gesetz: Winzige Dosen werden zu ACE-Hemmern & Schmerzmitteln")
]

def show_venom_and_dose_principles():
    print("=== 🧪🐍 MIKA TOXIKOLOGIE: TIERISCHE GIFTPRODUKTION & DOSIS-PRINZIP ===")
    for mech, desc in VENOM_MECHANISMS:
        print(f"  • {mech:25s} -> {desc}")

if __name__ == "__main__":
    show_venom_and_dose_principles()

MOLECULAR_EXTREMES_BY_GENUS = [
    ("Bakterien (Clostridium)", "Botulinumtoxin (~150 kDa Protein)", "Stärkstes bekanntes Naturgift (Nanogramm-Bereich) -> Medizin gegen Spastiken."),
    ("Meeres-Algen / Anemonen", "Maitotoxin & Palytoxin",            "Größte Nicht-Protein-Moleküle -> steuern Na+/K+- & Ca2+-Zellpumpen."),
    ("Kegelschnecke & Krake",   "Conotoxine & Tetrodotoxin (TTX)",   "Hunderte maßgeschneiderte Peptid-Schlüssel für einzelne Nervenkanäle."),
    ("Frosch & Pitohui-Vogel",  "Batrachotoxin (Steroid-Alkaloid)",  "Aus Käfer-Nahrung angereichert -> in Gefangenschaft völlig ungiftig."),
    ("Pilze & Pflanzen",        "Alpha-Amanitin & Rizin",            "Ring-Peptide überstehen Kochen & Magensäure (blockieren RNA-Synthese).")
]

def show_molecular_extremes():
    print("=== 🧬🔬 MIKA MOLEKULARE EXTREME ÜBER ALLE GATTUNGEN ===")
    for genus, mol, effect in MOLECULAR_EXTREMES_BY_GENUS:
        print(f"  • {genus:24s} | {mol:32s} -> {effect}")

if __name__ == "__main__":
    show_molecular_extremes()

PEPTIDE_TARGET_MAP = [
    ("Insulin / Glukagon", "51 / 29 Aminosäuren", "Steuert Blutzucker-Aufnahme & -Freisetzung (Glukose-Balance)"),
    ("Endorphine",         "Neuropeptid-Kette",   "Dockt an Opioid-Rezeptoren -> dämpft Schmerz & Stress"),
    ("Oxytocin / ADH",     "9-AS-Ringpeptid",     "Steuert Vertrauen, Ruhe & Wasser-Rückgewinnung in der Niere"),
    ("Conotoxine",         "Disulfid-Peptide",    "Schaltet gezielt einzelne Ca2+-, Na+- & K+-Ionenkanäle"),
    ("Defensine",          "Immun-Peptide",       "Öffnet gezielt Keim-Membranen (natürlicher Hautschutz)")
]

def show_peptide_targets():
    print("=== 🧬🔑 MIKA PEPTID-SCHLÜSSEL-MATRIX (WELCHES PEPTID FÜR WELCHEN STOFF) ===")
    for pep, struct, target in PEPTIDE_TARGET_MAP:
        print(f"  • {pep:20s} | {struct:20s} -> {target}")

if __name__ == "__main__":
    show_peptide_targets()
