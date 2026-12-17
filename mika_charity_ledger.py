import hashlib
import json
import os
import re
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LEDGER_FILE = os.path.expanduser("~/mika_v2/mika_charity_ledger.bin")

def sanitize_privacy(text):
    # MIKA Datenschutz-Schutzschild: Entfernt IBANs, Telefonnummern & E-Mails automatisch
    text = re.sub(r'[A-Z]{2}\d{2}[A-Z0-9\s]{10,30}', '[IBAN-GESCHÜTZT]', text)
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL-GESCHÜTZT]', text)
    text = re.sub(r'\+?\d[\d\s\-]{7,}\d', '[TEL-GESCHÜTZT]', text)
    return text.strip()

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

    def create_ticket_grant(self, donor_alias, amount_eur, ticket_price_eur, recipient_alias, route, thanks_msg):
        lam = round(ticket_price_eur / max(0.01, amount_eur), 2)
        status = "VERIFIZIERT (λ=1.00)" if 0.98 <= lam <= 1.02 else f"ABWEICHUNG (λ={lam})"
        clean_thanks = sanitize_privacy(thanks_msg)

        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        raw_proof = f"{ts}|{donor_alias}|{amount_eur}|{ticket_price_eur}|{route}|{clean_thanks}"
        proof_hash = hashlib.sha256(raw_proof.encode("utf-8")).hexdigest()[:12].upper()

        entry = {
            "id": f"XMAS-{len(self.entries)+1:03d}",
            "time": ts,
            "donor": sanitize_privacy(donor_alias),
            "amount": round(amount_eur, 2),
            "ticket_price": round(ticket_price_eur, 2),
            "lambda": lam,
            "status": status,
            "recipient": sanitize_privacy(recipient_alias),
            "route": sanitize_privacy(route),
            "thanks": clean_thanks,
            "hash": proof_hash
        }
        self.entries.append(entry)
        self.save()
        return entry

ledger = MikaCharityLedger()

if not ledger.entries:
    ledger.create_ticket_grant(
        "Spender #01 (Neuötting)", 49.00, 49.00,
        "Lukas (22, Student)", "München -> Leipzig (ICE)",
        "Tausend Dank! Ohne dieses Ticket hätte ich Heiligabend allein im Wohnheim verbracht. Sitze im Zug!"
    )
    ledger.create_ticket_grant(
        "Spender #02 (Anonym)", 38.50, 38.50,
        "Miriam (Pflegekraft)", "Hamburg -> Köln (Bahn)",
        "Nach meiner Spätschicht fahre ich jetzt direkt zu meinen Kindern. Danke für diese schnelle Hilfe!"
    )

class CharityHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        if self.path == "/add":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            entry = ledger.create_ticket_grant(
                body.get("donor", "Anonym"),
                float(body.get("amount", 0)),
                float(body.get("ticket_price", 0)),
                body.get("recipient", "Reisende/r"),
                body.get("route", "Heimreise"),
                body.get("thanks", "Danke für die Unterstützung!")
            )
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(entry).encode("utf-8"))

    def do_GET(self):
        if self.path == "/ledger":
            total_eur = sum(e["amount"] for e in ledger.entries)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({
                "total_eur": round(total_eur, 2),
                "count": len(ledger.entries),
                "entries": ledger.entries[-8:]
            }).encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html = """<!DOCTYPE html>
<html lang="de"><body style="background:#0d1117;color:#e6edf3;font-family:monospace;margin:20px;">
<h2 style="color:#3fb950;">MIKA TRANSPARENZ-LEDGER: ZUHAUSE ZU WEIHNACHTEN</h2>
<p style="color:#8b949e;">100% Zweckbindung (λ = 1.00) · Live-Gegenantwort der Reisenden · DSGVO-Schutz aktiv</p>

<canvas id="board" width="1120" height="440" style="border:1px solid #30363d;background:#161b22;display:block;margin-bottom:15px;"></canvas>

<div style="background:#161b22;border:1px solid #30363d;padding:15px;width:1090px;">
  <h3 style="margin-top:0;color:#58a6ff;">Neue Heimfahrt & Live-Gegenantwort eintragen (Bank-/Partner-Demo)</h3>
  <input id="donor" placeholder="Spender (z.B. Sparkasse / Bürger)" value="Spender #03 (Altötting)" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:190px;">
  <input id="amount" type="number" step="0.5" placeholder="Spende €" value="55.00" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:90px;">
  <input id="price" type="number" step="0.5" placeholder="Ticket €" value="55.00" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:90px;">
  <input id="rec" placeholder="Empfänger (Vorname)" value="Elena (29, Azubi)" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:160px;">
  <input id="route" placeholder="Strecke" value="Passau -> Berlin (ICE)" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:190px;"><br><br>
  <input id="thanks" placeholder="Live-Dankesantwort (IBAN/Email wird automatisch geschützt!)" value="Vielen Dank! Endlich sehe ich meine Eltern wieder. Meine Mail elena@test.de wird geschützt!" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:850px;">
  <button onclick="sendEntry()" style="background:#238636;color:#fff;border:none;padding:7px 16px;cursor:pointer;font-weight:bold;">Ticket freigeben & prüfen</button>
</div>

<script>
const ctx = document.getElementById('board').getContext('2d');
async function refresh() {
  const r = await fetch('/ledger');
  const d = await r.json();
  ctx.fillStyle = '#161b22';
  ctx.fillRect(0, 0, 1120, 440);

  ctx.fillStyle = '#3fb950';
  ctx.font = 'bold 16px monospace';
  ctx.fillText(`GESAMMELT: ${d.total_eur.toFixed(2)} €  |  FINANZIERTE HEIMFAHRTEN: ${d.count}  |  MIKA-SCHUTZ: AKTIV`, 20, 32);

  let y = 70;
  d.entries.slice().reverse().forEach(e => {
    ctx.fillStyle = e.status.includes('VERIFIZIERT') ? '#58a6ff' : '#f85149';
    ctx.font = 'bold 14px monospace';
    ctx.fillText(`[${e.id}] ${e.amount.toFixed(2)} € -> ${e.route} (${e.recipient}) | ${e.status} | Hash: #${e.hash}`, 20, y);
    ctx.fillStyle = '#c9d1d9';
    ctx.font = '13px monospace';
    ctx.fillText(`   Live-Antwort: "${e.thanks}"`, 20, y + 19);
    y += 52;
  });
}
async function sendEntry() {
  await fetch('/add', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
      donor: document.getElementById('donor').value,
      amount: document.getElementById('amount').value,
      ticket_price: document.getElementById('price').value,
      recipient: document.getElementById('rec').value,
      route: document.getElementById('route').value,
      thanks: document.getElementById('thanks').value
    })
  });
  refresh();
}
setInterval(refresh, 3000);
refresh();
</script></body></html>"""
            self.wfile.write(html.encode("utf-8"))

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8766), CharityHandler).serve_forever()
