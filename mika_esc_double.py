import os, socket, subprocess, time
from pynput import keyboard

REPO_DIR = os.path.expanduser("~/mika_v2")
URL = "http://" + "127.0.0.1" + ":8770"
last_esc = 0.0

def is_port_open(port=8770):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0

def open_mika_room():
    if not is_port_open(8770):
        subprocess.Popen(["python3", os.path.join(REPO_DIR, "mika_comms_hub.py")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(0.6)
    subprocess.Popen(["xdg-open", URL], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def on_press(key):
    global last_esc
    if key == keyboard.Key.esc:
        now = time.monotonic()
        if 0.05 < (now - last_esc) <= 0.42:
            last_esc = 0.0
            open_mika_room()
        else:
            last_esc = now

if __name__ == "__main__":
    with keyboard.Listener(on_press=on_press) as listener:
        listener.join()
