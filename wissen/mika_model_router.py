MODELS = [
    {"name": "Stufe-1: Direkt-Formel / Hash",    "precision": 0.99, "ms": 0.4,   "watt": 1.5,  "tasks": {"HASH", "LEDGER", "LOOKUP"}},
    {"name": "Stufe-2: MIKA Physik-Heuristik",   "precision": 0.94, "ms": 12.0,  "watt": 18.0, "tasks": {"FUSION", "BATTERY", "FLOW", "GEODESY"}},
    {"name": "Stufe-3: Großes 3D / Deep-Modell", "precision": 0.98, "ms": 850.0, "watt": 115.0,"tasks": {"3D_RENDER", "FULL_SIM"}},
]

def select_optimal_model(task_type, max_budget_w=65.0):
    candidates = [m for m in MODELS if task_type in m["tasks"] and m["watt"] <= max_budget_w]
    if not candidates:
        candidates = [min(MODELS, key=lambda x: x["watt"])]

    # Effizienz-Score: Genauigkeit pro Millisekunde und Watt
    best = max(candidates, key=lambda m: (m["precision"] * 1000.0) / (m["ms"] * m["watt"]))
    lam_eff = round(best["precision"] / (best["watt"] / max_budget_w), 2)

    print(f"Aufgabe '{task_type:9s}' -> Gewählt: {best['name']:32s} ({best['ms']} ms | {best['watt']} W | λ_Eff={lam_eff})")

if __name__ == "__main__":
    print("=== MIKA AUTOMATISCHER MODELL-ROUTER (GENAUIGKEIT VS. RESSOURCEN) ===\n")
    for t in ("HASH", "FUSION", "BATTERY", "3D_RENDER"):
        select_optimal_model(t, max_budget_w=120.0)
