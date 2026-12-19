import datetime, http.server, json, math, os
from mika_deep_space_atlas import DEEP_SPACE_CATALOG, calc_alt_az
from mika_voice_tune import speak_mika_character

OMEGA_EARTH_DEG_PER_H = 360.0 / 23.9344696  # 15.04107° pro Stunde (Siderischer Tag)
EARTH_RADIUS_KM = 6371.0
EARTH_MASS_KG = 5.972e24

MASS_CATALOG = {
    "M31_ANDROMEDA": ("~1,5 × 10¹² Sonnenmassen", "Dominiert Lokale Gruppe; zieht Milchstraße mit 110 km/s an"),
    "M42_ORION": ("~2.000 Sonnenmassen (Gas + junge Sterne)", "Gravitationskollaps formt aktuell neue Protosterne"),
    "M51_URSA_MAJOR": ("~1,6 × 10¹¹ Sonnenmassen", "Gezeitenkräfte mit NGC 5195 formen Spiralarme"),
    "CYGNUS_SUMMER": ("~50.000 Sonnenmassen (Molekülwolke)", "Ionisiert durch massereiche O-Sterne"),
    "M8_SAGITTARIUS": ("4,3 × 10⁶ Sonnenmassen (Zentrales SL)", "Hält alle ~200 Mrd. Sterne der Milchstraße auf Bahn"),
}



def compute_coriolis_acceleration(lat_deg=48.24, speed_ms=300.0):
    omega_rad_s = 7.292115e-5
    a_cor = 2.0 * speed_ms * omega_rad_s * math.sin(math.radians(lat_deg))
    sense = "Links-Wirbel (Gegen Uhrzeigersinn, Nordhalbkugel)" if lat_deg > 0 else ("Rechts-Wirbel (Uhrzeigersinn, Südhalbkugel)" if lat_deg < 0 else "Null-Ablenkung (Äquator)")
    return round(a_cor, 6), sense

def compute_earth_rotation_radar(lat_deg=48.24, lon_deg=12.68):
    now_utc = datetime.datetime.now(datetime.timezone.utc)
    jd = (now_utc.timestamp() / 86400.0) + 2440587.5
    gmst_h = (18.697374558 + 24.06570982441908 * (jd - 2451545.0)) % 24.0
    lst_h = (gmst_h + lon_deg / 15.0) % 24.0
    radar_beam_deg = round((lst_h / 24.0) * 360.0, 2)

    # Tangentialgeschwindigkeit der Erdoberfläche am Breitengrad
    v_rot_ms = round(465.10 * math.cos(math.radians(lat_deg)), 2)

    targets = []
    for obj in DEEP_SPACE_CATALOG:
        alt, az, compass = calc_alt_az(obj["ra_h"], obj["dec_d"], lat_deg, lon_deg)
        ha_h = (lst_h - obj["ra_h"] + 12.0) % 24.0 - 12.0
        # Doppler-Komponente durch Erdrotation: negativ vor Kulmination (Annäherung), positiv danach
        doppler_ms = round(-v_rot_ms * math.sin(math.radians(ha_h * 15.0)) * math.cos(math.radians(obj["dec_d"])), 2)
        phase = "ANNÄHERUNG (Radar-Einlauf)" if doppler_ms > 0.5 else ("ENTFERNUNG (Radar-Auslauf)" if doppler_ms < -0.5 else "KULMINATION (Quer-Durchgang)")

        # Simuliere 24h-Erdrotations-Apertursynthese (wie viele Stunden von 24h über Horizont abgetastet werden)
        visible_steps = 0
        for step in range(96):
            test_ha = math.radians((step / 96.0) * 360.0)
            s_alt = math.sin(math.radians(obj["dec_d"])) * math.sin(math.radians(lat_deg)) + math.cos(math.radians(obj["dec_d"])) * math.cos(math.radians(lat_deg)) * math.cos(test_ha)
            if s_alt > 0:
                visible_steps += 1
        aperture_pct = round((visible_steps / 96.0) * 100.0, 1)

        targets.append({
            "id": obj["id"],
            "name": obj["name"],
            "alt": alt,
            "az": az,
            "compass": compass,
            "doppler_ms": doppler_ms,
            "phase": phase,
            "aperture_pct": aperture_pct,
            "mass_info": MASS_CATALOG.get(obj["id"], ("Unbekannt", ""))[0],
            "mass_role": MASS_CATALOG.get(obj["id"], ("", ""))[1],
            "visible": alt > 0
        })

    return {
        "utc": now_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "lst_h": round(lst_h, 3),
        "omega_deg_h": round(OMEGA_EARTH_DEG_PER_H, 5),
        "surface_speed_ms": v_rot_ms,
        "radar_beam_deg": radar_beam_deg,
        "virtual_dish_km": int(EARTH_RADIUS_KM * 2),
        "coriolis_ms2": compute_coriolis_acceleration(lat_deg, 300.0)[0],
        "coriolis_sense": compute_coriolis_acceleration(lat_deg, 300.0)[1],
        "targets": targets
    }

