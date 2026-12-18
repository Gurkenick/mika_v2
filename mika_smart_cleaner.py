import json
import os
import shutil
import time
import zlib

BASE_DIR = os.path.expanduser("~/mika_v2")
ARCHIVE_BIN = os.path.join(BASE_DIR, "mika_cold_archive.bin")

# Dateien, die NIEMALS gelöscht werden dürfen (aktive Systeme & Git)
PROTECTED_EXT = (".py", ".html", ".sh", ".md", ".csv", ".bin", ".gitignore")
PROTECTED_FILES = {"earth_bluemarble.jpg"}

def pack_and_clean():
    t0 = time.perf_counter()
    archive = {}
    if os.path.exists(ARCHIVE_BIN):
        try:
            with open(ARCHIVE_BIN, "rb") as f:
                archive = json.loads(zlib.decompress(f.read()).decode("utf-8"))
        except Exception:
            archive = {}

    freed_bytes = 0
    packed_files = []

    # 1. Unnötige temporäre Bilder, Logs und Backup-Dateien packen & entfernen
    for fname in os.listdir(BASE_DIR):
        fpath = os.path.join(BASE_DIR, fname)
        if not os.path.isfile(fpath) or fname.startswith("."):
            continue
        if fname in PROTECTED_FILES or fname.endswith(PROTECTED_EXT):
            continue

        size = os.path.getsize(fpath)
        with open(fpath, "rb") as f:
            raw_hex = f.read().hex()

        archive[fname] = {
            "archived_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "orig_bytes": size,
            "data_hex": raw_hex
        }
        os.remove(fpath)
        freed_bytes += size
        packed_files.append(fname)

    # 2. __pycache__ Ordner aufräumen
    pycache = os.path.join(BASE_DIR, "__pycache__")
    if os.path.exists(pycache):
        for f in os.listdir(pycache):
            freed_bytes += os.path.getsize(os.path.join(pycache, f))
        shutil.rmtree(pycache, ignore_errors=True)

    # 3. Komprimierten Kalt-Speicher schreiben
    raw_json = json.dumps(archive, separators=(",", ":")).encode("utf-8")
    compressed = zlib.compress(raw_json, level=9)
    with open(ARCHIVE_BIN, "wb") as f:
        f.write(compressed)

    dt_ms = (time.perf_counter() - t0) * 1000
    print("=== MIKA ARCHIV- & BEREINIGUNGS-LAUF (PACK & CLEAN) ===")
    print(f"Archiviert & gelöscht : {len(packed_files)} Dateien ({', '.join(packed_files) if packed_files else 'keine losen Reste'})")
    print(f"Freigegebener Platz   : {freed_bytes / 1024:.1f} KB -> Tresor-Größe: {len(compressed) / 1024:.1f} KB")
    print(f"Dauer                 : {dt_ms:.1f} ms (alle .py / .html / .bin Kernsysteme geschützt)")

if __name__ == "__main__":
    pack_and_clean()
