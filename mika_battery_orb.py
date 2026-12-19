import http.server
import json
import os
import subprocess

HTML_ORB = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>MIKA Live-Kugel</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;display:flex;align-items:center;justify-content:center;font-family:sans-serif}
  canvas{display:block}
  #top{position:fixed;top:24px;color:#4cd964;font-size:15px;font-weight:600;letter-spacing:0.8px;text-align:center}
  #info{position:fixed;bottom:24px;color:rgba(255,255,255,0.55);font-size:13px;letter-spacing:0.8px;text-align:center}
</style></head><body>
<div id="top">ERSPARNIS: LÄDT...</div>
<canvas id="c"></canvas>
<div id="info">MIKA ORB • VERBINDE...</div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),info=document.getElementById('info'),topEl=document.getElementById('top');
let w,h,soc=50,charging=false,temp=28,mv=3850,savedW=42.0,oldW=115.0,nowW=73.0,t=0;
function resize(){w=c.width=innerWidth;h=c.height=innerHeight;}
window.onresize=resize;resize();

async function sync(){
  try{
    const r=await fetch('/batt');const d=await r.json();
    soc=d.soc;charging=d.charging;temp=d.temp;mv=d.mv;
    savedW=d.saved_w;oldW=d.old_w;nowW=d.now_w;
    topEl.textContent=`⚡ -${savedW.toFixed(1)} W GESPART (${nowW.toFixed(1)} W statt ${oldW.toFixed(0)} W)`;
    const mode=soc>=80?'• 80% ECO-SCHWEBE AKTIV':(charging?'• +/- WELLEN-LADUNG':'• LEBENDIG-SCHWEBE');
    info.textContent=`${soc}% • ${mv} mV • ${temp}°C ${mode}`;
  }catch(e){}
}
setInterval(sync,2500);sync();

function draw(){
  // Lebendige +/- Schwingungsfrequenz (passt sich an Laden & Ersparnis an)
  t+=charging?0.06:0.032;
  ctx.fillStyle='rgba(0,0,0,0.25)';
  ctx.fillRect(0,0,w,h);

  const cx=w/2,cy=h/2;
  const maxR=Math.min(w,h)*0.36;
  const minR=Math.min(w,h)*0.08;

  // 80%-Eco-Schwelle als feiner Ziel-Ring
  const r80=minR+(maxR-minR)*0.80;
  ctx.beginPath();
  ctx.arc(cx,cy,r80,0,Math.PI*2);
  ctx.strokeStyle=soc>=80?'rgba(41,151,255,0.55)':'rgba(255,255,255,0.16)';
  ctx.setLineDash([5,5]);
  ctx.lineWidth=1.5;
  ctx.stroke();
  ctx.setLineDash([]);

  // Basis-Radius + lebendige +/- Sinus-Schwingung (immer im + / - Bereich)
  const baseR=minR+(maxR-minR)*(soc/100);
  const amp=charging?14.0:8.5;
  const bioSine=(Math.sin(t)*amp)+(Math.sin(t*2.17)*(amp*0.35)); // schwingt weich + und -
  const r=Math.max(18,baseR+bioSine);

  // Farbe: Rot (leer) -> Violett/Türkis (mittel) -> Tiefblau (>=80% Eco-Schwelle)
  const hue=soc>=80?215:Math.round((soc/80)*215);
  const sat=92,light=54;

  // Pulsierende +/- Wellenringe (nach außen & innen)
  const ringCount=charging?3:2;
  for(let i=0;i<ringCount;i++){
    const waveOffset=Math.sin(t-i*1.1)*18;
    const wr=Math.max(12,r+14+waveOffset);
    ctx.beginPath();
    ctx.arc(cx,cy,wr,0,Math.PI*2);
    ctx.strokeStyle=`hsla(${hue},${sat}%,${light}%,${0.28-i*0.07})`;
    ctx.lineWidth=2;
    ctx.stroke();
  }

  // Lebendige 3D-Kugel
  const g=ctx.createRadialGradient(cx-r*0.28,cy-r*0.28,r*0.08,cx,cy,r);
  g.addColorStop(0,`hsla(${hue},${sat}%,80%,0.98)`);
  g.addColorStop(0.55,`hsla(${hue},${sat}%,${light}%,0.92)`);
  g.addColorStop(1,`hsla(${hue},${sat}%,20%,0.18)`);

  ctx.beginPath();
  ctx.arc(cx,cy,r,0,Math.PI*2);
  ctx.fillStyle=g;
  ctx.fill();

  // Anzeige in der Kugel: Prozent + aktueller +/- Sinus-Hub
  const deltaSign=bioSine>=0?'+':'';
  ctx.fillStyle='rgba(255,255,255,0.92)';
  ctx.font=`700 ${Math.max(15,Math.round(r*0.27))}px sans-serif`;
  ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.fillText(`${soc}%`,cx,cy-6);
  ctx.font=`400 ${Math.max(11,Math.round(r*0.14))}px sans-serif`;
  ctx.fillStyle='rgba(255,255,255,0.65)';
  ctx.fillText(`${deltaSign}${bioSine.toFixed(1)} Hz/Δ`,cx,cy+14);

  requestAnimationFrame(draw);
}
draw();
</script></body></html>"""

def get_live_telemetry():
    # 1. Handy-Akku über ADB
    soc, mv, temp, charging = 50, 3850, 26.0, True
    try:
        raw = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8", timeout=1.0)
        vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
        soc = int(vals.get("level", 50))
        mv = int(vals.get("voltage", 3850))
        temp = round(int(vals.get("temperature", 260)) / 10.0, 1)
        charging = any(vals.get(k) == "true" for k in ("AC powered", "USB powered", "Wireless powered"))
    except Exception:
        pass

    # 2. Live-Watt-Ersparnis (Aktueller PC-Verbrauch vs. alter 115W-Basiswert)
    old_w = 115.0
    try:
        gpu_w = float(subprocess.check_output(["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"], encoding="utf-8", timeout=1.0).strip())
        cpu_w = os.getloadavg()[0] * 14.0 + 18.0
        now_w = round(gpu_w + cpu_w, 1)
    except Exception:
        now_w = 44.0
    saved_w = round(max(0.0, old_w - now_w), 1)

    return {"soc": soc, "mv": mv, "temp": temp, "charging": charging, "old_w": old_w, "now_w": now_w, "saved_w": saved_w}

class OrbHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/batt":
            data = json.dumps(get_live_telemetry()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        else:
            body = HTML_ORB.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8767), OrbHandler).serve_forever()
