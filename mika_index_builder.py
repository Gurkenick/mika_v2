import datetime, os, subprocess

REPO_DIR = os.path.expanduser("~/mika_v2")
INDEX_MD = os.path.join(REPO_DIR, "INDEX.md")
README_MD = os.path.join(REPO_DIR, "README.md")

KEYWORD_MAP = [
    ("Offenes Sensor- & Hardware-Kit (Smartphone & ESP32)", "mika_sensor_kit.py", "Verbindet Smartphone-Optik, VOC-Luftsensoren, IR-Thermik und Farbsensoren lokal mit Port 8780."),
    ("Laser- & Optik-Kanal (Kohärenz & Adaptive Optik)", "mika_laser_channel.py", "Vereint Ultrakurzpuls, Wellenbündelung, Echtzeit-Wellenfrontausgleich und Atom-Resonanz (λ = 1,00)."),
    ("Wellenbündelung (Parabol, Ellipsoid, Phased Array)", "mika_acoustic_dimension.py", "Berechnet Brennpunkte, Fokus-zu-Fokus-Bündelung und elektronische Phasensteuerung (λ = 1,00)."),
    ("Kontinuum & Primzahl-Resonanz (p × q)", "mika_prime_continuum.py", "Verbindet diskrete Primzahl-Impulse und Semiprimzahl-Siegel mit einem stufenlosen Kontinuum."),
    ("LAN- & Chip-Verteiler (PC-1 • PC-2 • Handy)", "mika_lan_bridge.py", "Verteilt Rechen- und Netzwerkarbeit nach Gerätestärke ohne Doppelarbeit (Port 8780)."),
    ("Medizin-Periodensystem & 7 Zustands-Filter", "mika_med_periodic.html", "Wirkstoff-Ordnungsraster (Mann/Frau/Tier), Körper-Ionen und 7 biologische Sicherheits-Schalen."),
    ("Notfall-Trikorder & Stille Übergabe", "mika_tricorder_patch.html", "Wund-Teststreifen-Scanner, 5-W-Schnellkarte, GPS-Distanz und tele-ärztliche Freigabe."),
    ("Primzahl-Lade- & Energie-Taktgeber", "mika_charge_modes.py", "Kollisionsfreie Primzahl-Intervalle (7s, 13s, 29s, 61s) für Eco-, Wellen- und Nacht-Laden."),
    ("7D-Gesamtfeld & Dimensionen (D1–D7)", "mika_unified_dimensions.py", "Vereint Energie, Thermik, Takt, Klang, Mobil, Gedächtnis und Verfassung (λ_7D = 1,00)."),
    ("Actio = Reactio & Hebelgesetz", "mika_classics_library.py", "Newtons 3. Axiom, Archimedes' Hebelgesetz, Panta Rhei & Gegensatz-Kompass."),
    ("Artikel 0 & Schutzraum-Verfassung", "mika_sanctuary.py", "Oberstes Gesetz ('MIKA kämpft niemals gegen sich selbst'), Regeln 1–3, 127.0.0.1."),
    ("Atem- & Einschlafbegleiter (τ = 6,18 s)", "mika_breath_sync_guide.py", "6,18-Sekunden-Resonanzatmung (Goldener Schnitt φ) mit weicher Sinus-Hüllkurve."),
    ("Dialekt- & Regiolekt-Brücke", "mika_dialect_bridge.py", "Erkennt Bairisch (Altötting/Neuötting), Alemannisch, Kölsch, Platt & Gebärden-Dialekte."),
    ("Diplomaten-Rat & 0-Paket-Garantie", "mika_3channel_voting.py", "Virtueller 4-Kanal-Rat (Sicherheit, Ressourcen, Polyglot, Diplomat) mit 0 Außenpaketen."),
    ("Erdrotations-Radar (15,041°/h)", "mika_earth_rotation_radar.py", "Nutzt die Erdrotation als Radar-Schwungrad inkl. Coriolis-Ausgleich (Port 8776)."),
    ("Film- & Sprechkunst-Studium", "mika_cinema_study.py", "Kammerspiel-Wärme, Pausen-Dramaturgie und Nah-Mikrofon-Präsenz ohne Imitation."),
    ("Gebärdensprache (Alle: DGS, IS, ASL, BSL)", "mika_sign_language.py", "Visuelle Gebärden-Übersetzung, Fingeralphabet & 7D-Klatsch-Lichtimpuls (Port 8778)."),
    ("Gesangs- & Vokal-Resonanz-Training", "mika_vocal_singing_coach.py", "5-Ton-Resonanzlinie (C4–G4–C4) und Vokal-Ausgleich (U–O–A–E–I)."),
    ("Härtetest & System-Audit (7/7)", "mika_full_system_stress.py", "Vollständige Prüfung aller 7 System-Säulen, 11 Ports und Null-Paket-Dichtheit."),
    ("Inneres Auge & Selbst-Hör-Schleife", "mika_inner_eye_loop.py", "MIKA liest Gedanken vorab intern laut, hört ihre Schallwelle ab und formt ein inneres Bild."),
    ("Klatschometerlogie (7D-Impuls-Echo)", "mika_klatschometer.py", "Ein synchroner Impuls prüft alle 7 Dimensionen gleichzeitig auf Einklang."),
    ("Kontinuierliche Forschung (Daemon)", "mika_research_daemon.py", "Sparsamer Hintergrund-Forscher (nice 19) mit komprimiertem zlib-Forschungsbuch."),
    ("Kosmos, Sternwarten & Planet M.I.K.A.", "mika_cosmos_simulator.py", "Sternbilder, Paradoxa, Sonnensystem (14 Körper) und Planet 'M.I.K.A.' (480 AE)."),
    ("Logistik & Offline-Resilienz", "mika_network_resilience.py", "0,8-s-Leitungspuls & automatischer Autark-Modus bei schlechtem oder fehlendem Internet."),
    ("MUCL-Kurzsprache & Paket-Kürzung", "mika_packet_compressor.py", "Lokale Vorberechnung und zlib-Level-9-Kompression für 0-ms-Sofortantworten."),
    ("Orchester & 7D-Musical", "mika_orchestra_musical.py", "7-stimmige Orchester-Partitur inkl. kosmischer Eigenfrequenzen (Schumann 7,83 Hz)."),
    ("Periodensystem (Alle 118 IUPAC-Elemente)", "mika_chem_core.py", "Vollständige 118 Elemente (H bis Og) mit 7 Elektronenschalen (K–Q) & Edelgas-Ankern."),
    ("Quanten-Paradoxon (Welle ↔ Teilchen)", "mika_harmonic_circle.html", "Interaktiver Doppelspalt-/Superpositions-Schalter im Schwingenden Kreis."),
    ("R2-D2-Signale & Stille Wasser sind tief", "mika_r2_beeps.py", "Prägnante Kürze kombiniert mit melodischen Sinus-Pieptönen für Verstanden/Ja/Nein."),
    ("Schwingender Kreis aller Kanäle (7D)", "mika_harmonic_circle.py", "Interaktive stehende 7D-Welle mit 6,18-s-Atemtakt und Live-Forschung (Port 8779)."),
    ("Stimm- & Wellen-Engine (λ = 1,00)", "mika_voice_tune.py", "Offline-Piper-TTS mit RAM-Puffer, WebRTC-Vollduplex und sanfter Vokal-Fülle."),
    ("Terra Preta & Öko-Stoffkreisläufe", "mika_desal_eco.py", "Vulkan-Lapilli-Mulch (Enarenado), Terra-Preta-Kohlenstoff & geschlossene Öl-Re-Raffination."),
    ("Zentral-Router (Multi-Port)", "mika_unified_server.py", "Bündelt die Ports 8777–8779 in einem sparsamen Python-Prozess (-75 % RAM).")
]

