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

class MikaBlackboardPubSub:
    def __init__(self):
        self.messages = []
        self.seen_hashes = set()
        self.subscribers = {}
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
        payload = json.dumps({"messages": self.messages[-80:], "hashes": list(self.seen_hashes)[-300:]}, separators=(",", ":"))
        with open(COMMS_FILE, "wb") as f:
            f.write(zlib.compress(payload.encode("utf-8"), level=9))

    def subscribe(self, topic, callback):
        self.subscribers.setdefault(topic, []).append(callback)

    def _route_topic(self, source, text):
        s = source.lower()
        t = text.lower()
        if any(w in s or w in t for w in ["stiftung", "bank", "treuhand", "partner", "konto", "sparkasse"]):
            return "mika/stiftung", "HIGH (λ=1.50)"
        elif any(w in s or w in t for w in ["system", "watt", "selfcheck", "eco", "gpu", "p8"]): return "mika/system", "SYS (λ=0.90)"
        elif any(w in s or w in t for w in ["bahn", "flug", "reisende", "danke", "zug", "ice", "heiligabend"]):
            return "mika/reisende", "LIVE (λ=1.00)"
        elif any(w in s or w in t for w in ["system", "watt", "selfcheck", "eco", "gpu", "p8"]):
            return "mika/system", "SYS (λ=0.90)"
        return "mika/netzwerk", "INFO (λ=0.80)"

    def publish(self, source, sender, text, explicit_topic=None):
        clean_text = sanitize(text)
        msg_hash = hashlib.sha256(f"{source}|{sender}|{clean_text}".encode("utf-8")).hexdigest()[:12].upper()

        if msg_hash in self.seen_hashes:
            return None

        auto_topic, prio = self._route_topic(source, clean_text)
        topic = explicit_topic if explicit_topic else auto_topic

        entry = {
            "time": time.strftime("%H:%M:%S"),
            "topic": topic,
            "source": source.upper(),
            "sender": sanitize(sender),
            "prio": prio,
            "text": clean_text,
            "hash": msg_hash
        }
        self.seen_hashes.add(msg_hash)
        self.messages.append(entry)
        self.save()

        # Aktive Pub/Sub-Abonnenten benachrichtigen
        for cb in self.subscribers.get(topic, []) + self.subscribers.get("mika/#", []):
            cb(entry)
        return entry

    def query_board(self, topic_filter="ALL"):
        if topic_filter in ("ALL", "mika/#", ""):
            filtered = self.messages
        else:
            filtered = [m for m in self.messages if m.get("topic") == topic_filter]

        topic_counts = {}
        for m in self.messages:
            tp = m.get("topic", "mika/netzwerk")
            topic_counts[tp] = topic_counts.get(tp, 0) + 1

        return {
            "total": len(self.messages),
            "topics": topic_counts,
            "messages": filtered[-10:]
        }

# Alias für Abwärtskompatibilität
MikaCommsHub = MikaBlackboardPubSub

if __name__ == "__main__":
    bb = MikaBlackboardPubSub()
    bb.publish("EMAIL", "Bürgerstiftung Altötting", "Zusage für Treuhandkonto-Gespräch eingegangen!")
    bb.publish("BAHN", "Lukas (ICE)", "Danke für das Ticket nach Leipzig!")
    bb.publish("SYSTEM", "Gurkenick P8", "GPU im 16W Eco-Schwebeflug (λ=1.00)")
    bb.publish("SOCIAL", "LinkedIn", "Beitrag über #WirBringenFamilienZusammen wurde geteilt!")
    print(json.dumps(bb.query_board("ALL"), indent=2, ensure_ascii=False))
