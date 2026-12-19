import http.server
import json
import os
import subprocess

HTML_ORB = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>MIKA Wasser-Kugel</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;display:flex;align-items:center;justify-content:center;font-family:sans-serif}
  canvas{display:block;touch-action:none}
  #top{position:fixed;top:24px;color:#4cd964;font-size:15px;font-weight:600;letter-spacing:0.8px;text-align:center;pointer-events:none}
  #info{position:fixed;bottom:24px;color:rgba(255,255,255,0.55);font-size:13px;letter-spacing:0.8px;text-align:center;pointer-events:none}
</style></head><body>
<div id="top">⚡ -71.0 W GESPART (44.0 W statt 115 W)</div>
<canvas id="c"></canvas>
<div id="info">MIKA KUGEL • BEREIT</div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),info=document.getElementById('info'),topEl=document.getElementById('top');
let w,h,soc=50,charging=true,temp=28,mv=3850,savedW=71.0,oldW=115.0,nowW=44.0,t=0;
const ripples=[];

function resize(){w=c.width=innerWidth;h=c.height=innerHeight;}
window.onresize=resize;resize();

async function sync(){
  try{
    const r=await fetch('/batt');const d=await r.json();
    soc=d.soc;charging=d.charging;temp=d.temp;mv=d.mv;
    savedW=d.saved_w;oldW=d.old_w;nowW=d.now_w;
    topEl.textContent=`⚡ -${savedW.toFixed(1)} W GESPART (${nowW.toFixed(1)} W statt ${oldW.toFixed(0)} W)`;
    const mode=soc>=100?'• 100% VOLL':(soc>=80?'• 80% ECO-ZIEL':(charging?'• WELLEN-LADUNG':'• SCHWEBE-MODUS'));
    info.textContent=`${soc}% • ${mv} mV • ${temp}°C ${mode}`;
  }catch(e){}
}
setInterval(sync,2500);sync();

function mixRedBlue(factor, alpha){
  const f=Math.max(0,Math.min(1,factor));
  const r=Math.round(255*(1-f)+41*f);
  const g=Math.round(59*(1-f)+151*f);
  const b=Math.round(48*(1-f)+255*f);
  return `rgba(${r},${g},${b},${alpha})`;
}

function dropStone(x, y, phaseSign, startR){
  const socNorm=Math.min(1,soc/100);
  const waveShift=(phaseSign+1)*0.5;
  const colorMix=socNorm*0.72+waveShift*0.28;
  ripples.push({
    x, y,
    r: startR,
    maxR: Math.min(w,h)*0.48,
    speed: charging ? 1.45 : 0.95,
    mix: colorMix,
    alpha: 0.85
  });
}

c.addEventListener('pointerdown', e => {
  dropStone(e.clientX, e.clientY, Math.sin(t), 8);
});

