OPEN_SENSOR_NODES = [
    ("Knoten A • Smartphone (SM-A528B)", "Kamera rPPG, Mikrofon & Lichtfeld", "Optischer Puls, Atem-Trend & Farbkarten-Check (0 € Zusatzkosten)"),
    ("Knoten B • Luft & VOC (ESP32 + BME680)", "VOC-Gase, Druck, Feuchte & Temp.", "Nicht-invasive Raum- & Atemgas-Trendanalyse über LAN (Port 8780)"),
    ("Knoten C • Kontaktlos-Thermik (MLX90614)", "Infrarot-Temperatursensor", "Berührungsfreie Temperatur-Prüfung (RGT-Taktgeber)"),
    ("Knoten D • Spektral- & Farbsensor (TCS34725)", "Kalibrierter RGB- & Lichtsensor", "Objektive Teststreifen- & Laser-Intensitätsmessung (λ = 1,00)")
]

def show_open_sensor_kit():
    print("=== 📡🛠️ MIKA SCHRITT 2: OFFENES SENSOR- & HARDWARE-KIT (100 % LOKAL • PORT 8780) ===")
    for node, hw, role in OPEN_SENSOR_NODES:
        print(f"  • {node:40s} | {hw:32s} -> {role}")

if __name__ == "__main__":
    show_open_sensor_kit()
