import ctypes, os, socket, subprocess, time

REPO_DIR = os.path.expanduser("~/mika_v2")
URL = "http://" + "127.0.0.1" + ":8770"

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
    subprocess.Popen(["spd-say", "-l", "de", "-r", "-15", "MIKA Kommunikationsraum geöffnet."],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def listen_x11_double_esc():
    x11 = ctypes.cdll.LoadLibrary("libX11.so.6")
    x11.XOpenDisplay.restype = ctypes.c_void_p
    dpy = x11.XOpenDisplay(None)
    if not dpy:
        return
    esc_code = x11.XKeysymToKeycode(ctypes.c_void_p(dpy), 0xff1b)  # XK_Escape = 0xff1b
    keys = (ctypes.c_char * 32)()
    was_down = False
    last_tap = 0.0

    while True:
        x11.XQueryKeymap(ctypes.c_void_p(dpy), keys)
        is_down = bool(ord(keys[esc_code // 8]) & (1 << (esc_code % 8)))
        if is_down and not was_down:
            now = time.monotonic()
            if 0.05 < (now - last_tap) <= 0.45:
                last_tap = 0.0
                open_mika_room()
            else:
                last_tap = now
        was_down = is_down
        time.sleep(0.025)

if __name__ == "__main__":
    listen_x11_double_esc()
