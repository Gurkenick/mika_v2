import http.server
import json
import subprocess

HTML_ORB = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>MIKA Akku-Kugel</title>
<style>
  html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;display:flex;align-items:center;justify-content:center;font-family:sans-serif}
  canvas{display:block}
  #info{position:fixed;bottom:24px;color:rgba(255,255,255,0.45);font-size:13px;letter-spacing:1px;text-align:center}
</style></head><body>
<canvas id="c"></canvas>
<div id="info">MIKA ORB • LÄDT...</div>
<script>
const c=document.getElementById('c'),ctx=c.getContext('2d'),info=document.getElementById('info');
let w,h,soc=50,charging=false,temp=28,mv=3850,t=0;
function resize(){w=c.width=innerWidth;h=c.height=innerHeight;}
window.onresize=resize;resize();

async function sync(){
  try{
    const r=await fetch('/batt');const d=await r.json();
    soc=d.soc;charging=d.charging;temp=d.temp;mv=d.mv;
    info.textContent=`${soc}% • ${mv} mV • ${temp}°C ${charging?'• WELLEN-LADUNG AKTIV':'• SCHWEBE-MODUS'}`;
  }catch(e){}
}
setInterval(sync,3000);sync();

function draw(){
  t+=charging?0.055:0.015;
  ctx.fillStyle='rgba(0,0,0,0.28)';
  ctx.fillRect(0,0,w,h);

  const cx=w/2,cy=h/2;
  const maxR=Math.min(w,h)*0.34;
  const minR=Math.min(w,h)*0.08;
  // Größe wächst proportional mit Ladestand (klein wenn leer -> groß wenn voll)
  let baseR=minR+(maxR-minR)*(soc/100);
  // Wellen-Pulsieren beim Laden
  const wave=charging?(Math.sin(t)*0.5+0.5)*14+(Math.sin(t*2.3)*5):Math.sin(t)*2.5;
  const r=baseR+wave;

  // Farbe: Rot (0%) -> Violett/Türkis (50%) -> Tiefblau (100%)
  const hue=Math.round((soc/100)*215);
  const sat=90,light=52;

  // Äußere Lade-Wellenringe beim Laden
  if(charging){
    for(let i=0;i<3;i++){
      const p=((t*0.35+i/3)%1);
      const wr=r+p*(maxR*0.65);
      ctx.beginPath();
      ctx.arc(cx,cy,wr,0,Math.PI*2);
      ctx.strokeStyle=`hsla(${hue},${sat}%,${light}%,${(1-p)*0.38})`;
      ctx.lineWidth=2.5;
      ctx.stroke();
    }
  }

  // Haupt-Kugel mit weichem 3D-Glanzverlauf
  const g=ctx.createRadialGradient(cx-r*0.3,cy-r*0.3,r*0.1,cx,cy,r);
  g.addColorStop(0,`hsla(${hue},${sat}%,78%,0.98)`);
  g.addColorStop(0.55,`hsla(${hue},${sat}%,${light}%,0.92)`);
  g.addColorStop(1,`hsla(${hue},${sat}%,22%,0.15)`);

  ctx.beginPath();
  ctx.arc(cx,cy,r,0,Math.PI*2);
  ctx.fillStyle=g;
  ctx.fill();

  // Prozentzahl dezent in der Kugelmitte
  ctx.fillStyle='rgba(255,255,255,0.85)';
  ctx.font=`600 ${Math.max(14,Math.round(r*0.28))}px sans-serif`;
  ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.fillText(`${soc}%`,cx,cy);

  requestAnimationFrame(draw);
}
draw();
</script></body></html>"""

def get_phone_batt():
    try:
        raw = subprocess.check_output(["adb", "shell", "dumpsys", "battery"], stderr=subprocess.DEVNULL, encoding="utf-8", timeout=1.0)
        vals = dict((k.strip(), v.strip()) for l in raw.splitlines() if ":" in l for k, v in [l.split(":", 1)])
        soc = int(vals.get("level", 50))
        mv = int(vals.get("voltage", 3850))
        temp = round(int(vals.get("temperature", 280)) / 10.0, 1)
        charging = any(vals.get(k) == "true" for k in ("AC powered", "USB powered", "Wireless powered"))
        return {"soc": soc, "mv": mv, "temp": temp, "charging": charging}
    except Exception:
        return {"soc": 50, "mv": 3850, "temp": 25.0, "charging": True}

class OrbHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/batt":
            data = json.dumps(get_phone_batt()).encode("utf-8")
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
    print("MIKA Akku-Kugel aktiv auf http://127.0.0.1:8767")
    http.server.ThreadingHTTPServer(("127.0.0.1", 8767), OrbHandler).serve_forever()
