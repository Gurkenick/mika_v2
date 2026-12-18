def calc_crust_and_core_pressure(ice_loss_m=150.0, sea_rise_m=0.25):
    P_INNER_CORE_BAR = 3_500_000.0  # 3,5 Millionen Bar im inneren Erdkern
    RHO_ICE = 917.0                 # kg/m^3
    RHO_SEA = 1025.0                # kg/m^3
    G = 9.81

    # Druckentlastung unter schmelzendem Gebirgs-/Gletschereis (in Bar)
    ice_unload_bar = (RHO_ICE * G * ice_loss_m) / 100_000.0
    # Zusätzlicher Meeresbodendruck durch Schmelzwasser (in Bar)
    ocean_load_bar = (RHO_SEA * G * sea_rise_m) / 100_000.0
    # Verhältnis zum inneren Erdkern
    core_ratio = ocean_load_bar / P_INNER_CORE_BAR
    # Vulkan-Dekompressions-Lambda (kritisch ab ~15-20 Bar Entlastung über flachen Magmakammern)
    lam_volcano = round(1.0 + (ice_unload_bar / 50.0), 3)

    print("\n=== MIKA DRUCK-BILANZ: INNERER KERN VS. GLETSCHER- & VULKAN-KRUSTE ===")
    print(f"Druck im inneren Erdkern      : {P_INNER_CORE_BAR:,.0f} Bar")
    print(f"Meeresspiegel-Zusatzdruck     : +{ocean_load_bar:.4f} Bar (bei +{sea_rise_m} m Meeresspiegel)")
    print(f"Verhältnis Kern / Ozean-Hub   : 1 zu {int(1/core_ratio):,} (Kern bleibt völlig unbeeindruckt)")
    print(f"Gletscher-Entlastung an Land  : -{ice_unload_bar:.2f} Bar (bei -{ice_loss_m} m Eisdicke)")
    print(f"Vulkan-Dekompressions-Index λ : {lam_volcano} (erhöhte Magma-Aufstiegsneigung unter eisfreien Gipfeln)")

if __name__ == "__main__":
    calc_crust_and_core_pressure(ice_loss_m=150.0, sea_rise_m=0.25)
