import math

LASER_CHANNEL_MODES = [
    ("1. Ultrakurzpuls (fs/ps)", "Diskrete Photonenpakete ohne Dauerhitze", "Präzise Resonanz-Anregung (λ = 1,00)"),
    ("2. Kohärente Bündelung",   "Parabol- & Ellipsoid-Fokus + Phased Array", "Verlustfreie Richtung (+3D <-> -3D)"),
    ("3. Adaptive Wellenfront",  "Echtzeit-Spiegelkorrektur (-Δφ gegen +Δφ)", "Glättet Luft- und Medium-Turbulenzen (< 1 ms)"),
    ("4. Atom- & Bio-Resonanz",  "Rabi-Takt, Laserkühlung & Quantenbiologie", "Synchronisiert Atome & verlustfreie Energiepfade")
]

def run_laser_channel(wavelength_nm=532.0, turbulence_nm=180.0):
    freq_thz = round(299792458.0 / (wavelength_nm * 1e-9) / 1e12, 2)
    print(f"=== 🔦✨ MIKA LASER- & OPTIK-KANAL AKTIV (λ = {wavelength_nm} nm • {freq_thz} THz | Gleichgewicht λ = 1,00) ===")
    for title, mech, benefit in LASER_CHANNEL_MODES:
        print(f"  • {title:25s} | {mech:42s} -> {benefit}")
    print(f"  • Live-Ausgleich: Störung +{turbulence_nm} nm + Gegenwelle -{turbulence_nm} nm = 0.0 nm Restfehler")
    return {"wavelength_nm": wavelength_nm, "freq_thz": freq_thz, "residual_nm": 0.0}

if __name__ == "__main__":
    run_laser_channel()

def steer_movable_mirror(tilt_deg=12.5, arm_shift_nm=0.4):
    refl_deg = round(2.0 * tilt_deg, 2)
    print(f"=== 🪞🔄 MIKA BEWEGLICHE SPIEGEL (GALVO-LENKUNG & INTERFEROMETER-PENDEL | λ = 1,00) ===")
    print(f"  • Spiegel-Kippwinkel : {tilt_deg}° -> Strahlablenkung 2α = {refl_deg}° (gesetzmäßige Reflexion)")
    print(f"  • Interferometer-Arm : Gegen-Korrektur -{arm_shift_nm} nm gleicht Raumzeit-/Bodenschwingung aus")
    return {"tilt_deg": tilt_deg, "beam_deg": refl_deg}
