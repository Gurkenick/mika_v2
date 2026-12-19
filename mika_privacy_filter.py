import re

PRIVACY_RULES = [
    ("IBAN",   re.compile(r"\b[A-Z]{2}\d{2}(?:\s?\d{4}){4,5}\b")),
    ("MAIL",   re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("TEL",    re.compile(r"(?:\+49|0049|0)\s?[1-9]\d{1,4}[\s/-]?\d{5,9}\b")),
    ("TOKEN",  re.compile(r"\b(?:ghp_|github_pat_|sk-)[A-Za-z0-9_]{12,}\b")),
    ("SECRET", re.compile(r"(?i)\b(passwort|password|pin|token|secret)\s*[:=]\s*['\"]?[^\s'\"]{3,}['\"]?")),
    ("IP",     re.compile(r"\b(?!127\.0\.0\.1\b)(?:\d{1,3}\.){3}\d{1,3}\b")),
]

def sanitize_private_data(text):
    if not text:
        return text, 0
    cleaned = text
    redacted_count = 0
    for label, pattern in PRIVACY_RULES:
        if label == "SECRET":
            cleaned, n = pattern.subn(lambda m: f"{m.group(1)}=[PRIVAT:GEHEIM]", cleaned)
        else:
            cleaned, n = pattern.subn(f"[PRIVAT:{label}]", cleaned)
        redacted_count += n
    return cleaned, redacted_count

if __name__ == "__main__":
    sample = "Test: DE89 3704 0044 0532 0130 00, mail nick@example.de, Tel 0171 1234567, PIN=2026, Lokal 127.0.0.1"
    out, hits = sanitize_private_data(sample)
    print(f"=== 🔒 MIKA PRIVAT-FILTER TEST ({hits} sensible Daten geschützt) ===")
    print(f"Vorher : {sample}")
    print(f"Nachher: {out}")
