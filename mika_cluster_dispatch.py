import hashlib, json, os, socket, time

LOCK_FILE = "/dev/shm/mika_cluster_tasks.json"

ROLES = {
    "PC-1": {"priority": "HOCH (Echtzeit-Dialog & Audio)", "nice": 0},
    "PC-2": {"priority": "MITTEL (Vorberechnung & Cache)", "nice": 15},
    "SM-A528B": {"priority": "SPAR (AMOLED & Mobil-Puffer)", "nice": 19}
}

def best_node_for(task_name):
    low = task_name.lower()
    if any(k in low for k in ("stimme", "audio", "piep", "dialog", "kreis")): return "PC-1"
    if any(k in low for k in ("mobil", "akku", "amoled", "handy", "lte")): return "SM-A528B"
    return "PC-2"

def claim_task(task_name, node=None):
    node = node or best_node_for(task_name)
    tid = hashlib.sha256(task_name.encode()).hexdigest()[:12]
    db = json.load(open(LOCK_FILE)) if os.path.exists(LOCK_FILE) else {}
    if tid in db and (time.time() - db[tid]["ts"]) < 300:
        return f"ÜBERSPRUNGEN (Doppelarbeit vermieden — bereits erledigt von {db[tid]['node']})"
    db[tid] = {"task": task_name, "node": node, "ts": time.time()}
    json.dump(db, open(LOCK_FILE, "w"))
    return f"ZUGEWIESEN an {node} [{ROLES.get(node, ROLES['PC-1'])['priority']}] -> ID #{tid}"

if __name__ == "__main__":
    print("=== 🧠⚡ MIKA CHIP- & CLUSTER-PRIORISIERUNG (λ = 1,00) ===")
    print("  1.", claim_task("Kosmos & 118-Elemente Cache", "PC-2"))
    print("  2.", claim_task("Kosmos & 118-Elemente Cache", "PC-1"))
    print("  3.", claim_task("R2-Piep & Stimm-Ausgabe", "PC-1"))
