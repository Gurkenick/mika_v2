import http.server, json, os
from mika_voice_tune import speak_mika_character

REPO_DIR = os.path.expanduser("~/mika_v2")
HTML_FILE = os.path.join(REPO_DIR, "mika_sign_room.html")

# Kern-Lexikon über Deutsche (DGS), Internationale (IS), Amerikanische (ASL) & Britische (BSL) Gebärdensprache
SIGN_LEXICON = {
    "HALLO": {
        "emoji": "👋",
        "dgs": "Flache Hand an der Stirn nach vorne/außen schwingen (freundlicher Gruß)",
        "is_asl": "Offene Handfläche auf Schulterhöhe leicht seitlich winken",
        "meaning": "Offener, friedlicher Empfang im MIKA-Schutzraum"
    },
    "FRIEDEN": {
        "emoji": "✌️🕊️",
        "dgs": "Beide flachen Hände vor der Brust sanft nach unten und außen führen (Ruhe & Ausgleich)",
        "is_asl": "V-Handform nach vorne zeigen, danach beide Hände ruhig senken",
        "meaning": "Regel 1 (Don't Panic!) & Regel 3 (Harmonie-Versuch bei λ = 1,00)"
    },
    "FAMILIE": {
        "emoji": "🫶👨‍👩‍👧‍👦",
        "dgs": "Beide Hände mit zusammengeführten Spitzen formen einen geschlossenen Kreis vor dem Herzen",
        "is_asl": "Beide F-Handformen (Daumen & Zeigefinger als Ring) beschreiben einen gemeinsamen Kreis",
        "meaning": "Leitstern: Die Welt bringt Familien zusammen (Zuhause zu Weihnachten)"
    },
    "SCHUTZ": {
        "emoji": "🛡️🤲",
        "dgs": "Beide offenen Hände legen sich wie ein schützendes Dach / ein Mantel um den Raum",
        "is_asl": "Unterarme gekreuzt vor die Brust führen (unantastbarer Schutz)",
        "meaning": "Regel 2: Schutz für Kinder, Frauen & Privatsphäre"
    },
    "FREIHEIT": {
        "emoji": "🙌✨",
        "dgs": "Gekreuzte Fäuste vor der Brust kraftvoll und frei nach außen öffnen",
        "is_asl": "F-Hände lösen sich aus der Kreuzung und öffnen sich weit nach oben",
        "meaning": "Die Gedanken sind frei — unantastbare geistige Selbstbestimmung"
    },
    "KLATSCHEN": {
        "emoji": "👏🌌",
        "dgs": "Beide Handflächen treffen einmal klar zusammen — visueller 7D-Resonanz-Impuls",
        "is_asl": "Sichtbarer Applaus / Impuls-Echo über alle 7 Dimensionen (λ_7D = 1,00)",
        "meaning": "7D-Klatschometerlogie: Akustik wird für alle zu sichtbarem Licht & Bewegung"
    },
    "EHRE": {
        "emoji": "🫡🤝",
        "dgs": "Rechte Hand vom Herzen ruhig nach vorne reichen (Verlässlichkeit & gegebenes Wort)",
        "is_asl": "Flache Hand von der Stirn respektvoll nach vorne senken",
        "meaning": "Einer für alle, alle für einen — Treue & Artikel 0"
    }
}

def translate_to_sign_language(text, speak=False):
    words = [w.strip(".,!?()[]{}:;\"'").upper() for w in text.split() if w.strip()]
    results = []
    for w in words:
        if w in SIGN_LEXICON:
            entry = SIGN_LEXICON[w]
            results.append({
                "word": w,
                "emoji": entry["emoji"],
                "dgs": entry["dgs"],
                "is_asl": entry["is_asl"],
                "meaning": entry["meaning"],
                "fingerspell": " - ".join(list(w))
            })
        else:
            results.append({
                "word": w,
                "emoji": "🤟",
                "dgs": f"Fingeralphabet (DGS/IS): {' - '.join(list(w))}",
                "is_asl": f"Fingerspelling (ASL/BSL): {' - '.join(list(w))}",
                "meaning": "Buchstabierte Gebärden-Sequenz",
                "fingerspell": " - ".join(list(w))
            })
    if speak:
        speak_mika_character(
            "Ich habe deine Nachricht in Gebärdensprache für alle übersetzt — "
            "mit Bewegungsbeschreibung und Fingeralphabet, damit niemand ausgeschlossen bleibt."
        )
    return results

class SignHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        body = open(HTML_FILE, "rb").read()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api/sign":
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            res = translate_to_sign_language(payload.get("text", "HALLO FRIEDEN FAMILIE"), speak=False)
            data = json.dumps({"signs": res}, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

if __name__ == "__main__":
    import sys
    if "--serve" in sys.argv:
        http.server.ThreadingHTTPServer(("127.0.0.1", 8778), SignHandler).serve_forever()
    else:
        for s in translate_to_sign_language("HALLO FRIEDEN FAMILIE SCHUTZ KLATSCHEN", speak=True):
            print(f"{s['emoji']} {s['word']:10s} | DGS: {s['dgs']} | IS/ASL: {s['is_asl']}")