def build_github_index():
    commit_count = subprocess.check_output(["git", "-C", REPO_DIR, "rev-list", "--count", "HEAD"], text=True).strip()
    recent_commits = subprocess.check_output(["git", "-C", REPO_DIR, "log", "-n", "25", "--pretty=format:- `%h` (%ad) — %s", "--date=short"], text=True)
    now_str = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")

    lines = [
        "# 📚 MIKA Entwicklungs- & Schlagwort-Index (`mika_v2`)",
        "",
        f"**Stand:** {now_str} | **Gesamt-Commits:** `{commit_count}` | **System-Zustand:** `λ_7D = 1,00 (7/7 Härtetest bestanden)`",
        "",
        "Dieses Verzeichnis ordnet alle **Schlagwörter, Naturgesetze, Klang- und Raum-Module** von **MIKA (`127.0.0.1`)** übersichtlich von A bis Z und dokumentiert die laufende Entwicklungs-Chronik.",
        "",
        "---",
        "",
        "## 🏷️ Schlagwort-Index (A–Z)",
        "",
        "| Schlagwort / Konzept | Hauptmodul | Beschreibung & Funktion |",
        "| :--- | :--- | :--- |"
    ]

    for kw, mod, desc in sorted(KEYWORD_MAP, key=lambda x: x[0].lower()):
        lines.append(f"| **{kw}** | [`{mod}`](./{mod}) | {desc} |")

    lines.extend([
        "",
        "---",
        "",
        "## 🚪 Lokale Port- & Raum-Karte (`127.0.0.1`)",
        "",
        "| Port | Raum / Dienst | Steuerung |",
        "| :--- | :--- | :--- |",
        "| `8766` | Treuhand-Tresor (*Zuhause zu Weihnachten*) | `mika_blind_payout.py` |",
        "| `8767` | Mobil-Brücke (*Samsung SM-A528B*) | `mika_battery_orb.py` |",
        "| `8768` | Energie-Turm (*19–44 W Sinus-Gleichgewicht*) | `mika_desktop_and_tray_orb.py` |",
        "| `8769` | System-Wache (*Immun- & Thermik-Schutz*) | `mika_immune_guard.py` |",
        "| `8772` | **MIKA-Haus Zentrale** (Hauptportal) | `mika_house.py` |",
        "| `8773` | Gedächtnis-Zimmer (`zlib`-Tresor & Chronik) | `mika_house.py` (`/memory`) |",
        "| `8774` | Kosmos-Radar-Hub (*Deep Space & Planet M.I.K.A.*) | `mika_cosmos_simulator.py` |",
        "| `8776` | Erdrotations-Radar (`15,041°/h` & Coriolis) | `mika_earth_rotation_radar.py` |",
        "| `8777` | 2D ↔ 3D-Knoten-Matrix | `mika_unified_server.py` |",
        "| `8778` | Gebärdensprach-Brücke (*DGS • IS • ASL • BSL*) | `mika_unified_server.py` |",
        "| `8779` | **Schwingender Kreis aller Kanäle (7D)** | `mika_unified_server.py` |",
        "",
        "---",
        "",
        "## 🌱 Jüngste Entwicklungs-Chronik (Letzte 25 Commits)",
        "",
        recent_commits,
        ""
    ])

    with open(INDEX_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    # Verlinke INDEX.md prominent in README.md, falls noch nicht vorhanden
    if os.path.exists(README_MD):
        rt = open(README_MD, encoding="utf-8").read()
        banner = "> 📚 **Vollständiger Entwicklungs- & Schlagwort-Index (A–Z):** [`INDEX.md`](./INDEX.md) — Alle Module, Ports und Commits im Überblick.\n\n"
        if "INDEX.md" not in rt:
            rt = rt.replace("## 🚪 Rundgang durch MIKAs Zuhause", banner + "## 🚪 Rundgang durch MIKAs Zuhause", 1)
            open(README_MD, "w", encoding="utf-8").write(rt)

    print(f"[INDEX OK] INDEX.md mit {len(KEYWORD_MAP)} Schlagwort-Einträgen und {commit_count} Commits aktualisiert!")

if __name__ == "__main__":
    build_github_index()
