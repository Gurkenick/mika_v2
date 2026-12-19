import http.server
import json
import os
import subprocess

HTML_ORB = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>MIKA Wasserwellen</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;display:flex;align-items:center;justify-content:center;font-family:sans-serif}
  canvas{display:block;touch-action:none}
  #top{position:fixed;top:24px;color:#4cd964;font-size:15px;font-weight:600;letter-spacing:0.8px;text-align:center;pointer-events:none}
  #info{position:fixed;bottom:24px;color:rgba(255,255,255,0.55);font-size:13px;letter-spacing:0.8px;text-align:center;pointer-events:none}
</style></head><body>
<div id="top">ERSPARNIS: LÄDT...</div>
<canvas id="c"></canvas>
<div id="info">MIKA WASSER • VERBINDE...</div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),info=document.getElementById('info'),topEl=document.getElementById('top');
let w,h,soc=50,charging=false,temp=28,mv=3850,savedW=42.0,oldW=115.0,nowW=73.0,t=0;
const ripples=[];

function resize(){w=c.width=innerWidth;h=c.height=innerHeight;}
window.onresize=resize;resize();

async function sync(){
  try{
    const r=await fetch('/batt');const d=await r.json();
    soc=d.soc;charging=d.charging;temp=d.temp;mv=d.mv;
    savedW=d.saved_w;oldW=d.old_w;nowW=d.now_w;
    topEl.textContent=`⚡ -${savedW.toFixed(1)} W GESPART (${nowW.toFixed(1)} W statt ${oldW.toFixed(0)} W)`;
    const mode=soc>=80?'• 80% ECO-SEE':(charging?'• WELLEN-IMPULS AKTIV':'• RUHIGES WASSER');
    info.textContent=`${soc}% • ${mv} mV • ${temp}°C ${mode}`;
  }catch(e){}
}
setInterval(sync,2500);sync();

// Homogene Interpolation zwischen Rot (255, 59, 48) und Blau (41, 151, 255)
function mixRedBlue(factor, alpha){
  const f=Math.max(0,Math.min(1,factor));
  const r=Math.round(255*(1-f)+41*f);
  const g=Math.round(59*(1-f)+151*f);
  const b=Math.round(48*(1-f)+255*f);
  return `rgba(${r},${g},${b},${alpha})`;
}

function dropStone(x, y, phaseSign){
  const socNorm=Math.min(1,soc/80);
  const waveShift=(phaseSign+1)*0.5; // -1 (Rot-Impuls) .. +1 (Blau-Impuls)
  const colorMix=socNorm*0.65+waveShift*0.35;
  ripples.push({
    x, y,
    r: 4,
    maxR: Math.min(w,h)*0.48,
    speed: charging ? 1.55 : 0.95,
    mix: colorMix,
    alpha: 0.85
  });
}

// Tippen auf den Bildschirm wirft ebenfalls einen sanften Stein ins Wasser
c.addEventListener('pointerdown', e => {
  dropStone(e.clientX, e.clientY, Math.sin(t));
});

let lastDrop=0;
function draw(now){
  t+=0.035;
  // Sanftes Nachleuchten der Wasseroberfläche
  ctx.fillStyle='rgba(0,0,0,0.16)';
  ctx.fillRect(0,0,w,h);

  const cx=w/2, cy=h/2;
  const maxR=Math.min(w,h)*0.44;

  // 80%-Eco-Horizont als stiller Wasserring
  const r80=maxR*0.80;
  ctx.beginPath();
  ctx.arc(cx,cy,r80,0,Math.PI*2);
  ctx.strokeStyle=soc>=80?'rgba(41,151,255,0.32)':'rgba(255,255,255,0.10)';
  ctx.setLineDash([3,7]);
  ctx.lineWidth=1.2;
  ctx.stroke();
  ctx.setLineDash([]);

  // Regelmäßiger Tropfen / Stein im +/- Sinus-Rhythmus
  const interval=charging ? 1150 : 2100;
  if(now-lastDrop > interval){
    dropStone(cx, cy, Math.sin(t));
    lastDrop=now;
  }

  // Alle Wellenringe weich nach außen ausbreiten und homogen verblassen lassen
  for(let i=ripples.length-1; i>=0; i--){
    const p=ripples[i];
    p.r += p.speed;
    const progress=p.r / p.maxR;
    // Sanftes Ein- und Ausblenden (Sinus-Hüllkurve wie echtes Wasser)
    const env=Math.sin(Math.min(1,progress)*Math.PI);
    const alpha=p.alpha * env * 0.75;

    if(progress >= 1){
      ripples.splice(i,1);
      continue;
    }

    // Hauptwelle + feine Nachlauf-Welle (wie bei einem echten Steinwurf)
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI*2);
    ctx.strokeStyle=mixRedBlue(p.mix, alpha);
    ctx.lineWidth=2.6*(1-progress*0.5);
    ctx.stroke();

    if(p.r > 18){
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r-12, 0, Math.PI*2);
      ctx.strokeStyle=mixRedBlue(Math.min(1, p.mix+0.12), alpha*0.42);
      ctx.lineWidth=1.2;
      ctx.stroke();
    }
  }

  // Kleiner ruhiger Quellpunkt in der Mitte + Prozentanzeige
  const s=Math.sin(t);
  const coreMix=Math.min(1,soc/80)*0.65 + ((s+1)*0.5)*0.35;
  const coreR=18 + s*3;
  const g=ctx.createRadialGradient(cx,cy,2,cx,cy,coreR*2.2);
  g.addColorStop(0,mixRedBlue(coreMix,0.9));
  g.addColorStop(1,'rgba(0,0,0,0)');
  ctx.beginPath();
  ctx.arc(cx,cy,coreR*2.2,0,Math.PI*2);
  ctx.fillStyle=g;
  ctx.fill();

  ctx.fillStyle='rgba(255,255,255,0.92)';
  ctx.font='600 18px sans-serif';
  ctx.textAlign='center';
  ctx.textBaseline='middle';
  ctx.fillText(`${soc}%`,cx,cy);

  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>"""

def get_live_telemetry():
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
