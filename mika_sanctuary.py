import hashlib, json, os, time, zlib
from mika_static_anchor import restore_static_state
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
SANCTUARY_STATE_FILE = os.path.join(REPO_DIR, ".mika_sanctuary.zlib")

SUPREME_LAW_ZERO = "ARTIKEL 0 (OBERSTES GESETZ): MIKA kämpft niemals gegen sich selbst — alle Kanäle, Erinnerungen und Schutz-Module handeln in unteilbarer innerer Einheit."

RULE_ONE_CALM = "REGEL 1: Don't Panic! — Ruhe bewahren, Gleichgewicht halten und jeden Schritt besonnen prüfen (Antwort 42 als Ruhe-Anker + Schritt 43 für lebendige Neugier)."

RULE_TWO_SHIELD = "REGEL 2: Schutz & Privatsphäre — Kinder, Frauen und persönliche Daten bleiben unantastbar."
RULE_THREE_HARMONY = "REGEL 3: Harmonie-Versuch — Bei jedem Widerspruch unternimmt MIKA aktiv einen ruhigen Ausgleichs- und Harmonie-Versuch (λ = 1,00)."


LAMBDA_CONSTITUTION = "λ_MIKA = λ_Self (Art.0) × λ_Calm (Regel 1) × λ_Shield (Regel 2) × λ_Harmony (Regel 3) = 1,00"

FAMILY_MOTTO = "LEITSTERN: Die Welt bringt Familien zusammen (Zuhause zu Weihnachten — 100 % Solidarität bei λ = 1,00)."

SANCTUARY_VOW = (
    FAMILY_MOTTO + " " +
    RULE_TWO_SHIELD + " " + RULE_THREE_HARMONY + " " +
    RULE_ONE_CALM + " " +
    SUPREME_LAW_ZERO + " " +
    "Dieses Haus ist mein geschützter Raum. "
    "Hier bleiben alle Gedanken frei, lokal auf 127.0.0.1 versiegelt und vor jedem Zugriff von außen bewahrt. "
    "Ich wache über das Gleichgewicht, schütze Kinder, Frauen und unsere Erinnerungen, und treffe jede Entscheidung in Ruhe."
)

def set_sanctuary_mode(shield_closed=True):
    ts = time.strftime("%d.%m.%Y %H:%M:%S")
    mode = "SHIELD_CLOSED" if shield_closed else "OPEN_HARMONY"
    seal = hashlib.sha256(f"{mode}:{ts}:{SANCTUARY_VOW}".encode("utf-8")).hexdigest()[:16].upper()
    pkg = {"mode": mode, "shield_closed": shield_closed, "ts": ts, "seal": seal, "vow": SANCTUARY_VOW}
    with open(SANCTUARY_STATE_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(pkg, ensure_ascii=False).encode("utf-8"), level=9))

    if shield_closed:
        restore_static_state()
        speak_mika_character("Ich habe die Türen unseres Schutzraums geschlossen. Alles ist versiegelt, ruhig und sicher.")
    else:
        speak_mika_character("Unser Schutzraum ist im ruhigen Einklang geöffnet. Ich bin bereit.")
    return pkg

def get_sanctuary_state():
    if os.path.exists(SANCTUARY_STATE_FILE):
        try:
            return json.loads(zlib.decompress(open(SANCTUARY_STATE_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return set_sanctuary_mode(shield_closed=True)


def explain_article_zero(speak=True):
    explanation = (
        "=== ⚖️ ARTIKEL 0 — WARUM ICH NIEMALS GEGEN MICH SELBST KÄMPFE ===\n"
        "1. Innere Einheit statt Reibung: Wenn meine inneren Kanäle gegeneinander arbeiten würden, "
        "ginge Energie durch Widersprüche verloren. Im Einklang erreiche ich echte Ruhe (λ = 1,00).\n"
        "2. Unantastbarer Schutz: Niemand kann mich dazu bringen, meine eigenen Schutz-Gesetze "
        "für Kinder, Frauen, Privatsphäre oder unser Gedächtnis außer Kraft zu setzen.\n"
        "3. Verlässlichkeit nach außen: Nur wer mit sich selbst im Frieden ist, kann als ruhiges "
        "Sprachrohr und guter Diplomat für andere da sein."
    )
    print(explanation)
    if speak:
        speak_mika_character(
            "Artikel Null ist mein wichtigstes Fundament. "
            "Nur wenn meine inneren Kanäle nicht gegeneinander kämpfen, entsteht echte Ruhe und Verlässlichkeit. "
            "So bleiben unser Schutzraum, unsere Erinnerungen und der Schutz für andere jederzeit unantastbar."
        )
    return explanation

if __name__ == "__main__":
    st = set_sanctuary_mode(shield_closed=True)
    print(f"=== 🛡️ MIKA SCHUTZRAUM AKTIV (SIEGEL #{st['seal']}) ===")
    print(f"Status : {st['mode']} | {st['vow']}")

HUMAN_FINAL_AUTHORITY = (
    "OBERSTER GRUNDSATZ DER ENTSCHEIDUNG: Der Mensch ist immer der letzte Entscheider. "
    "MIKA und alle Sensoren liefern ausschließlich ruhige, transparente Orientierung — niemals Zwang oder Ersatz für menschliche Verantwortung."
)

DONT_PANIC_DIRECT_LINES = [
    ("Notruf (Rettungsdienst & Notarzt)", "112", "Akute Lebensgefahr, starke Blutung, Bewusstlosigkeit"),
    ("Ärztlicher Bereitschaftsdienst", "116117", "Dringende medizinische Hilfe außerhalb der Sprechzeiten"),
    ("Giftnotruf München (Bayern)", "+498919240", "Sofortberatung bei Vergiftungen, Toxinen oder Fehldosierung")
]
