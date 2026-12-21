import os, subprocess, sys, time
os.environ["PATH"] = os.path.expanduser("~/.local/bin") + ":" + os.environ.get("PATH", "")

url = sys.argv[1] if len(sys.argv) > 1 else subprocess.getoutput("xclip -o -selection clipboard").strip()
if not url.startswith("http"):
    print("Bitte erst Video-Link mit Strg+C kopieren!")
    sys.exit(1)

# Bewusste Beruhigungs-Verzoegerung (1.5s Puffer-Aufbau vor Bildstart)
print("Puffere & glaette Stream (1.5s)...")
time.sleep(1.5)

subprocess.Popen([
    "mpv", "--hwdec=nvdec-copy", "--vo=gpu", "--x11-bypass-compositor=yes",
    "--video-sync=display-resample", "--interpolation", "--tscale=mitchell",
    "--cache=yes", "--cache-secs=10", "--demuxer-max-bytes=150M",
    "--ytdl-format=bestvideo[vcodec^=avc1][height<=1440]+bestaudio/best[vcodec^=avc1]/best",
    url
])
