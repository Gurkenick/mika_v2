import json
import os
import zlib
from collections import deque

class MikaPersistentEngine:
    def __init__(self, cookie_file=os.path.expanduser("~/mika_v2/mika_cookies.bin"), cache_limit=1024):
        self.cookie_file = cookie_file
        self.legacy_json = os.path.expanduser("~/mika_v2/mika_cookies.json")
        self.cache_limit = cache_limit
        self.state_cache = self._load_cookies()
        self.last_state = {}
        self.ring_buffer = deque(maxlen=50)
        self.stats = {"recycled_hits": 0, "new_calcs": 0, "suppressed_spam": 0}

    def _load_cookies(self):
        # 1. Komprimierte Binärdatei laden
        if os.path.exists(self.cookie_file):
            try:
                with open(self.cookie_file, "rb") as f:
                    raw = zlib.decompress(f.read())
                    return json.loads(raw.decode("utf-8"))
            except Exception:
                pass
        # 2. Falls vorhanden: Alte JSON-Cookies einmalig migrieren & komprimieren
        if os.path.exists(self.legacy_json):
            try:
                with open(self.legacy_json, "r") as f:
                    data = json.load(f)
                os.remove(self.legacy_json)  # Alten unkomprimierten Müll aufräumen
                return data
            except Exception:
                pass
        return {}

    def save_cookies(self):
        # Maximale Kompression (Level 9) -> spart ~85% Platz
        packed = zlib.compress(json.dumps(self.state_cache, separators=(",", ":")).encode("utf-8"), level=9)
        with open(self.cookie_file, "wb") as f:
            f.write(packed)

    def evaluate(self, sensor_id, measured, expected):
        key = f"{round(measured, 1)}:{round(expected, 1)}"

        if key in self.state_cache:
            lam, status = self.state_cache[key]
            self.stats["recycled_hits"] += 1
        else:
            lam = round(measured / max(0.01, expected), 2)
            if 0.85 <= lam <= 1.15:
                status = "GRÜN"
            elif lam < 0.60 or lam > 1.40:
                status = "ROT"
            else:
                status = "GELB"

            if len(self.state_cache) >= self.cache_limit:
                self.state_cache.pop(next(iter(self.state_cache)))
            self.state_cache[key] = [lam, status]
            self.stats["new_calcs"] += 1

        sig = (lam, status)
        if self.last_state.get(sensor_id) == sig:
            self.stats["suppressed_spam"] += 1
            return None

        self.last_state[sensor_id] = sig
        return f"[{sensor_id}] λ={lam:.2f} ({status})"
