import hashlib, json, os, re, zlib

REPO_DIR = os.path.expanduser("~/mika_v2")
DICT_FILE = os.path.join(REPO_DIR, ".mika_mucl_dict.zlib")

UNIVERSAL_TOKENS = [
    (r"import\s+|#include\s+|use\s+", "IMP:"),
    (r"def\s+|fn\s+|int\s+main|function\s+|CREATE\s+TABLE", "FN:"),
    (r"hashlib\.sha256|sha256", "§SIG"),
    (r"print\(|println!|std::cout|console\.log|echo\s+", "OUT:"),
    (r"return\s+", "RET:"),
    (r"if\s+__name__|while\s+True|for\s+", "LOOP:"),
    (r"1\.00|lambda", "λ1"),
]

SYMBOL_MEANINGS = {
    "IMP:": "Bibliothek / Werkzeug einbinden",
    "FN:":  "Funktion / Hauptprogramm starten",
    "§SIG": "SHA-256 Echtheits-Siegel berechnen",
    "OUT:": "Ergebnis auf Bildschirm ausgeben",
    "RET:": "Berechneten Wert zurückgeben",
    "LOOP:":"Schleife / Startpunkt ausführen",
    "λ1":   "Gleichgewichtszustand (Lambda = 1,00)",
}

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

def explain_mucl_formula(mucl_expr):
    vocab = load_vocab()
    rev_macros = {v: k for k, v in vocab["macros"].items()}
    body = mucl_expr.split("::", 1)[-1].split("#", 1)[0]
    parts = body.split("|")
    lessons = []
    for p in parts:
        raw_silbe = rev_macros.get(p, p)
        bedeutung = raw_silbe
        for sym, desc in SYMBOL_MEANINGS.items():
            if sym in raw_silbe:
                bedeutung = f"{desc} ({raw_silbe})"
                break
        if p in rev_macros:
            lessons.append(f"• {p} = gelerntes Makro für: {bedeutung}")
        else:
            lessons.append(f"• {p} = {bedeutung}")
    return "\n".join(lessons)

def print_mucl_lesson_book():
    vocab = load_vocab()
    print("=== 📖 MIKA-KURZSPRACHE (MUCL) — DEIN LERN-WÖRTERBUCH ===")
    print("1. Grund-Silben (gelten in jeder Programmiersprache):")
    for sym, desc in SYMBOL_MEANINGS.items():
        print(f"   {sym:6s} -> {desc}")
    print("\n2. Von MIKA selbst gelernte Kurz-Makros (§):")
    if not vocab["macros"]:
        print("   (Noch keine Makros gelernt – entstehen automatisch ab dem 2. gleichen Baustein)")
    else:
        for raw_silbe, macro_id in vocab["macros"].items():
            print(f"   {macro_id:6s} -> steht für '{raw_silbe}' ({vocab['hits'].get(raw_silbe, 2)}x genutzt)")
    print("==========================================================")

def evolve_and_compress(lang, code_str):
    vocab = load_vocab()
    orig_bytes = len(code_str.encode("utf-8"))

    lines = [l.strip() for l in code_str.splitlines() if l.strip() and not l.strip().startswith(("#", "//", "--"))]
    compact_parts = []
    for line in lines:
        s = line
        for pat, sym in UNIVERSAL_TOKENS:
            s = re.sub(pat, sym, s)
        s = re.sub(r"\s+", "", s)[:24]
        compact_parts.append(s)

    joined = "|".join(compact_parts)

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
    lesson_txt = explain_mucl_formula(mucl_expr)

    return mucl_expr, saved_pct, len(vocab["macros"]), lesson_txt

if __name__ == "__main__":
    print_mucl_lesson_book()
