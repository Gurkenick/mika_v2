import hashlib, json, os, re, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
DICT_FILE = os.path.join(REPO_DIR, ".mika_mucl_dict.zlib")

# Universelle Basis-Symbole für alle Programmiersprachen
UNIVERSAL_TOKENS = [
    (r"import\s+|#include\s+|use\s+", "IMP:"),
    (r"def\s+|fn\s+|int\s+main|function\s+|CREATE\s+TABLE", "FN:"),
    (r"hashlib\.sha256|sha256", "§SIG"),
    (r"print\(|println!|std::cout|console\.log|echo\s+", "OUT:"),
    (r"return\s+", "RET:"),
    (r"if\s+__name__|while\s+True|for\s+", "LOOP:"),
    (r"1\.00|lambda", "λ1"),
]

def load_vocab():
    if os.path.exists(DICT_FILE):
        try:
            return json.loads(zlib.decompress(open(DICT_FILE, "rb").read()).decode("utf-8"))
        except Exception:
            pass
    return {"macros": {}, "hits": {}}

def save_vocab(vocab):
    with open(DICT_FILE, "wb") as f:
        f.write(zlib.compress(json.dumps(vocab, ensure_ascii=False).encode("utf-8"), level=9))

def evolve_and_compress(lang, code_str):
    vocab = load_vocab()
    orig_bytes = len(code_str.encode("utf-8"))

    # 1. Code in universelle Struktur-Silben übersetzen (sprachübergreifend)
    lines = [l.strip() for l in code_str.splitlines() if l.strip() and not l.strip().startswith(("#", "//", "--"))]
    compact_parts = []
    for line in lines:
        s = line
        for pat, sym in UNIVERSAL_TOKENS:
            s = re.sub(pat, sym, s)
        s = re.sub(r"\s+", "", s)[:24]
        compact_parts.append(s)

    joined = "|".join(compact_parts)

    # 2. Selbstverbesserung: Häufige Silben automatisch als neue §-Makros lernen
    for part in compact_parts:
        if len(part) >= 6:
            vocab["hits"][part] = vocab["hits"].get(part, 0) + 1
            if vocab["hits"][part] >= 2 and part not in vocab["macros"]:
                macro_id = f"§{len(vocab['macros']) + 1}"
                vocab["macros"][part] = macro_id

    for full_part, macro_id in vocab["macros"].items():
        joined = joined.replace(full_part, macro_id)

    save_vocab(vocab)

    lang_code = lang[:2].upper()
    sig = hashlib.sha256(code_str.encode("utf-8")).hexdigest()[:4].upper()
    mucl_expr = f"MUCL[{lang_code}]::{joined}#{sig}"
    short_bytes = len(mucl_expr.encode("utf-8"))
    saved_pct = round(max(0.0, (1.0 - (short_bytes / max(1, orig_bytes))) * 100.0), 1)

    return mucl_expr, saved_pct, len(vocab["macros"])

if __name__ == "__main__":
    sample = 'import hashlib\ndef check():\n    return hashlib.sha256(b"MIKA").hexdigest()'
    expr, pct, m_cnt = evolve_and_compress("python", sample)
    print(f"Universelle Kurzformel : {expr}")
    print(f"Kompression & Lernen   : -{pct}% Zeichen | Gelernte Makros im Wörterbuch: {m_cnt}")
