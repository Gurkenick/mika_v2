import socket, struct, time, sys, numpy as np
sys.path.insert(0, "/home/nick/mika_v2")
import mika_bus
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 55555))
ma, mb = np.random.rand(256,256).astype("f4"), np.random.rand(256,256).astype("f4")
t0, c = time.monotonic(), 0
while True:
    d, addr = sock.recvfrom(64)
    seq, tsb, pb = struct.unpack("Idd", d[:20])
    res = float(np.mean(ma @ mb))
    na = time.monotonic() - t0
    pa = (na * 60.0) 