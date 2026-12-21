import glob, os, zlib, json

LEXICON_PATH = "/home/nick/mika_v2/mika_voice_lexicon.zlib"

def index_local_recordings():
    wavs = sorted(glob.glob("/home/nick/mika_v2/**/*.wav", recursive=True))
    entries = [{"file": os.path.basename(w), "size_b": os.path.getsize(w), "tag": os.path.splitext(os.path.basename(w))[0]} for w in wavs]
    raw = json.dumps({"count": len(entries), "recordings": entries}, ensure_ascii=False).encode("utf-8")
    open(LEXICON_PATH, "wb").write(zlib.compress(raw, level=9))
    print(f"=== 🎙️📚 MIKA LOKALES SPRACH- & AUFNAHME-LEXIKON ({len(entries)} Aufnahmen | zlib-Tresor | λ = 1,00) ===")
    for e in entries[:10]:
        print(f"  • Aufnahme: {e['file']:30s} ({e['size_b']} B) -> Sprach-Anker '{e['tag']}'")
    return len(entries)

if __name__ == "__main__":
    index_local_recordings()
