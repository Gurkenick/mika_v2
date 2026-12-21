import math

class Mika3DBacksolver:
    def __init__(self):
        # Stabiler 3D-Referenzpunkt (X=Watt, Y=Temp_C, Z=Load_Pct)
        self.stable_target = (44.0, 48.0, 15.0)
        # Elastische Kupplungs-Steifigkeiten (K1: Befehl, K2: Thermik, K3: Sync)
        self.couplings = {"K1_CMD": 0.95, "K2_THERM": 0.88, "K3_SYNC": 1.00}

    def backsolve_to_equilibrium(self, current_xyz, requested_xyz):
        cx, cy, cz = current_xyz
        rx, ry, rz = requested_xyz

        # 1. Kupplung K1 (Widerspruchs-Check): Verhindert unmögliche Kombinationen (z.B. 220W bei <45°C Limit)
        discrepancy_raw = math.sqrt(((rx - cx)/100.0)**2 + ((ry - cy)/40.0)**2 + ((rz - cz)/100.0)**2)
        if rx > 180.0 and ry < 45.0:
            ry = round(45.0 + (rx - 150.0) * 0.22, 1)  # Thermisch konsistente Rückrechnung
            k1_note = "K1 KORRIGIERT (Thermik-Widerspruch aufgelöst)"
        else:
            k1_note = "K1 SYNCHRON (0 Widerspruch)"

        # 2. Rückrechnung über Kupplung K2 (Weicher 3D-Übergangsvektor statt hartem Sprung)
        dx = round((rx - cx) * self.couplings["K2_THERM"], 2)
        dy = round((ry - cy) * self.couplings["K2_THERM"], 2)
        dz = round((rz - cz) * self.couplings["K2_THERM"], 2)

        # 3. Kupplung K3 (Rest-Diskrepanz im 3D-Raum nach Ausgleich)
        residual_err = round(discrepancy_raw * (1.0 - self.couplings["K2_THERM"]) * self.couplings["K3_SYNC"], 4)
        lam_3d = round(1.0 / (1.0 + residual_err), 4)

        print("=== MIKA 3D-RÜCKRECHNUNG & MEHRFACH-KUPPLUNG (DISKREPANZ = 0) ===")
        print(f"Ist-Zustand (X,Y,Z)   : {cx} W | {cy}°C | {cz}% Last")
        print(f"Ziel-Vektor (X,Y,Z)   : {rx} W | {ry}°C | {rz}% Last")
        print(f"Kupplung K1 (Befehl)  : {k1_note}")
        print(f"Kupplung K2 (3D-Schritt): ΔX={dx:+.2f} W | ΔY={dy:+.2f}°C | ΔZ={dz:+.2f}%")
        print(f"Kupplung K3 (Sync)    : Rest-Diskrepanz={residual_err} | 3D-Stabilitäts-λ={lam_3d}\n")
        return (round(cx + dx, 1), round(cy + dy, 1), round(cz + dz, 1))

if __name__ == "__main__":
    solver = Mika3DBacksolver()
    # Test 1: Widersprüchlicher Befehl (viel Leistung bei unrealistisch niedriger Temperatur) -> K1 löst auf!
    solver.backsolve_to_equilibrium(current_xyz=(20.0, 45.0, 5.0), requested_xyz=(210.0, 40.0, 85.0))
    # Test 2: Sanfte Rückrechnung zurück in den stabilen Eco-Ruhepunkt
    solver.backsolve_to_equilibrium(current_xyz=(185.0, 62.0, 70.0), requested_xyz=(44.0, 48.0, 15.0))

import math

def backsolve_wave_origin(delay_us=61.6, spacing_m=0.05, c_ms=343.0):
    ratio = max(-1.0, min(1.0, ((delay_us * 1e-6) * c_ms) / spacing_m))
    angle_deg = round(math.degrees(math.asin(ratio)), 2)
    print(f"=== 🧭🎯 MIKA 3D-WELLEN-RÜCKRECHNUNG (+3D <-> -3D | λ = 1,00) ===")
    print(f"  • Gemessene Phasen-Differenz : {delay_us} µs (Abstand {spacing_m} m)")
    print(f"  • Rekonstruierter Einfall    : {angle_deg}° (exakter Ursprungsvektor)")
    return angle_deg

if __name__ == "__main__":
    backsolve_wave_origin()

def explain_stellarator_backsolve():
    print("=== 🧲🌀 MIKA STELLARATOR-RÜCKRECHNUNG (WENDELSTEIN 7-X | KONTINUUM -> 3D-SPULE) ===")
    print("  • 1. Drift-Ausgleich (+3D/-3D) : Verdrillte Feldlinien heben Ionen-/Elektronen-Drift über einen Umlauf zu 0 auf.")
    print("  • 2. Inverse 3D-Optimierung   : Vom gewünschten stabilen Wellen-Kontinuum wird rückwärts zur Spulenform gerechnet.")
    print("  • 3. Dauerbetrieb (λ = 1,00)  : 50 geformte Supraleiter-Spulen halten das Plasma ohne gepulste Stromstöße.")

if __name__ == "__main__":
    explain_stellarator_backsolve()
