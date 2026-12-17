from mika_system_lambda import compute_global_lambda
import json, os, subprocess

lvl = open("/tmp/mika_defcon_level").read().strip() if os.path.exists("/tmp/mika_defcon_level") else "0"
gpu = subprocess.getoutput("nvidia-smi --query-gpu=pstate,power.limit,power.draw,temperature.gpu --format=csv,noheader")
rmem = json.load(open("/home/nick/mika_v2/mika_radar_memory.json")) if os.path.exists("/home/nick/mika_v2/mika_radar_memory.json") else {}
tmem = json.load(open("/home/nick/mika_v2/mika_tower_knowledge.json")) if os.path.exists("/home/nick/mika_v2/mika_tower_knowledge.json") else {}

print("=== MIKA LIVE-STATUS-ÜBERSICHT (ALLE 4 SÄULEN) ===")
print(f"[1] Immunsystem: STUFE {lvl} | GPU: {gpu}")
print(f"[2] Radar-Basis: Zyklus #{rmem.get('cycles', 0)} | Ø Flüge: {rmem.get('avg_flights', 0):.1f} | Kruste b-Wert: {rmem.get('b_value_baseline', 0)}")
print(f"[3] Triebwerke:  {tmem.get('engine_counts', {})}")
print(f"[4] Tower-Lern:  {tmem.get('learned_starts', {})}")

print(f"[5] Lambda-Sensor: {tmem.get('last_lambda', 'Warte auf naechsten Scan...')}")

tot, st, hw, sky, eng = compute_global_lambda()
print(f"[6] System-Lambda: λ = {tot:.2f} [{st}] (HW:{hw} | Sky:{sky} | Eng:{eng})")