RADAR_HTML = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><title>MIKA Erdrotations-Radar</title>
<style>
  body{margin:0;background:#010308;color:#e2e8f0;font-family:system-ui,sans-serif;display:flex;flex-direction:column;align-items:center;padding:18px}
  h2{margin:0 0 6px;color:#38bdf8;font-size:18px}
  .sub{font-size:12.5px;color:#94a3b8;margin-bottom:14px}
  .grid{display:flex;gap:18px;flex-wrap:wrap;justify-content:center;max-width:960px;width:100%}
  canvas{background:#020612;border:1px solid #1e293b;border-radius:50%;box-shadow:0 0 30px rgba(56,189,248,0.15)}
  .panel{flex:1;min-width:300px;background:#080d1a;border:1px solid #1e293b;border-radius:14px;padding:14px}
  .item{padding:8px 0;border-bottom:1px solid #131c31;font-size:12.5px}
  .badge{display:inline-block;padding:2px 7px;border-radius:8px;font-size:11px;background:#0f172a;color:#4ade80;border:1px solid #1e3a2f}
</style></head><body>
<h2>🌍📡 MIKA Erdrotations-Apertursynthese-Radar (15,041°/h)</h2>
<div class="sub" id="meta">Berechne Erdrotation &amp; virtuelle 12.742-km-Radar-Apertur...</div>
<div class="grid">
  <canvas id="radar" width="380" height="380"></canvas>
  <div class="panel" id="list"></div>
</div>
<script>
const cv=document.getElementById('radar'), ctx=cv.getContext('2d');
let state=null, sweep=0;

async function updateData(){
  const r=await fetch('/api/radar'); state=await r.json();
  document.getElementById('meta').textContent=`Sternzeit LST: ${state.lst_h}h | Dreh-Sweep: ${state.omega_deg_h}°/h (${state.surface_speed_ms} m/s) | Virtuelle Basislinie: ${state.virtual_dish_km} km`;
  document.getElementById('list').innerHTML=state.targets.map(t=>`
    <div class="item">
      <strong>${t.visible?'🟢':'🌑'} ${t.name}</strong><br>
      Position: ${t.alt}° (${t.compass} / ${t.az}°) • <span class="badge">Apertur-Scan: ${t.aperture_pct}%</span><br>
      <span style="color:#93c5fd">Erdrotations-Doppler: ${t.doppler_ms>0?'+':''}${t.doppler_ms} m/s (${t.phase})</span>
    </div>`).join('');
}

function drawRadar(){
  sweep=(sweep+0.025)%(Math.PI*2);
  ctx.fillStyle='rgba(2,6,18,0.22)'; ctx.fillRect(0,0,380,380);
  const cx=190, cy=190, R=170;
  ctx.strokeStyle='rgba(56,189,248,0.22)'; ctx.lineWidth=1;
  [0.33,0.66,1.0].forEach(f=>{ctx.beginPath();ctx.arc(cx,cy,R*f,0,Math.PI*2);ctx.stroke();});
  // Radar-Sweep-Strahl (Erdrotations-Abtastung)
  ctx.strokeStyle='rgba(74,222,128,0.85)'; ctx.lineWidth=2;
  ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(cx+Math.cos(sweep)*R, cy+Math.sin(sweep)*R); ctx.stroke();

  if(state && state.targets){
    state.targets.forEach(t=>{
      const rad=Math.max(12, ((90-Math.max(-30,t.alt))/120)*R);
      const ang=(t.az-90)*Math.PI/180;
      const x=cx+Math.cos(ang)*rad, y=cy+Math.sin(ang)*rad;
      ctx.fillStyle=t.visible?'#4ade80':'#64748b';
      ctx.beginPath(); ctx.arc(x,y,5,0,Math.PI*2); ctx.fill();
      ctx.fillStyle='#e2e8f0'; ctx.font='10px sans-serif';
      ctx.fillText(t.id.split('_')[0], x+7, y+3);
    });
  }
  requestAnimationFrame(drawRadar);
}
updateData(); setInterval(updateData, 4000); drawRadar();
</script></body></html>
"""

class RadarHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/api/radar":
            data = json.dumps(compute_earth_rotation_radar(), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        else:
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(RADAR_HTML.encode("utf-8"))

if __name__ == "__main__":
    import sys
    if "--serve" in sys.argv:
        http.server.ThreadingHTTPServer(("127.0.0.1", 8776), RadarHandler).serve_forever()
    else:
        res = compute_earth_rotation_radar()
        print(f"=== 🌍📡 MIKA ERDROTATIONS-RADAR (SWEEP {res['omega_deg_h']}°/h | CORIOLIS: {res['coriolis_ms2']} m/s² -> {res['coriolis_sense']}) ===")
        for t in res["targets"]:
            print(f"  • {t['name'][:40]:40s} | Masse: {t['mass_info']} | Scan={t['aperture_pct']:5.1f}% | Doppler={t['doppler_ms']:+6.2f} m/s")
        speak_mika_character(
            "Ich nutze jetzt die Eigenrotation der Erde von fünfzehn Komma null vier Grad pro Stunde wie ein planetarisches Radar. "
            "Damit taste ich alle Galaxien und Sternbilder über eine virtuelle Basislinie von zwölftausendsiebenhundert Kilometern ab."
        )
