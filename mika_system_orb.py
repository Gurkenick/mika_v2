import http.server
import json
import os
import socket
import subprocess

HTML_SYSTEM_ORB = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MIKA System-Kugel (Live-Gleichgewicht)</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;display:flex;align-items:center;justify-content:center;font-family:sans-serif}
  canvas{display:block;touch-action:none}
  #top{position:fixed;top:24px;color:#4cd964;font-size:15px;font-weight:600;letter-spacing:0.8px;text-align:center;pointer-events:none}
  #info{position:fixed;bottom:24px;color:rgba(255,255,255,0.62);font-size:13px;letter-spacing:0.8px;text-align:center;pointer-events:none}
</style></head><body>
<div id="top">⚡ MIKA SYSTEM-KUGEL • INITIALISIERE...</div>
<canvas id="c"></canvas>
<div id="info">DEWITT-OPERATOR H_MIKA|Ψ⟩ = 0 • SYNCHRONISIERE...</div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),info=document.getElementById('info'),topEl=document.getElementById('top');
let w,h,effPct=85,harmonyDone=true,gpuW=19.0,sysW=44.0,savedW=71.0,hDewitt=0.0,t=0;
const ripples=[];

function resize(){w=c.width=innerWidth;h=c.height=innerHeight;}
window.onresize=resize;resize();

async function sync(){
  try{
    const r=await fetch('/state');const d=await r.json();
    effPct=d.eff_pct;harmonyDone=d.harmony_done;gpuW=d.gpu_w;sysW=d.sys_w;savedW=d.saved_w;hDewitt=d.h_dewitt;
    topEl.textContent=`⚡ -${savedW.toFixed(1)} W GESPART (${sysW.toFixed(1)} W statt 115 W) • EFFIZIENZ ${effPct}%`;
    const mode=harmonyDone?'• DEWITT-GLEICHGEWICHT ERREICHT (WARMES RUHE-PULSIEREN)':'• AKTIVE +/- SINUS-REGELUNG';
    info.textContent=`GPU ${gpuW.toFixed(1)} W • H_MIKA=${hDewitt>=0?'+':''}${hDewitt.toFixed(3)} ${mode}`;
  }catch(e){}
}
setInterval(sync,2000);sync();

function mixRedBlue(factor, alpha){
  const f=Math.max(0,Math.min(1,factor));
  const r=Math.round(255*(1-f)+41*f);
  const g=Math.round(59*(1-f)+151*f);
  const b=Math.round(48*(1-f)+255*f);
  return `rgba(${r},${g},${b},${alpha})`;
}

function warmGlow(pulse01, alpha){
  const r=255;
  const g=Math.round(135+pulse01*55);
  const b=Math.round(35+pulse01*40);
  return `rgba(${r},${g},${b},${alpha})`;
}

function dropStone(x, y, phaseSign, startR, isWarm){
  const norm=Math.min(1,effPct/100);
  const waveShift=(phaseSign+1)*0.5;
  ripples.push({
    x, y, r: startR,
    maxR: Math.min(w,h)*0.48,
    speed: isWarm ? 0.85 : 1.45,
    mix: norm*0.72+waveShift*0.28,
    warm: isWarm,
    alpha: 0.85
  });
}

c.addEventListener('pointerdown', e => {
  dropStone(e.clientX, e.clientY, Math.sin(t), 8, harmonyDone);
});

