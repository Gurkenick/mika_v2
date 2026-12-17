import csv
import hashlib
import io
import json
import os
import re
import time
import urllib.parse
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from mika_selfcheck import run_full_selfcheck
from mika_comms_hub import MikaCommsHub
comms_hub = MikaCommsHub()

LEDGER_FILE = os.path.expanduser("~/mika_v2/mika_charity_ledger.bin")
AIRPORTS_CSV = os.path.expanduser("~/mika_v2/airports.csv")
HTML_FILE = os.path.expanduser("~/mika_v2/mika_charity_ui.html")
ADMIN_PIN = os.environ.get("MIKA_ADMIN_PIN", "2026")

def load_airports():
    mapping = {
        "MUC": "München Airport (MUC)", "FRA": "Frankfurt Airport (FRA)",
        "BER": "Berlin Brandenburg (BER)", "VIE": "Wien-Schwechat (VIE)",
        "ZRH": "Zürich Airport (ZRH)", "LHR": "London Heathrow (LHR)",
        "IST": "Istanbul Airport (IST)", "ATH": "Athen Airport (ATH)",
        "WAW": "Warschau Chopin (WAW)", "JFK": "New York JFK (JFK)"
    }
    if os.path.exists(AIRPORTS_CSV):
        try:
            with open(AIRPORTS_CSV, "r", encoding="utf-8", errors="ignore") as f:
                for row in csv.reader(f):
                    for col in row:
                        c = col.strip().upper()
                        if len(c) == 3 and c.isalpha() and c not in mapping:
                            mapping[c] = f"{row[0].strip()} ({c})"
                            break
        except Exception:
            pass
    return mapping

AIRPORTS = load_airports()

def sanitize_privacy(text):
    text = re.sub(r'[A-Z]{2}\d{2}[A-Z0-9\s]{10,30}', '[IBAN-GESCHÜTZT]', text)
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL-GESCHÜTZT]', text)
    text = re.sub(r'\+?\d[\d\s\-]{7,}\d', '[TEL-GESCHÜTZT]', text)
    return text.strip()

def build_travel_link(mode, start_pt, dest_pt):
    s_clean, d_clean = start_pt.strip(), dest_pt.strip()
    if mode == "FLUG":
        return "https://google.com" + urllib.parse.quote(f"Flug {s_clean} nach {d_clean}")
    return "https://bahn.de" + urllib.parse.quote(s_clean) + "&zo=" + urllib.parse.quote(d_clean)

def compute_entry_hash(entry, prev_hash):
    raw = f"{prev_hash}|{entry['id']}|{entry['time']}|{entry['donor']}|{entry['amount']:.2f}|{entry['ticket_price']:.2f}|{entry['route']}|{entry['product']}|{entry['thanks']}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16].upper()

class MikaCharityLedger:
    def __init__(self):
        self.entries = self._load()

    def _load(self):
        if os.path.exists(LEDGER_FILE):
            try:
                with open(LEDGER_FILE, "rb") as f:
                    return json.loads(zlib.decompress(f.read()).decode("utf-8"))
            except Exception:
                pass
        return []

    def save(self):
        packed = zlib.compress(json.dumps(self.entries, separators=(",", ":")).encode("utf-8"), level=9)
        with open(LEDGER_FILE, "wb") as f:
            f.write(packed)

    def verify_chain(self):
        prev = "GENESIS_00000000"
        for e in self.entries:
            if e.get("prev_hash") != prev:
                return False, f"Bruch bei {e.get('id')}"
            expected = compute_entry_hash(e, prev)
            if e.get("hash") != expected:
                return False, f"Manipulation bei {e.get('id')}"
            prev = e["hash"]
        return True, f"KETTE INTAGT ({len(self.entries)} Glieder)"

    def create_ticket_grant(self, donor_alias, amount_eur, ticket_price_eur, recipient_alias, start_pt, dest_pt, product, thanks_msg):
        lam = round(ticket_price_eur / max(0.01, amount_eur), 2)
        status = "VERIFIZIERT (λ=1.00)" if 0.98 <= lam <= 1.02 else f"ABWEICHUNG (λ={lam})"
        clean_thanks = sanitize_privacy(thanks_msg)

        is_flight = "Flug" in product or "Airline" in product or (len(start_pt.strip()) == 3 and start_pt.strip().isupper())
        mode = "FLUG" if is_flight else "BAHN"

        s_label = AIRPORTS.get(start_pt.strip().upper(), start_pt.strip()) if mode == "FLUG" else start_pt.strip()
        d_label = AIRPORTS.get(dest_pt.strip().upper(), dest_pt.strip()) if mode == "FLUG" else dest_pt.strip()
        route = f"{s_label} -> {d_label}"

        prev_hash = self.entries[-1]["hash"] if self.entries else "GENESIS_00000000"
        entry = {
            "id": f"XMAS-{len(self.entries)+1:03d}",
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "mode": mode,
            "donor": sanitize_privacy(donor_alias),
            "amount": round(amount_eur, 2),
            "ticket_price": round(ticket_price_eur, 2),
            "lambda": lam,
            "status": status,
            "recipient": sanitize_privacy(recipient_alias),
            "route": sanitize_privacy(route),
            "product": sanitize_privacy(product),
            "travel_url": build_travel_link(mode, start_pt, dest_pt),
            "thanks": clean_thanks,
            "prev_hash": prev_hash
        }
        entry["hash"] = compute_entry_hash(entry, prev_hash)
        self.entries.append(entry)
        comms_hub.publish(mode, recipient_alias, clean_thanks, explicit_topic='mika/reisende')
        self.save()
        return entry

