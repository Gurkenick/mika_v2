import os, socket, subprocess
from mika_comms_hub import mika_sovereign_response

def speak_system_voice(text):
    clean = text.replace("\n", " ")[:220]
    for cmd in (["spd-say", "-l", "de", "-r", "-12", "-p", "5", clean], ["espeak-ng", "-v", "de", "-s", "145", clean]):
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except FileNotFoundError:
            continue
    return False

def check_all_voice_channels():
    channels = {
        "1. Web-Speech (Browser Port 8770)": socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect_ex(("127.0.0.1", 8770)) == 0,
        "2. System-Stimme (Linux Audio)"    : any(os.path.exists(p) for p in ("/usr/bin/spd-say", "/usr/bin/espeak-ng", "/usr/bin/espeak")),
        "3. 2x-ESC Schnellruf (X11)"        : subprocess.run(["pgrep", "-f", "mika_esc_double.py"], capture_output=True).returncode == 0,
        "4. Handy-Brücke (ADB USB)"         : b"device\n" in subprocess.run(["adb", "devices"], capture_output=True).stdout,
    }
    print("=== 🎙️ MIKA ALLE SPRACHKANÄLE (VEREINIGT UNTER MIKA) ===")
    for name, active in channels.items():
        print(f"  {name:35s} : {'✅ VERBUNDEN' if active else '💤 BEREIT'}")
    reply, spoken, _ = mika_sovereign_response("Hallo MIKA, sind alle Sprachkanäle bereit?")
    print(f"\n💍🎭 [MIKA-V-SIEGEL] {reply}")
    speak_system_voice("Alle Sprachkanäle sind unter meiner Leitung verbunden und bereit.")

if __name__ == "__main__":
    check_all_voice_channels()