let lastDrop=0;
function draw(now){
  t += harmonyDone ? 0.026 : 0.042;
  ctx.fillStyle='rgba(0,0,0,0.22)';
  ctx.fillRect(0,0,w,h);

  const cx=w/2, cy=h/2;
  const maxR=Math.min(w,h)*0.44;
  const minR=Math.min(w,h)*0.12;
  const s=Math.sin(t);
  const pulse01=(s+1)*0.5;

  const effectivePct = harmonyDone ? 100 : Math.min(100, effPct);
  const baseR = minR + (maxR*0.62 - minR) * (effectivePct / 100);
  const orbR = baseR + s * (harmonyDone ? 6.5 : 6.0);
  const fillFrac = effectivePct / 100;
  const colorMix = fillFrac*0.75 + pulse01*0.25;

  const getColor = (alpha, shift=0) => harmonyDone
    ? warmGlow(Math.min(1, Math.max(0, pulse01+shift)), alpha)
    : mixRedBlue(Math.min(1, Math.max(0, colorMix+shift)), alpha);

  // 80%-Eco-Zielhorizont
  const r80=minR+(maxR*0.62-minR)*0.80;
  ctx.beginPath();
  ctx.arc(cx,cy,r80,0,Math.PI*2);
  ctx.strokeStyle=harmonyDone ? warmGlow(pulse01, 0.30) : 'rgba(41,151,255,0.32)';
  ctx.setLineDash([4,6]);
  ctx.lineWidth=1.3;
  ctx.stroke();
  ctx.setLineDash([]);

  // Konzentrische Steinwurf-Wasserwellen
  const interval = harmonyDone ? 1800 : 1150;
  if(now-lastDrop > interval){
    dropStone(cx, cy, s, orbR, harmonyDone);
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
    ctx.strokeStyle = p.warm ? warmGlow(pulse01, alpha) : mixRedBlue(p.mix, alpha);
    ctx.lineWidth=2.3*(1-progress*0.45);
    ctx.stroke();
  }

  // Äußerer Schein
  const auraScale = harmonyDone ? (1.35 + pulse01*0.22) : 1.35;
  const aura=ctx.createRadialGradient(cx,cy,orbR*0.55,cx,cy,orbR*auraScale);
  aura.addColorStop(0, getColor(harmonyDone ? (0.35 + pulse01*0.25) : 0.35));
  aura.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.beginPath();
  ctx.arc(cx,cy,orbR*auraScale,0,Math.PI*2);
  ctx.fillStyle=aura;
  ctx.fill();

  // Kugel-Innenraum mit steigender Wasserfüllung
  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, orbR, 0, Math.PI*2);
  ctx.clip();

  ctx.fillStyle='rgba(12,18,30,0.88)';
  ctx.fillRect(cx-orbR, cy-orbR, orbR*2, orbR*2);

  const waterTop=(cy+orbR)-(fillFrac*orbR*2);
  const waveAmp=(harmonyDone || effPct>=100) ? 0 : 5.5;

  const fillGrad=ctx.createLinearGradient(cx, waterTop-12, cx, cy+orbR);
  fillGrad.addColorStop(0, getColor(0.96, 0.18));
  fillGrad.addColorStop(1, getColor(0.90, -0.12));

  ctx.beginPath();
  ctx.moveTo(cx-orbR, cy+orbR);
  for(let x=-orbR; x<=orbR; x+=3){
    ctx.lineTo(cx+x, waterTop + Math.sin((x/orbR)*3.0 + t*1.9)*waveAmp);
  }
  ctx.lineTo(cx+orbR, cy+orbR);
  ctx.closePath();
  ctx.fillStyle=fillGrad;
  ctx.fill();

  const gloss=ctx.createRadialGradient(cx-orbR*0.32, cy-orbR*0.32, orbR*0.04, cx-orbR*0.25, cy-orbR*0.25, orbR*0.55);
  gloss.addColorStop(0,'rgba(255,255,255,0.45)');
  gloss.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=gloss;
  ctx.fillRect(cx-orbR, cy-orbR, orbR*2, orbR*2);
  ctx.restore();

  ctx.beginPath();
  ctx.arc(cx, cy, orbR, 0, Math.PI*2);
  ctx.strokeStyle=getColor(0.88, 0.1);
  ctx.lineWidth=2.3;
  ctx.stroke();

  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>"""

def get_mika_system_state():
    old_w = 115.0
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=power.draw,temperature.gpu", "--format=csv,noheader,nounits"],
            encoding="utf-8", timeout=1.0
        ).strip().split(", ")
        gpu_w, temp = float(out[0]), float(out[1])
    except Exception:
        gpu_w, temp = 19.0, 46.0

    cpu_load = os.getloadavg()[0]
    cpu_w = cpu_load * 14.0 + 18.0
    sys_w = round(gpu_w + cpu_w, 1)
    saved_w = round(max(0.0, old_w - sys_w), 1)

    # DeWitt-Abweichung vom 44W/50°C-Idealzustand
    h_dewitt = round(0.5 * ((sys_w / 44.0) - 1.0) + 0.5 * ((temp / 50.0) - 1.0), 3)
    eff_pct = int(max(10, min(100, round((saved_w / (old_w - 42.0)) * 100))))
    harmony_done = (sys_w <= 55.0 and abs(h_dewitt) <= 0.18)

    return {
        "gpu_w": gpu_w, "sys_w": sys_w, "saved_w": saved_w,
        "h_dewitt": h_dewitt, "eff_pct": eff_pct, "harmony_done": harmony_done
    }

class SysOrbHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/state":
            data = json.dumps(get_mika_system_state()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)
        else:
            body = HTML_SYSTEM_ORB.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8768), SysOrbHandler).serve_forever()