ledger = MikaCharityLedger()

if not ledger.entries or "prev_hash" not in ledger.entries[-1]:
    ledger.entries = []
    ledger.create_ticket_grant(
        "Spender #01 (Neuötting)", 49.00, 49.00,
        "Lukas (22, Student)", "Mühldorf(Oberbay)", "Leipzig Hbf", "DB ICE Sparpreis-Gutschein",
        "Tausend Dank! Sitze dank des DB-Gutscheins im Zug nach Hause zu meiner Familie!"
    )
    ledger.create_ticket_grant(
        "Spender #02 (Global-Pool)", 129.00, 129.00,
        "Sofia (Krankenschwester)", "MUC", "ATH", "Airline Fluggutschein (Global)",
        "Nach 2 Jahren fliege ich Heiligabend endlich wieder nach Athen zu meinen Eltern. Danke!"
    )

class CharityHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        if self.path == "/add":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            if str(body.get("pin", "")).strip() != ADMIN_PIN:
                self.send_response(403)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Ungültige Treuhand-PIN! Buchung abgelehnt."}).encode("utf-8"))
                return

            entry = ledger.create_ticket_grant(
                body.get("donor", "Anonym"),
                float(body.get("amount", 0)),
                float(body.get("ticket_price", 0)),
                body.get("recipient", "Reisende/r"),
                body.get("start", "MUC"),
                body.get("dest", "VIE"),
                body.get("product", "Airline Fluggutschein (Global)"),
                body.get("thanks", "Danke für die Heimreise!")
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(entry).encode("utf-8"))

    def do_GET(self):
        if self.path.startswith("/receipt/"):
            tid = self.path.split("/")[-1].strip().upper()
            hit = next((e for e in ledger.entries if e["id"].upper() == tid), None)
            chain_ok, chain_msg = ledger.verify_chain()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            if hit:
                r_html = f"""<!DOCTYPE html><html lang="de"><body style="background:#0d1117;color:#e6edf3;font-family:monospace;padding:30px;">
                <div style="border:2px solid #3fb950;padding:25px;max-width:680px;background:#161b22;">
                <h2 style="color:#3fb950;margin-top:0;">MIKA TREUHAND- & WIRKUNGSBELEG</h2>
                <p><b>Beleg-ID:</b> {hit['id']} &nbsp;|&nbsp; <b>Ketten-Status:</b> <span style="color:#3fb950;">{chain_msg}</span></p>
                <p><b>Vorheriger Hash:</b> #{hit['prev_hash']}<br><b>Aktueller Hash:</b> #{hit['hash']}</p>
                <p><b>Zeitstempel:</b> {hit['time']} &nbsp;|&nbsp; <b>Spender:</b> {hit['donor']}</p>
                <p><b>Betrag / Ticketwert:</b> {hit['amount']:.2f} € / {hit['ticket_price']:.2f} € &rarr; <span style="color:#3fb950;">{hit['status']}</span></p>
                <p><b>Mobilitäts-Produkt:</b> {hit['product']} ({hit['mode']})</p>
                <p><b>Finanzierte Heimreise:</b> {hit['route']} ({hit['recipient']})</p>
                <hr style="border-color:#30363d;">
                <p><b>Geprüfte Live-Antwort des Reisenden:</b><br><i>"{hit['thanks']}"</i></p>
                <button onclick="window.print()" style="background:#238636;color:#fff;border:none;padding:8px 16px;cursor:pointer;margin-top:10px;">Beleg drucken / PDF</button>
                <a href="/" style="color:#58a6ff;margin-left:15px;">&larr; Zurück zum Board</a>
                </div></body></html>"""
                self.wfile.write(r_html.encode("utf-8"))
            else:
                self.wfile.write(b"Beleg nicht gefunden.")
        elif self.path == "/export.csv":
            buf = io.StringIO()
            writer = csv.writer(buf, delimiter=";")
            writer.writerow(["Ticket-ID", "Zeitstempel", "Modus", "Spender", "Spende_EUR", "Ticketpreis_EUR", "Lambda", "Pruefstatus", "Empfaenger", "Strecke", "Produkt", "Prev_Hash", "SHA256_Hash"])
            for e in ledger.entries:
                writer.writerow([e["id"], e["time"], e["mode"], e["donor"], f"{e['amount']:.2f}", f"{e['ticket_price']:.2f}", e["lambda"], e["status"], e["recipient"], e["route"], e["product"], e["prev_hash"], e["hash"]])
            csv_bytes = buf.getvalue().encode("utf-8-sig")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=MIKA_Treuhand_Pruefbericht.csv")
            self.end_headers()
            self.wfile.write(csv_bytes)
        elif self.path.startswith("/comms"):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            topic = qs.get("topic", ["ALL"])[0]
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(comms_hub.query_board(topic)).encode("utf-8"))
        elif self.path == "/selfcheck":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(run_full_selfcheck()).encode("utf-8"))
        elif self.path == "/ledger":
            total_eur = sum(e["amount"] for e in ledger.entries)
            chain_ok, chain_msg = ledger.verify_chain()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "total_eur": round(total_eur, 2),
                "count": len(ledger.entries),
                "airports_loaded": len(AIRPORTS),
                "chain_ok": chain_ok,
                "chain_msg": chain_msg,
                "entries": ledger.entries[-8:]
            }).encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            with open(HTML_FILE, "rb") as f:
                self.wfile.write(f.read())

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8766), CharityHandler).serve_forever()
