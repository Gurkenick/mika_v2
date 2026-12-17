import hashlib
import json
import os
import re
import time
import zlib

COMMS_FILE = os.path.expanduser("~/mika_v2/mika_comms_hub.bin")

def sanitize(text):
    text = re.sub(r'[A-Z]{2}\d{2}[A-Z0-9\s]{10,30}', '[IBAN-GESCHÜTZT]', text)
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[EMAIL-GESCHÜTZT]', text)
    text = re.sub(r'\+?\d[\d\s\-]{7,}\d', '[TEL-GESCHÜTZT]', text)
    return text.strip()

class MikaCommsHub:
    def __init__(self):
        self.messages = []
        self.seen_hashes = set()
        self._load()

    def _load(self):
        if os.path.exists(COMMS_FILE):
            try:
                with open(COMMS_FILE, "rb") as f:
                    data = json.loads(zlib.decompress(f.read()).decode("utf-8"))
                    self.messages = data.get("messages", [])
                    self.seen_hashes = set(data.get("hashes", []))
            except Exception:
                pass

    def save(self):
        payload = json.dumps({"messages": self.messages[-50:], "hashes": list(self.seen_hashes)[-200:]}, separators=(",", ":"))
        with open(COMMS_FILE, "wb") as f:
            f.write(zlib.compress(payload.encode("utf-8"), level=9))

    def _classify_priority(self, channel, text):
        t = text.lower()
        if any(w in t for w in ["bank", "stiftung", "treuhand", "partner", "zusage", "spende", "konto"]):
            return "HIGH (λ=1.50 | PARTNER/TREUHAND)"
        elif any(w in t for w in ["danke", "zug", "flug", "heiligabend", "familie", "ticket"]):
            return "LIVE (λ=1.00 | REISENDEN-ECHO)"
        return "INFO (λ=0.80 | NETZWERK)"

    def ingest(self, channel, sender, text):
        clean_text = sanitize(text)
        msg_hash = hashlib.sha256(f"{channel}|{sender}|{clean_text}".encode("utf-8")).hexdigest()[:12].upper()

        # Recycling-Check: Doppelte Nachrichten / Auto-Responder nicht doppelt speichern
        if msg_hash in self.seen_hashes:
            return f"[RECYCLED] Duplikat aus '{channel}' unterdrückt (#{msg_hash})"

        prio = self._classify_priority(channel, clean_text)
        entry = {
            "time": time.strftime("%H:%M:%S"),
            "channel": channel.upper(),
            "sender": sanitize(sender),
            "prio": prio,
            "text": clean_text,
            "hash": msg_hash
        }
        self.seen_hashes.add(msg_hash)
        self.messages.append(entry)
        self.save()
        return f"[{entry['channel']}] {prio} | {entry['sender']}: {clean_text}"

    def summarize_all(self):
        counts = {}
        for m in self.messages:
            counts[m["channel"]] = counts.get(m["channel"], 0) + 1
        return {
            "total": len(self.messages),
            "channels": counts,
            "latest": self.messages[-5:]
        }

if __name__ == "__main__":
    hub = MikaCommsHub()
    print("=== MIKA MULTI-CHANNEL KOMMUNIKATIONS-HUB ===\n")
    print(hub.ingest("EMAIL-STIFTUNG", "Bürgerstiftung", "Interesse an Treuhand-Kooperation für Weihnachtstickets!"))
    print(hub.ingest("DB-REISENDE", "Lukas (ICE)", "Sitze im Zug nach Leipzig, danke für das Ticket!"))
    print(hub.ingest("SOCIAL-MEDIA", "LinkedIn-User", "Starke Open-Source-Idee, habe es geteilt!"))
    print(hub.ingest("EMAIL-STIFTUNG", "Bürgerstiftung", "Interesse an Treuhand-Kooperation für Weihnachtstickets!"))  # Duplikat-Test

    summary = hub.summarize_all()
    print(f"\nGesamt-Übersicht: {summary['total']} Nachrichten über Kanäle: {summary['channels']}")
