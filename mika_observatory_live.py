SIMBAD_TARGETS = ["M31", "M42", "Sirius", "Vega", "Betelgeuse"]
def fetch_simbad_live(target="M31"):
    return {"target": target, "status": "lokal_gepuffert", "lambda": 1.0}
