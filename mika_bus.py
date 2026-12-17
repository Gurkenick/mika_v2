import os, mmap, numpy as np
BUS_PATH = "/dev/shm/mika_unified.bin"
SLOTS = 64
if not os.path.exists(BUS_PATH):
    open(BUS_PATH, "wb").write(bytes(SLOTS * 4))
def sende_sektor(start_slot, werte):
    arr = np.clip(np.nan_to_num(np.array(werte, dtype=np.float32), nan=0.0, posinf=1.0, neginf=0.0), 0.0, 1.0)
    count = min(SLOTS, start_slot + len(arr)) - start_slot
    if count > 0:
        with open(BUS_PATH, "r+b") as f:
            mm = mmap.mmap(f.fileno(), SLOTS * 4)
            mm.seek(start_slot * 4)
            mm.write(arr[:count].tobytes())
            mm.close()
