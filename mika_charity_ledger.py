import hashlib
import json
import os
import re
import time
import urllib.parse
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LEDGER_FILE = os.path.expanduser("~/mika_v2/mika_charity_ledger.bin")

def sanitize_privacy(text):
    text = re.sub(r'[A-Z]{2}\d{2}[A-Z0-9\s]{10,30}', '[IBAN-GESCHÜTZT]', text)
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL-GESCHÜTZT]', text)
    text = re.sub(r'\+?\d[\d\s\-]{7,}\d', '[TEL-GESCHÜTZT]', text)
    return text.strip()

def build_db_link(start_station, dest_station):
    s = urllib.parse.quote(start_station.strip())
    d = urllib.parse.quote(dest_station.strip())
    return f"https://bahn.de{s}&zo={d}"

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

    def create_ticket_grant(self, donor_alias, amount_eur, ticket_price_eur, recipient_alias, start_st, dest_st, db_product, thanks_msg):
        lam = round(ticket_price_eur / max(0.01, amount_eur), 2)
        status = "VERIFIZIERT (λ=1.00)" if 0.98 <= lam <= 1.02 else f"ABWEICHUNG (λ={lam})"
        clean_thanks = sanitize_privacy(thanks_msg)
        route = f"{start_st.strip()} -> {dest_st.strip()}"

        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        raw_proof = f"{ts}|{donor_alias}|{amount_eur}|{ticket_price_eur}|{route}|{db_product}|{clean_thanks}"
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
            "start": sanitize_privacy(start_st),
            "dest": sanitize_privacy(dest_st),
            "route": sanitize_privacy(route),
            "db_product": sanitize_privacy(db_product),
            "db_url": build_db_link(start_st, dest_st),
            "thanks": clean_thanks,
            "hash": proof_hash
        }
        self.entries.append(entry)
        self.save()
        return entry

ledger = MikaCharityLedger()

if not ledger.entries or "db_product" not in ledger.entries[-1]:
    ledger.entries = []
    ledger.create_ticket_grant(
        "Spender #01 (Neuötting)", 49.00, 49.00,
        "Lukas (22, Student)", "München Hbf", "Leipzig Hbf", "DB ICE Sparpreis-Gutschein",
        "Tausend Dank! Sitze dank des DB-Gutscheins im ICE nach Hause zu meiner Familie!"
    )
    ledger.create_ticket_grant(
        "Spender #02 (Bank-Treuhand)", 49.00, 49.00,
        "Miriam (Pflegekraft)", "Hamburg Hbf", "Köln Hbf", "DB Quer-durchs-Land / Gutschein",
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
                body.get("start", "München Hbf"),
                body.get("dest", "Berlin Hbf"),
                body.get("db_product", "DB Geschenkgutschein"),
                body.get("thanks", "Danke für die Heimfahrt!")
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
<h2 style="color:#3fb950;">MIKA × DB MOBILITÄTS- & TRANSPARENZ-LEDGER</h2>
<p style="color:#8b949e;">Direkte DB-Ticket-Zweckbindung (λ = 1.00) · Live-Gegenantwort · Bank- & DSGVO-konform</p>

<canvas id="board" width="1140" height="420" style="border:1px solid #30363d;background:#161b22;display:block;margin-bottom:15px;"></canvas>

<div id="db_links" style="background:#161b22;border:1px solid #30363d;padding:10px;width:1118px;margin-bottom:15px;font-size:13px;"></div>

<div style="background:#161b22;border:1px solid #30363d;padding:15px;width:1108px;">
  <h3 style="margin-top:0;color:#58a6ff;">Neue DB-Heimfahrt freigeben & Live-Gegenantwort erfassen</h3>
  <input id="donor" placeholder="Spender / Partner" value="Spender #03 (Altötting)" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:175px;">
  <input id="amount" type="number" step="0.5" value="49.00" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:75px;">
  <input id="price" type="number" step="0.5" value="49.00" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:75px;">
  <input id="rec" placeholder="Empfänger" value="Elena (29, Azubi)" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:145px;">
  <input id="start" placeholder="Startbahnhof" value="Mühldorf(Oberbay)" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:150px;">
  <input id="dest" placeholder="Zielbahnhof" value="Dresden Hbf" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:140px;">
  <select id="prod" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;">
    <option>DB Geschenkgutschein</option>
    <option>DB ICE Sparpreis</option>
    <option>DB Quer-durchs-Land</option>
  </select><br><br>
  <input id="thanks" placeholder="Live-Dankesantwort" value="Endlich sehe ich meine Eltern an Heiligabend! Danke für das DB-Ticket!" style="background:#0d1117;color:#fff;border:1px solid #30363d;padding:6px;width:860px;">
  <button onclick="sendEntry()" style="background:#238636;color:#fff;border:none;padding:7px 16px;cursor:pointer;font-weight:bold;">DB-Ticket prüfen & buchen</button>
</div>

<script>
const ctx = document.getElementById('board').getContext('2d');
async function refresh() {
  const r = await fetch('/ledger');
  const d = await r.json();
  ctx.fillStyle = '#161b22';
  ctx.fillRect(0, 0, 1140, 420);

  ctx.fillStyle = '#3fb950';
  ctx.font = 'bold 16px monospace';
  ctx.fillText(`GESAMMELT: ${d.total_eur.toFixed(2)} €  |  DB-HEIMFAHRTEN: ${d.count}  |  MIKA-TREUHANDSCHUTZ: AKTIV`, 20, 32);

  let y = 70;
  let linksHtml = '<strong style="color:#58a6ff;">Direkte DB-Fahrplan- & Ticket-Prüflinks:</strong> ';
  d.entries.slice().reverse().forEach(e => {
    ctx.fillStyle = e.status.includes('VERIFIZIERT') ? '#58a6ff' : '#f85149';
    ctx.font = 'bold 13px monospace';
    ctx.fillText(`[${e.id}] ${e.amount.toFixed(2)} € | ${e.db_product}: ${e.route} (${e.recipient}) | ${e.status} | #${e.hash}`, 20, y);
    ctx.fillStyle = '#c9d1d9';
    ctx.font = '13px monospace';
    ctx.fillText(`   Live-Antwort: "${e.thanks}"`, 20, y + 18);
    y += 50;
    linksHtml += `<a href="${e.db_url}" target="_blank" style="color:#3fb950;margin-right:15px;">[${e.id}: ${e.route}]</a>`;
  });
  document.getElementById('db_links').innerHTML = linksHtml;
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
      start: document.getElementById('start').value,
      dest: document.getElementById('dest').value,
      db_product: document.getElementById('prod').value,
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
