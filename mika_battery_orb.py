import http.server, json, os, subprocess

HTML_ORB = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>MIKA Schlaf- & Zell-Kugel</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;display:flex;align-items:center;justify-content:center;font-family:sans-serif}
  canvas{display:block;touch-action:none}
  #top{position:fixed;top:22px;color:#4cd964;font-size:14px;font-weight:600;letter-spacing:0.8px;text-align:center;pointer-events:none;transition:opacity 0.6s}
  #info{position:fixed;bottom:22px;color:rgba(255,255,255,0.55);font-size:12px;letter-spacing:0.8px;text-align:center;pointer-events:none;transition:opacity 0.6s}
</style></head><body>
<div id="top">⚡ -71.0 W GESPART</div>
<canvas id="c"></canvas>
<div id="info">MIKA ORB • TIPPEN FÜR RUHEMODUS</div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),info=document.getElementById('info'),topEl=document.getElementById('top');
let w,h,soc=80,charging=true,fullDone=false,temp=28,mv=3980,savedW=71.0,nowW=44.0,t=0;
let sleepDim=new URLSearchParams(location.search).get('sleep')==='1';
const ripples=[];

function resize(){w=c.width=innerWidth;h=c.height=innerHeight;}
window.onresize=resize;resize();

function applySleepVisuals(){
  topEl.style.opacity=sleepDim?'0.16':'0.92';
  info.style.opacity=sleepDim?'0.18':'0.62';
}
applySleepVisuals();

c.addEventListener('pointerdown', e => {
  sleepDim=!sleepDim;
  applySleepVisuals();
  ripples.push({x:e.clientX,y:e.clientY,r:10,maxR:Math.min(w,h)*0.45,speed:1.1,mix:soc/100,warm:fullDone,alpha:0.7});
});

async function sync(){
  try{
    const r=await fetch('/batt');const d=await r.json();
    soc=d.soc;charging=d.charging;fullDone=d.full_done;temp=d.temp;mv=d.mv;
    savedW=d.saved_w;nowW=d.now_w;
    topEl.textContent=`⚡ -${savedW.toFixed(1)} W GESPART (${nowW.toFixed(1)} W)`;
    const mode=sleepDim?'• RUHEMODUS (SCHLAF)':(fullDone?'• VOLL (WARM-PULS)':'• ZELL-TANZ AKTIV');
    info.textContent=`${soc}% • ${mv} mV • ${temp}°C ${mode}`;
  }catch(e){}
}
setInterval(sync,2500);sync();

function mixRedBlue(factor, alpha){
  const f=Math.max(0,Math.min(1,factor));
  return `rgba(${Math.round(255*(1-f)+41*f)},${Math.round(59*(1-f)+151*f)},${Math.round(48*(1-f)+255*f)},${alpha})`;
}
function warmGlow(p, alpha){
  return `rgba(255,${Math.round(135+p*55)},${Math.round(35+p*40)},${alpha})`;
}

let lastDrop=0;
function draw(now){
  const cellGrad=Math.max(0.2, Math.min(1.5, Math.abs(4150 - mv) / 450));
  t += (sleepDim ? 0.018 : 0.032) * (0.7 + cellGrad * 0.5);

  ctx.fillStyle='rgba(0,0,0,0.24)';
  ctx.fillRect(0,0,w,h);

  const dimFactor = sleepDim ? 0.22 : 1.0;
  const cx=w/2, cy=h/2;
  const maxR=Math.min(w,h)*0.42;
  const minR=Math.min(w,h)*0.11;
  const s=Math.sin(t);
  const pulse01=(s+1)*0.5;

  const effSoc=fullDone?100:Math.min(100,soc);
  const baseR=minR+(maxR*0.60-minR)*(effSoc/100);
  const orbR=baseR + s*(sleepDim?3.5:6.5) + Math.sin(t*2.1)*2.0;
  const fillFrac=effSoc/100;
  const colorMix=fillFrac*0.75+pulse01*0.25;
  const getColor=(a,sh=0)=>fullDone?warmGlow(Math.min(1,Math.max(0,pulse01+sh)),a*dimFactor):mixRedBlue(Math.min(1,Math.max(0,colorMix+sh)),a*dimFactor);

  if(now-lastDrop > (sleepDim?2600:1350)){
    ripples.push({x:cx,y:cy,r:orbR,maxR:maxR,speed:sleepDim?0.65:1.3,mix:colorMix,warm:fullDone,alpha:0.75});
    lastDrop=now;
  }
  for(let i=ripples.length-1;i>=0;i--){
    const p=ripples[i];p.r+=p.speed;
    const prog=(p.r-orbR)/Math.max(1,p.maxR-orbR);
    if(prog>=1){ripples.splice(i,1);continue;}
    const a=p.alpha*Math.sin(Math.max(0,prog)*Math.PI)*0.65*dimFactor;
    ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);
    ctx.strokeStyle=p.warm?warmGlow(pulse01,a):mixRedBlue(p.mix,a);
    ctx.lineWidth=2.0*(1-prog*0.4);ctx.stroke();
  }

  ctx.save();
  ctx.beginPath();ctx.arc(cx,cy,orbR,0,Math.PI*2);ctx.clip();
  ctx.fillStyle=`rgba(10,16,28,${0.85*dimFactor})`;
  ctx.fillRect(cx-orbR,cy-orbR,orbR*2,orbR*2);

  const waterTop=(cy+orbR)-(fillFrac*orbR*2);
  const waveAmp=(fullDone||soc>=100)?0:(sleepDim?2.5:5.5);
  ctx.beginPath();ctx.moveTo(cx-orbR,cy+orbR);
  for(let x=-orbR;x<=orbR;x+=3){
    ctx.lineTo(cx+x,waterTop+Math.sin((x/orbR)*3.0+t*1.8)*waveAmp);
  }
  ctx.lineTo(cx+orbR,cy+orbR);ctx.closePath();
  ctx.fillStyle=getColor(0.95,0.12);ctx.fill();
  ctx.restore();

  ctx.beginPath();ctx.arc(cx,cy,orbR,0,Math.PI*2);
  ctx.strokeStyle=getColor(0.85,0.1);ctx.lineWidth=2.0;ctx.stroke();

  requestAnimationFrame(draw);
}
requestAnimationFrame(draw);
</script></body></html>"""

def get_live_telemetry():
    soc, mv, temp, charging, status_code = 80, 3980, 26.0, True, 2
    try:
        raw = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8", timeout=1.0)
        vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
        soc = int(vals.get("level", 80))
        mv = int(vals.get("voltage", 3980))
        temp = round(int(vals.get("temperature", 260)) / 10.0, 1)
        status_code = int(vals.get("status", 2))
        charging = any(vals.get(k) == "true" for k in ("AC powered", "USB powered", "Wireless powered"))
    except Exception:
        pass
    full_done = (status_code == 5) or (soc >= 85 and charging) or (soc >= 100)
    try:
        gpu_w = float(subprocess.check_output(["nvidia-smi", "--query-gpu=power.draw", "--format=csv,noheader,nounits"], encoding="utf-8", timeout=1.0).strip())
        now_w = round(gpu_w + os.getloadavg()[0] * 14.0 + 18.0, 1)
    except Exception:
        now_w = 44.0
    return {"soc": soc, "mv": mv, "temp": temp, "charging": charging, "full_done": full_done, "now_w": now_w, "saved_w": round(max(0.0, 115.0 - now_w), 1)}

class OrbHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path.startswith("/batt"):
            data = json.dumps(get_live_telemetry()).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        else:
            body = HTML_ORB.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8767), OrbHandler).serve_forever()
