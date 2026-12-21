import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import zlib

ARCHIVE_FILE = os.path.expanduser("~/mika_v2/mika_web_index.bin")

def strip_html_ballast(raw_html):
    # 1. Skripte, Styles und Kommentare komplett entfernen
    clean = re.sub(r'<(script|style|noscript|svg|nav|footer)[^>]*>.*?</\1>', ' ', raw_html, flags=re.DOTALL | re.IGNORECASE)
    # 2. Titel extrahieren
    m_title = re.search(r'<title[^>]*>(.*?)</title>', raw_html, flags=re.DOTALL | re.IGNORECASE)
    title = html.unescape(re.sub(r'\s+', ' ', m_title.group(1))).strip() if m_title else "Ohne Titel"
    # 3. Alle restlichen HTML-Tags entfernen & Whitespace verdichten
    text = re.sub(r'<[^>]+>', ' ', clean)
    text = html.unescape(re.sub(r'\s+', ' ', text)).strip()
    return title, text

class MikaWebArchiver:
    def __init__(self):
        self.docs = self._load()

    def _load(self):
        if os.path.exists(ARCHIVE_FILE):
            try:
                with open(ARCHIVE_FILE, "rb") as f:
                    return json.loads(zlib.decompress(f.read()).decode("utf-8"))
            except Exception:
                pass
        return {}

    def save(self):
        raw = json.dumps(self.docs, separators=(",", ":")).encode("utf-8")
        packed = zlib.compress(raw, level=9)
        with open(ARCHIVE_FILE, "wb") as f:
            f.write(packed)
        return len(raw), len(packed)

    def index_url(self, url):
        t0 = time.perf_counter()
        req = urllib.request.Request(url, headers={"User-Agent": "MIKA-Offline-Archiver/2.0 (Eco-Delta)"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            raw_bytes = resp.read()
            html_str = raw_bytes.decode("utf-8", errors="ignore")

        title, clean_text = strip_html_ballast(html_str)
        content_hash = hashlib.sha256(clean_text.encode("utf-8")).hexdigest()[:16].upper()

        # Delta-Prüfung: Hat sich der Inhalt überhaupt geändert?
        existing = self.docs.get(url)
        if existing and existing.get("hash") == content_hash:
            dt = (time.perf_counter() - t0) * 1000
            return f"[DELTA-SKIP] Keine Änderung bei '{title}' (0 Bytes geschrieben | {dt:.1f} ms)"

        self.docs[url] = {
            "title": title,
            "url": url,
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "hash": content_hash,
            "raw_len": len(raw_bytes),
            "clean_len": len(clean_text),
            "text": clean_text
        }
        raw_sz, pack_sz = self.save()
        ratio = round(len(raw_bytes) / max(1, len(clean_text.encode("utf-8"))), 1)
        dt = (time.perf_counter() - t0) * 1000
        return f"[ARCHIVIERT] '{title}' | {len(raw_bytes)//1024} KB HTML -> {len(clean_text)//1024} KB Text ({ratio}x kleiner) | Gesamt-Index: {pack_sz} Bytes ({dt:.0f} ms)"

    def search(self, query):
        t0 = time.perf_counter()
        q = query.lower().strip()
        hits = []
        for url, doc in self.docs.items():
            txt_low = doc["text"].lower()
            if q in txt_low or q in doc["title"].lower():
                idx = txt_low.find(q)
                start = max(0, idx - 60)
                snippet = doc["text"][start:start + 180].replace("\n", " ")
                hits.append((doc["title"], url, snippet))
        dt = (time.perf_counter() - t0) * 1000
        return hits, dt

if __name__ == "__main__":
    arch = MikaWebArchiver()
    if len(sys.argv) >= 3 and sys.argv[1] == "wiki":
        topic = "_".join(sys.argv[2:])
        url = "https://de." + "wikipedia.org/wiki/" + urllib.parse.quote(topic)
        print(arch.index_url(url))
        hits, ms = arch.search(sys.argv[2])
        print(f"=== OFFLINE-SUCHE ({len(hits)} Treffer in {ms:.2f} ms) ===")
        for title, u, snip in hits:
            print(f"\n* {title}\n  ...{snip}...")
    elif len(sys.argv) >= 3 and sys.argv[1] == "add":
        print(arch.index_url(sys.argv[2]))
    elif len(sys.argv) >= 3 and sys.argv[1] == "search":
        hits, ms = arch.search(" ".join(sys.argv[2:]))
        print(f"=== OFFLINE-SUCHE ({len(hits)} Treffer in {ms:.2f} ms) ===")
        for title, url, snip in hits:
            print(f"\n* {title} ({url})\n  ...{snip}...")
    else:
        # Demo-Lauf: Eigenes GitHub-Repo + Live-Demo archivieren & durchsuchen
        print(arch.index_url("https://github.io"))
        print(arch.index_url("https://github.io"))  # Zweiter Aufruf -> Delta-Skip!
        hits, ms = arch.search("Zweckbindung")
        print(f"\nOffline-Suche nach 'Zweckbindung' -> {len(hits)} Treffer in {ms:.2f} ms")
