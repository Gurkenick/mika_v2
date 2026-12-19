import contextlib, http.server, io, json, os, subprocess, time, zlib
from mika_voice_bridge import route_voice_or_text
from mika_short_lang import encode_msl

REPO_DIR = os.path.expanduser("~/mika_v2")
HISTORY_FILE = os.path.join(REPO_DIR, ".mika_room_history.zlib")

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            return json.loads(zlib.decompress(open(HISTORY_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return [{
        "ts": time.strftime("%H:%M:%S"),
        "sender": "MIKA",
        "msl": encode_msl("H", "G", "ROOM"),
        "text": "Willkommen im MIKA-Kommunikationsraum (Port 8769).\nAlle Module (3D-Kupplungen, Statischer Anker, Direkt-Coder & Kugeln) sind verbunden.\nSchreibe z. B. 'MIKA hilf mir' oder 'MIKA Status'."
    }]

def save_history(hist):
    trimmed = hist[-80:]
    with open(HISTORY_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(trimmed, ensure_ascii=False).encode("utf-8"), level=9))

HTML_ROOM = """<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MIKA Kommunikationsraum</title>
<style>
  *{box-sizing:border-box}
  body{margin:0;background:#05070c;color:#e6edf3;font-family:system-ui,sans-serif;display:flex;flex-direction:column;height:100vh}
  header{padding:14px 20px;background:#0b101b;border-bottom:1px solid #1e293b;display:flex;justify-content:space-between;align-items:center}
  .dot{width:11px;height:11px;border-radius:50%;background:#38bdf8;box-shadow:0 0 10px #38bdf8;display:inline-block;margin-right:8px}
  #log{flex:1;overflow-y:auto;padding:18px;display:flex;flex-direction:column;gap:12px}
  .msg{max-width:82%;padding:12px 15px;border-radius:12px;line-height:1.45;white-space:pre-wrap;font-size:14px}
  .user{align-self:flex-end;background:#1d4ed8;color:#fff}
  .mika{align-self:flex-start;background:#0f172a;border:1px solid #1e293b;color:#e2e8f0;font-family:ui-monospace,monospace;font-size:13px}
  .meta{font-size:11px;opacity:0.65;margin-bottom:4px}
  .bar{padding:10px 18px;background:#090d16;border-top:1px solid #1e293b;display:flex;gap:8px;flex-wrap:wrap}
  button.chip{background:#162033;color:#93c5fd;border:1px solid #26354f;border-radius:16px;padding:5px 12px;font-size:12px;cursor:pointer}
  button.chip:hover{background:#1e2d47}
  form{display:flex;gap:8px;padding:12px 18px;background:#0b101b;border-top:1px solid #1e293b}
  input[type=text]{flex:1;background:#05070c;border:1px solid #334155;color:#fff;padding:10px 14px;border-radius:8px;font-size:14px}
  input[type=password]{width:84px;background:#05070c;border:1px solid #334155;color:#fff;padding:10px;border-radius:8px;font-size:14px;text-align:center}
  button.send{background:#2563eb;color:#fff;border:none;border-radius:8px;padding:10px 18px;font-weight:600;cursor:pointer}
</style></head><body>
<header>
  <div><span class="dot"></span><strong>MIKA Kommunikationsraum</strong> <span style="opacity:0.6;font-size:12px">• Offline-Bridge &amp; zlib-Gedächtnis</span></div>
  <div style="font-size:12px;opacity:0.75"><a href="http://127.0.0.1:8768" target="_blank" style="color:#38bdf8;text-decoration:none">System-Kugel ↗</a></div>
</header>
<div id="log"></div>
<div class="bar">
  <button class="chip" onclick="quick('MIKA hilf mir')">🛟 MIKA hilf mir</button>
  <button class="chip" onclick="quick('MIKA statisch')">🔒 Statischer Anker</button>
  <button class="chip" onclick="quick('MIKA Status')">📊 Status &amp; Audit</button>
  <button class="chip" onclick="quick('MIKA Eco')">🌿 Eco-Modus</button>
  <button class="chip" onclick="quick('MIKA Spielmodus')">🎮 Spielmodus</button>
  <button class="chip" onclick="quick('MIKA Wörterbuch')">📖 MUCL-Sprache lernen</button>
  <button id="micBtn" class="chip" style="border-color:#38bdf8;color:#fff" onclick="toggleVoiceFlow()">🎙️ Sprach-Dialog: AUS</button>
  <button id="ttsBtn" class="chip" onclick="toggleTTS()">🔊 Stimme: AN</button>
</div>
<form onsubmit="sendMsg(event)">
  <input id="cmd" type="text" placeholder="Schreibe 'MIKA ...' (z. B. MIKA hilf mir oder MIKA baue ...)" autocomplete="off" required>
  <input id="pin" type="password" placeholder="PIN" title="2FA-PIN für Code-Änderungen">
  <button class="send" type="submit">Senden</button>
</form>
<script>
const logEl=document.getElementById('log');
function render(items){
  logEl.innerHTML='';
  items.forEach(m=>{
    const d=document.createElement('div');
    d.className='msg '+(m.sender==='DU'?'user':'mika');
    let safe=m.text.replace(/</g,'&lt;');
    safe=safe.replace(/```(?:bash|python)?\n([\s\(\S\)]*?)```/g,(_,code)=>`<pre style="background:#020617;border:1px solid #334155;padding:10px;border-radius:8px;overflow-x:auto;color:#7dd3fc;margin:8px 0"><code>${code}</code></pre><button type="button" class="chip" onclick="navigator.clipboard.writeText(this.previousElementSibling.innerText);this.textContent='✓ Kopiert!'">📋 Code kopieren</button>`);
    d.innerHTML=`<div class="meta">${m.sender} • ${m.ts} • ${m.msl||''}</div>${safe}`;
    logEl.appendChild(d);
  });
  logEl.scrollTop=logEl.scrollHeight;
}
async function refresh(){
  const r=await fetch('/api/history');render(await r.json());
}
async function sendMsg(e){
  e.preventDefault();
  const cmd=document.getElementById('cmd').value.trim();
  const pin=document.getElementById('pin').value.trim();
  if(!cmd)return;
  document.getElementById('cmd').value='';
  const r=await fetch('/api/send',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cmd,pin})});
  render(await r.json());
}
function quick(txt){
  document.getElementById('cmd').value=txt;
  sendMsg(new Event('submit'));
}
let voiceFlow=false, ttsEnabled=true, recognition=null;

function pickGentleFemaleVoice(){
  const voices=window.speechSynthesis.getVoices()||[];
  const deVoices=voices.filter(v=>v.lang && v.lang.toLowerCase().startsWith('de'));
  const femaleHints=['anna','katja','hedda','petra','marlene','vicki','female','woman','google deutsch'];
  for(const hint of femaleHints){
    const hit=deVoices.find(v=>v.name.toLowerCase().includes(hint));
    if(hit) return hit;
  }
  return deVoices[0] || voices[0] || null;
}

if('speechSynthesis' in window){
  window.speechSynthesis.onvoiceschanged=()=>{ pickGentleFemaleVoice(); };
}

function speakNatural(rawText){
  if(!ttsEnabled || !('speechSynthesis' in window)) return;
  window.speechSynthesis.cancel();
  let spoken=rawText
    .replace(/```[\s\(\S\)]*?```/g, ' Ich habe den geprüften Code-Block ruhig für dich vorbereitet. ')
    .replace(/\[.*?\]/g, '')
    .replace(/[#|=_*`]/g, ' ')
    .replace(/\s+/g, ' ').trim();
  if(!spoken) return;
  const u=new SpeechSynthesisUtterance(spoken);
  const v=pickGentleFemaleVoice();
  if(v) u.voice=v;
  u.lang='de-DE';
  u.rate=0.92;   // Ruhiges, gelassenes Sprechtempo
  u.pitch=1.04;  // Sanfte, warme weibliche Tonlage
  u.volume=0.92; // Unaufdringliche Lautstärke
  u.onend=()=>{ if(voiceFlow && recognition){ try{recognition.start();}catch(e){} } };
  window.speechSynthesis.speak(u);
}

function toggleTTS(){
  ttsEnabled=!ttsEnabled;
  document.getElementById('ttsBtn').textContent=ttsEnabled?'🔊 Stimme: AN':'🔇 Stimme: AUS';
  if(!ttsEnabled && 'speechSynthesis' in window) window.speechSynthesis.cancel();
}

function toggleVoiceFlow(){
  const SR=window.SpeechRecognition || window.webkitSpeechRecognition;
  if(!SR){
    alert('Spracherkennung wird in diesem Browser nicht unterstützt (bitte Chromium / Chrome / Edge nutzen).');
    return;
  }
  voiceFlow=!voiceFlow;
  const btn=document.getElementById('micBtn');
  if(voiceFlow){
    btn.textContent='🔴 Hört zu (Fließend)...';
    btn.style.background='#991b1b';
    if(!recognition){
      recognition=new SR();
      recognition.lang='de-DE';
      recognition.interimResults=false;
      recognition.continuous=false;
      recognition.onresult=async (ev)=>{
        const transcript=ev.results[0][0].transcript.trim();
        if(transcript){
          document.getElementById('cmd').value=transcript;
          await sendMsg(new Event('submit'), true);
        }
      };
      recognition.onend=()=>{
        if(voiceFlow && (!('speechSynthesis' in window) || !window.speechSynthesis.speaking)){
          try{recognition.start();}catch(e){}
        }
      };
    }
    try{recognition.start();}catch(e){}
  }else{
    btn.textContent='🎙️ Sprach-Dialog: AUS';
    btn.style.background='#162033';
    if(recognition) try{recognition.stop();}catch(e){}
    if('speechSynthesis' in window) window.speechSynthesis.cancel();
  }
}

const origSendMsg=sendMsg;
sendMsg=async function(e, fromVoice=false){
  e.preventDefault();
  const cmd=document.getElementById('cmd').value.trim();
  const pin=document.getElementById('pin').value.trim();
  if(!cmd)return;
  document.getElementById('cmd').value='';
  const r=await fetch('/api/send',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cmd,pin})});
  const hist=await r.json();
  render(hist);
  if(hist.length>0){
    const last=hist[hist.length-1];
    if(last.sender==='MIKA') speakNatural(last.text);
  }
};

refresh();
</script></body></html>"""

class RoomHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args): pass
    def do_GET(self):
        if self.path == "/api/history":
            data = json.dumps(load_history(), ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)
        else:
            body = HTML_ROOM.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers(); self.wfile.write(body)

    def do_POST(self):
        if self.path == "/api/send":
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            cmd = payload.get("cmd", "").strip()
            pin = payload.get("pin", "").strip()

            hist = load_history()
            hist.append({"ts": time.strftime("%H:%M:%S"), "sender": "DU", "msl": "INPUT", "text": cmd})

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                route_voice_or_text(cmd if cmd.lower().lstrip().startswith(("mika", "hey mika", "hallo mika", "hi mika")) else f"MIKA, {cmd}", confirm_pin=pin)
            out_txt = buf.getvalue().strip() or "Befehl ausgeführt."

            hist.append({"ts": time.strftime("%H:%M:%S"), "sender": "MIKA", "msl": encode_msl("H", "G", "OK"), "text": out_txt})
            save_history(hist)

            data = json.dumps(hist, ensure_ascii=False).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(data)

if __name__ == "__main__":
    http.server.ThreadingHTTPServer(("127.0.0.1", 8769), RoomHandler).serve_forever()
