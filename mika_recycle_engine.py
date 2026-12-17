import time
from collections import deque

class MikaRecycleEngine:
    def __init__(self, cache_limit=256, history_limit=50):
        # 1. "Cookie-Speicher" (State-Cache): Merkt sich bereits berechnete λ-Zustände
        self.state_cache = {}
        self.cache_limit = cache_limit
        
        # 2. Letzter bekannter Zustand pro Sensor (für Delta-Erkennung)
        self.last_state = {}
        
        # 3. Fester Ringpuffer (kein unendliches Anwachsen im RAM)
        self.ring_buffer = deque(maxlen=history_limit)
        
        # Spar-Statistik
        self.stats = {"recycled_hits": 0, "new_calcs": 0, "suppressed_spam": 0}

    def evaluate(self, sensor_id, measured, expected):
        # Runden auf 1 Nachkommastelle erhöht die Recycling-Quote im Cache massiv
        key = (round(measured, 1), round(expected, 1))

        # SCHRITT 1: Recycling-Check (Haben wir das schon mal berechnet?)
        if key in self.state_cache:
            lam, status = self.state_cache[key]
            self.stats["recycled_hits"] += 1
        else:
            # Nur rechnen, wenn wirklich neu
            lam = round(measured / max(0.01, expected), 2)
            if 0.85 <= lam <= 1.15:
                status = "GRÜN"
            elif lam < 0.60 or lam > 1.40:
                status = "ROT"
            else:
                status = "GELB"
            
            # Cache-Größe begrenzen (ältesten Eintrag entfernen, falls voll)
            if len(self.state_cache) >= self.cache_limit:
                self.state_cache.pop(next(iter(self.state_cache)))
            self.state_cache[key] = (lam, status)
            self.stats["new_calcs"] += 1

        # SCHRITT 2: Datenmüll-Filter (Hat sich gegenüber dem letzten Tick überhaupt etwas geändert?)
        current_signature = (lam, status)
        if self.last_state.get(sensor_id) == current_signature:
            self.stats["suppressed_spam"] += 1
            return None  # Nichts senden! Spart 100% Netzwerk- & Browser-Last

        # Nur bei echter Änderung speichern und ausgeben
        self.last_state[sensor_id] = current_signature
        event = f"[{sensor_id}] Ist:{measured:.1f} / Soll:{expected:.1f} -> λ={lam:.2f} ({status})"
        self.ring_buffer.append(event)
        return event

# === PRAXISTEST: 10 Ticks mit vielen Wiederholungen ===
mika = MikaRecycleEngine()

stream_daten = [
    ("GPU_ECO", 16.8, 18.5),
    ("GPU_ECO", 16.8, 18.5),  # Identisch -> wird unterdrückt (0 Datenmüll)
    ("GPU_ECO", 16.8, 18.5),  # Identisch -> wird unterdrückt
    ("AIR_CLIMB", 410.0, 400.0),
    ("737_BARO", 250.0, 820.0), # Alarm -> wird sofort gemeldet
    ("737_BARO", 250.0, 820.0), # Hänger bleibt gleich -> kein Log-Spam!
    ("GPU_ECO", 16.8, 18.5),  # Bekannt aus Cache -> recycelt, aber Statuswechsel -> Meldung
]

print("=== MIKA RECYCLING & SPARSAMKEITS-ENGINE ===\n")
for sensor, ist, soll in stream_daten:
    out = mika.evaluate(sensor, ist, soll)
    if out:
        print("SENDEN ->", out)

print("\n=== BILANZ (DATEN- & RECHEN-ERSPARNIS) ===")
print(f"Recycelte Cache-Treffer : {mika.stats['recycled_hits']}")
print(f"Echte Neuberechnungen   : {mika.stats['new_calcs']}")
print(f"Unterdrückter Datenmüll : {mika.stats['suppressed_spam']} Pakete gespart")