let lastDrop=0;
function draw(now){
  t+=0.042;
  ctx.fillStyle='rgba(0,0,0,0.22)';
  ctx.fillRect(0,0,w,h);

  const cx=w/2, cy=h/2;
  const maxR=Math.min(w,h)*0.44;
  const minR=Math.min(w,h)*0.12;
  const s=Math.sin(t);

  // Kugel-Radius wächst mit Ladestand + sanftes +/- Atmen
  const baseR=minR+(maxR*0.62-minR)*(Math.min(100,soc)/100);
  const orbR=baseR + s*(charging ? 7.0 : 4.0);
  const fillFrac=Math.max(0, Math.min(1, soc/100));
  const colorMix=fillFrac*0.75 + ((s+1)*0.5)*0.25;

  // 1. Äußerer 80%-Eco-Horizont
  const r80=minR+(maxR*0.62-minR)*0.80;
  ctx.beginPath();
  ctx.arc(cx,cy,r80,0,Math.PI*2);
  ctx.strokeStyle=soc>=80?'rgba(41,151,255,0.38)':'rgba(255,255,255,0.12)';
  ctx.setLineDash([4,6]);
  ctx.lineWidth=1.3;
  ctx.stroke();
  ctx.setLineDash([]);

  // 2. Konzentrische Steinwurf-Wasserwellen von der Kugel nach außen
  const interval=charging ? 1150 : 2100;
  if(now-lastDrop > interval){
    dropStone(cx, cy, s, orbR);
    lastDrop=now;
  }

  for(let i=ripples.length-1; i>=0; i--){
    const p=ripples[i];
    p.r += p.speed;
    const progress=(p.r - orbR) / Math.max(1, p.maxR - orbR);
    const env=Math.sin(Math.max(0,Math.min(1,progress))*Math.PI);
    const alpha=p.alpha * env * 0.72;
    if(progress >= 1){ ripples.splice(i,1); continue; }
    ctx.beginPath();
    ctx.arc(p.x, p.y, p.r, 0, Math.PI*2);
    ctx.strokeStyle=mixRedBlue(p.mix, alpha);
    ctx.lineWidth=2.3*(1-progress*0.45);
    ctx.stroke();
  }

  // 3. Äußerer leuchtender 3D-Kugel-Schein (wie vorher)
  const aura=ctx.createRadialGradient(cx,cy,orbR*0.6,cx,cy,orbR*1.35);
  aura.addColorStop(0,mixRedBlue(colorMix,0.35));
  aura.addColorStop(1,'rgba(0,0,0,0)');
  ctx.beginPath();
  ctx.arc(cx,cy,orbR*1.35,0,Math.PI*2);
  ctx.fillStyle=aura;
  ctx.fill();

  // 4. Kugel-Innenraum: füllt sich nach oben hin bis 100% (ersetzt die Text-Zahl in der Mitte)
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, orbR, 0, Math.PI*2);
  ctx.clip();

  // Dunkel-transluzenter Kugel-Hintergrund
  ctx.fillStyle='rgba(12,18,30,0.88)';
  ctx.fillRect(cx-orbR, cy-orbR, orbR*2, orbR*2);

  // Steigender Wasserspiegel (0% unten -> 100% oben voll)
  const waterTop=(cy+orbR)-(fillFrac*orbR*2);
  const waveAmp=(soc>=100 || soc<=0) ? 0 : (charging ? 6.0 : 3.2);

  // Hintere Welle
  ctx.beginPath();
  ctx.moveTo(cx-orbR, cy+orbR);
  for(let x=-orbR; x<=orbR; x+=4){
    ctx.lineTo(cx+x, waterTop + Math.sin((x/orbR)*2.6 - t*1.5)*(waveAmp*0.7));
  }
  ctx.lineTo(cx+orbR, cy+orbR);
  ctx.closePath();
  ctx.fillStyle=mixRedBlue(Math.min(1, colorMix+0.15), 0.45);
  ctx.fill();

  // Vordere Haupt-Wasserfüllung
  const fillGrad=ctx.createLinearGradient(cx, waterTop-12, cx, cy+orbR);
  fillGrad.addColorStop(0, mixRedBlue(Math.min(1, colorMix+0.18), 0.96));
  fillGrad.addColorStop(1, mixRedBlue(Math.max(0, colorMix-0.12), 0.90));

  ctx.beginPath();
  ctx.moveTo(cx-orbR, cy+orbR);
  for(let x=-orbR; x<=orbR; x+=3){
    ctx.lineTo(cx+x, waterTop + Math.sin((x/orbR)*3.0 + t*1.9)*waveAmp);
  }
  ctx.lineTo(cx+orbR, cy+orbR);
  ctx.closePath();
  ctx.fillStyle=fillGrad;
  ctx.fill();

  // 3D-Glanzreflex oben links auf der Kugel
  const gloss=ctx.createRadialGradient(cx-orbR*0.32, cy-orbR*0.32, orbR*0.04, cx-orbR*0.25, cy-orbR*0.25, orbR*0.55);
  gloss.addColorStop(0,'rgba(255,255,255,0.42)');
  gloss.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=gloss;
  ctx.fillRect(cx-orbR, cy-orbR, orbR*2, orbR*2);
  ctx.restore();

  // Glatter Kugel-Rand
  ctx.beginPath();
  ctx.arc(cx, cy, orbR, 0, Math.PI*2);
  ctx.strokeStyle=mixRedBlue(colorMix, 0.85);
  ctx.lineWidth=2.2;
  ctx.stroke();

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
